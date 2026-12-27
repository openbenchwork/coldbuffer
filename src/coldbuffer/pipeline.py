"""Scan/cited/patch-eval orchestration with restart-safe checkpoints."""

from __future__ import annotations

import json
import os
import re
import shutil
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from .docker_runner import run_scan
from .hub import (
    DownloadLog,
    FixtureError,
    HubError,
    prepare_fixture,
)

DEFINITIVE_OUTCOMES = {
    "clean",
    "corrupted_buffers",
    "removed_api_import_error",
}
AFFECTED_OUTCOMES = {"corrupted_buffers", "removed_api_import_error"}
CORRUPTED = "corrupted_buffers"
REMOVED_API = "removed_api_import_error"


def slugify(repo: str, revision: str) -> str:
    base = re.sub(r"[^A-Za-z0-9_.-]+", "__", repo)
    return f"{base}__{revision[:12]}"


def atomic_write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + f".tmp.{os.getpid()}")
    tmp.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n")
    os.replace(tmp, path)


def read_json(path: Path):
    return json.loads(path.read_text())


def summarize_result(repo: str, revision: str, meta: dict, result: dict) -> dict:
    return {
        "repo": repo,
        "revision": revision,
        "outcome": result.get("outcome"),
        "definitive": bool(result.get("definitive")),
        "stage": result.get("stage"),
        "config_shim": result.get("config_shim"),
        "non_persistent_buffers": result.get("non_persistent_buffers"),
        "mismatch_count": result.get("mismatch_count"),
        "mismatch_names": (result.get("mismatch_names") or [])[:12],
        "error_class": result.get("error_class"),
        "missing_api": result.get("missing_api"),
        "missing_module": result.get("missing_module"),
        "model_class": result.get("model_class"),
        "auto_class": result.get("auto_class"),
        "checkpoint_bytes": result.get("checkpoint_bytes"),
        "code_repos": meta.get("code_repos") or [],
    }


TRANSIENT_FIXTURE_SKIPS = {"HubError", "OSError", "TimeoutError"}


def _prepare_fixture_with_retries(*, attempts: int = 3, **kwargs):
    last_exc = None
    for attempt in range(attempts):
        try:
            return prepare_fixture(**kwargs)
        except (HubError, OSError) as exc:
            last_exc = exc
            if attempt + 1 < attempts:
                time.sleep(1.5 * (attempt + 1))
    assert last_exc is not None
    raise last_exc


def _run_one_corpus_item(
    entry: dict,
    *,
    runtime_dir: Path,
    log: DownloadLog,
    timeout: float,
    emit_patch: bool,
    image: str,
) -> dict:
    repo = entry["repo"]
    revision = entry["revision"]
    slug = slugify(repo, revision)
    case_path = runtime_dir / "cases" / f"{slug}.json"
    if case_path.exists():
        existing = read_json(case_path)
        if existing.get("repo") == repo and existing.get("revision") == revision:
            return existing
    fixture_dir = runtime_dir / "fixtures" / slug
    meta_path = fixture_dir.parent / (fixture_dir.name + ".meta.json")
    try:
        if fixture_dir.exists() and meta_path.exists():
            meta = read_json(meta_path)
            if meta.get("revision") != revision:
                meta = None
        else:
            meta = None
        if meta is None:
            model_info = {
                "id": repo,
                "sha": revision,
                "gated": False,
                "downloads": entry.get("downloads"),
                "pipeline_tag": entry.get("pipeline_tag"),
                "siblings": [{"rfilename": f} for f in entry.get("files", [])],
            }
            meta = _prepare_fixture_with_retries(
                repo_id=repo,
                revision=revision,
                dest_dir=fixture_dir,
                log=log,
                model_info=model_info,
            )
    except (FixtureError, HubError, OSError) as exc:
        case = {
            "repo": repo,
            "revision": revision,
            "fixture_name": slug,
            "skipped": True,
            "skip_reason": type(exc).__name__,
            "meta": {"code_repos": []},
            "result": {
                "outcome": "fixture_error",
                "definitive": False,
                "stage": "prepare",
                "error_class": type(exc).__name__,
            },
        }
        case["summary"] = summarize_result(repo, revision, case["meta"], case["result"])
        atomic_write_json(case_path, case)
        return case

    result = run_scan(
        fixture_dir,
        emit_patch=emit_patch,
        timeout=timeout,
        image=image,
    )
    case = {
        "repo": repo,
        "revision": revision,
        "fixture_name": slug,
        "skipped": False,
        "meta": meta,
        "result": result,
    }
    case["summary"] = summarize_result(repo, revision, meta, result)
    atomic_write_json(case_path, case)
    return case


def run_corpus(
    manifest: list[dict],
    *,
    runtime_dir: Path,
    workers: int = 4,
    timeout: float = 45.0,
    emit_patch: bool = True,
    image: str = "coldbuffer-runner:tf5.27.1-torch2.9.1",
    progress: bool = True,
) -> dict:
    runtime_dir.mkdir(parents=True, exist_ok=True)
    log = DownloadLog()
    cases: dict[str, dict] = {}
    skipped: list[dict] = []
    done = 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {
            ex.submit(
                _run_one_corpus_item,
                entry,
                runtime_dir=runtime_dir,
                log=log,
                timeout=timeout,
                emit_patch=emit_patch,
                image=image,
            ): entry
            for entry in manifest
        }
        for fut in as_completed(futs):
            entry = futs[fut]
            try:
                case = fut.result()
            except Exception as exc:  # keep worker failures visible and bounded
                case = {
                    "repo": entry["repo"],
                    "revision": entry["revision"],
                    "fixture_name": slugify(entry["repo"], entry["revision"]),
                    "skipped": True,
                    "skip_reason": type(exc).__name__,
                    "meta": {"code_repos": []},
                    "result": {
                        "outcome": "worker_error",
                        "definitive": False,
                        "stage": "worker",
                        "error_class": type(exc).__name__,
                    },
                }
                case["summary"] = summarize_result(
                    entry["repo"], entry["revision"], case["meta"], case["result"]
                )
            cases[entry["repo"]] = case
            if case.get("skipped"):
                skipped.append(
                    {
                        "repo": case["repo"],
                        "revision": case["revision"],
                        "reason": case.get("skip_reason"),
                    }
                )
            done += 1
            if progress and (done % 25 == 0 or done == len(manifest)):
                print(f"[scan] {done}/{len(manifest)} processed", flush=True)

    # Retry transient fixture fetch failures once more sequentially so a network
    # blip does not change the corpus verdict set between determinism runs.
    entry_by_repo = {e["repo"]: e for e in manifest}
    transient = sorted(
        repo
        for repo, case in cases.items()
        if case.get("skipped") and case.get("skip_reason") in TRANSIENT_FIXTURE_SKIPS
    )
    for repo in transient:
        entry = entry_by_repo[repo]
        slug = slugify(repo, entry["revision"])
        case_path = runtime_dir / "cases" / f"{slug}.json"
        if case_path.exists():
            case_path.unlink()
        fixture_dir = runtime_dir / "fixtures" / slug
        if fixture_dir.exists():
            shutil.rmtree(fixture_dir, ignore_errors=True)
        retried = _run_one_corpus_item(
            entry,
            runtime_dir=runtime_dir,
            log=log,
            timeout=timeout,
            emit_patch=emit_patch,
            image=image,
        )
        cases[repo] = retried
        if progress:
            print(
                f"[scan] retried transient skip {repo} -> "
                f"{'skipped' if retried.get('skipped') else 'ok'}",
                flush=True,
            )
    skipped = [
        {
            "repo": case["repo"],
            "revision": case["revision"],
            "reason": case.get("skip_reason"),
        }
        for _, case in sorted(cases.items())
        if case.get("skipped")
    ]

    summaries = [
        case["summary"]
        for repo, case in sorted(cases.items())
        if not case.get("skipped")
    ]
    skipped_sorted = sorted(skipped, key=lambda s: s["repo"])
    definitive = [s for s in summaries if s["definitive"]]
    affected = [s for s in definitive if s["outcome"] in AFFECTED_OUTCOMES]
    accepted_checkpoint_bytes = [
        int(s["checkpoint_bytes"] or 0)
        for s in summaries
        if s.get("outcome") != "fixture_too_large" and s.get("checkpoint_bytes")
    ]
    oversized = [
        s["repo"]
        for s in summaries
        if s.get("outcome") == "fixture_too_large"
    ]
    scan_report = {
        "schema": 1,
        "tool": "coldbuffer",
        "attempted": len(summaries),
        "definitive": len(definitive),
        "affected": len(affected),
        "corrupted": sum(1 for s in definitive if s["outcome"] == CORRUPTED),
        "removed_api": sum(1 for s in definitive if s["outcome"] == REMOVED_API),
        "clean": sum(1 for s in definitive if s["outcome"] == "clean"),
        "skipped": len(skipped_sorted),
        "skipped_items": skipped_sorted,
        "max_checkpoint_bytes": max(accepted_checkpoint_bytes or [0]),
        "oversized_fixture_rejections": len(oversized),
        "oversized_fixture_repos": sorted(oversized),
        "results": summaries,
    }
    atomic_write_json(runtime_dir / "scan.json", scan_report)
    atomic_write_json(runtime_dir / "download_log.json", log.summary())
    return {
        "report": scan_report,
        "cases": cases,
        "download_summary": log.summary(),
    }


CITED_MANIFEST_PATH = Path(__file__).resolve().parents[2] / "experiments" / "cited_manifest.json"


def _cited_reproduced(spec: dict, result: dict) -> tuple[bool, str]:
    outcome = result.get("outcome")
    names = result.get("mismatch_names") or []
    all_names = [n for n in (result.get("buffers") or {}).keys() if (result.get("buffers") or {})[n].get("status") != "match"]
    names = sorted(set(names) | set(all_names))
    if spec["id"] == "gte-multilingual-base":
        hit = outcome == CORRUPTED and any(
            n.endswith("position_ids") or "inv_freq" in n for n in names
        )
        return bool(hit), (
            f"outcome={outcome}, mismatched={names[:6]}"
        )
    if spec["id"] == "EXAONE-3.0":
        hit = outcome == CORRUPTED and any("inv_freq" in n for n in names)
        return bool(hit), f"outcome={outcome}, mismatched={names[:6]}"
    if spec["id"] == "Ling-2.6-flash":
        hit = outcome == CORRUPTED and any(
            ("inv_freq" in n or "slope" in n or "decay" in n) for n in names
        )
        return bool(hit), (
            f"outcome={outcome}, error={result.get('error_class')}, "
            f"missing_module={result.get('missing_module')}, missing_api={result.get('missing_api')}"
        )
    if spec["id"] == "internlm2":
        hit = outcome == CORRUPTED and any("inv_freq" in n for n in names)
        return bool(hit), (
            f"outcome={outcome}, mismatched={names[:6]}, config_shim={result.get('config_shim')}"
        )
    if spec["id"] == "deepseek-moe-import":
        hit = (
            outcome == REMOVED_API
            and result.get("missing_api") == "is_torch_fx_available"
        )
        return bool(hit), (
            f"outcome={outcome}, missing_api={result.get('missing_api')}, "
            f"missing_module={result.get('missing_module')}"
        )
    return False, f"unknown cited id {spec['id']}"


def run_cited(
    *,
    runtime_dir: Path,
    workers: int = 4,
    timeout: float = 60.0,
    image: str = "coldbuffer-runner:tf5.27.1-torch2.9.1",
    manifest_path: Path = CITED_MANIFEST_PATH,
) -> dict:
    specs = read_json(manifest_path)
    runtime_dir.mkdir(parents=True, exist_ok=True)
    log = DownloadLog()
    entries: list[dict] = []

    def one(spec: dict) -> dict:
        cid = spec["id"]
        slug = re.sub(r"[^A-Za-z0-9_.-]+", "__", cid)
        fixture_dir = runtime_dir / "cited" / "fixtures" / slug
        meta_path = fixture_dir.parent / (fixture_dir.name + ".meta.json")
        result_path = runtime_dir / "cited" / "results" / f"{slug}.json"
        meta = None
        result = None
        if fixture_dir.exists() and meta_path.exists():
            cached_meta = read_json(meta_path)
            if cached_meta.get("revision") == spec["revision"]:
                meta = cached_meta
                if result_path.exists():
                    result = read_json(result_path)
        if meta is None:
            model_info = {
                "id": spec["repo"],
                "sha": spec["revision"],
                "gated": False,
                "siblings": [{"rfilename": f} for f in spec.get("files", [])] or None,
            }
            if not model_info["siblings"]:
                from .hub import get_model_info

                info = get_model_info(spec["repo"], revision=spec["revision"])
                model_info = info
            meta = _prepare_fixture_with_retries(
                repo_id=spec["repo"],
                revision=spec["revision"],
                dest_dir=fixture_dir,
                log=log,
                model_info=model_info,
                pinned_code_revisions=spec.get("pinned_code_revisions"),
            )
        if result is None:
            result = run_scan(
                fixture_dir,
                emit_patch=True,
                timeout=timeout,
                image=image,
            )
            atomic_write_json(result_path, result)
        reproduced, observed = _cited_reproduced(spec, result)
        names = sorted(
            n
            for n, info in (result.get("buffers") or {}).items()
            if info.get("status") != "match"
        )
        entry = {
            "id": cid,
            "repo": spec["repo"],
            "revision": spec["revision"],
            "code_repos": meta.get("code_repos") or [],
            "pinned_code_revisions": spec.get("pinned_code_revisions") or {},
            "outcome": result.get("outcome"),
            "definitive": bool(result.get("definitive")),
            "stage": result.get("stage"),
            "config_shim": result.get("config_shim"),
            "missing_api": result.get("missing_api"),
            "missing_module": result.get("missing_module"),
            "non_persistent_buffers": result.get("non_persistent_buffers"),
            "mismatch_count": result.get("mismatch_count"),
            "mismatch_names": names[:12],
            "checkpoint_bytes": result.get("checkpoint_bytes"),
            "patch_bytes": (result.get("patch") or {}).get("patch_bytes"),
            "reproduced": reproduced,
            "observed": observed,
            "cited_failure": spec.get("cited_failure"),
            "notes": spec.get("notes"),
            "fixture_name": slug,
            "result": result,
            "meta": meta,
        }
        return entry

    with ThreadPoolExecutor(max_workers=min(workers, len(specs) or 1)) as ex:
        futs = [ex.submit(one, s) for s in specs]
        for fut in as_completed(futs):
            try:
                e = fut.result()
            except Exception as exc:
                e = {
                    "id": "error",
                    "reproduced": False,
                    "error": type(exc).__name__,
                }
            entries.append(e)

    order = {s["id"]: i for i, s in enumerate(specs)}
    entries.sort(key=lambda e: order.get(e["id"], 999))
    reproduced_count = sum(1 for e in entries if e.get("reproduced"))
    cleaned = []
    for e in entries:
        e2 = {k: v for k, v in e.items() if k not in ("result", "meta")}
        cleaned.append(e2)
    cited_report = {
        "schema": 1,
        "reproduced": reproduced_count,
        "total": len(specs),
        "results": cleaned,
    }
    atomic_write_json(runtime_dir / "cited.json", cited_report)
    download_summary = log.summary()
    # cited downloads may be merged by caller; write separate log for audit
    atomic_write_json(runtime_dir / "cited_download_log.json", download_summary)
    return {
        "report": cited_report,
        "entries": entries,
        "download_summary": download_summary,
    }


def _patched_fixture(
    *,
    fixture_dir: Path,
    patch: dict,
    dest_dir: Path,
) -> str | None:
    if dest_dir.exists():
        shutil.rmtree(dest_dir)
    shutil.copytree(fixture_dir, dest_dir)
    fname = patch.get("file") or "modeling.py"
    target = dest_dir / fname
    if not target.is_file():
        candidates = list(dest_dir.rglob(fname))
        if not candidates:
            return f"missing_patch_file:{fname}"
        target = candidates[0]
    with target.open("a", encoding="utf-8") as fh:
        fh.write(patch["append"])
    return None


def run_patch_eval(
    *,
    runtime_dir: Path,
    workers: int = 4,
    timeout: float = 60.0,
    image: str = "coldbuffer-runner:tf5.27.1-torch2.9.1",
) -> dict:
    """Apply generated patches to every real corrupted case and re-scan."""
    runtime_dir.mkdir(parents=True, exist_ok=True)
    jobs: list[dict] = []

    # scan cases
    cases_dir = runtime_dir / "cases"
    if cases_dir.exists():
        for cp in sorted(cases_dir.glob("*.json")):
            case = read_json(cp)
            if case.get("skipped"):
                continue
            res = case.get("result") or {}
            if res.get("outcome") == CORRUPTED:
                jobs.append(
                    {
                        "kind": "scan",
                        "id": case["repo"],
                        "repo": case["repo"],
                        "revision": case["revision"],
                        "fixture_name": case["fixture_name"],
                        "fixture_dir": runtime_dir / "fixtures" / case["fixture_name"],
                        "patch": res.get("patch"),
                        "expected_np": res.get("non_persistent_buffers"),
                    }
                )
    # cited corrupted cases
    cited_results_dir = runtime_dir / "cited" / "results"
    if cited_results_dir.exists():
        for rp in sorted(cited_results_dir.glob("*.json")):
            res = read_json(rp)
            if res.get("outcome") != CORRUPTED:
                continue
            slug = rp.stem
            jobs.append(
                {
                    "kind": "cited",
                    "id": slug,
                    "repo": slug,
                    "revision": None,
                    "fixture_name": slug,
                    "fixture_dir": runtime_dir / "cited" / "fixtures" / slug,
                    "patch": res.get("patch"),
                    "expected_np": res.get("non_persistent_buffers"),
                }
            )

    def one(job: dict) -> dict:
        base = {
            "kind": job["kind"],
            "id": job["id"],
            "repo": job["repo"],
            "patch_bytes": None,
            "patch_sha256": None,
            "buffer_count": None,
            "after_outcome": None,
            "after_mismatch_count": None,
            "buffers_bitwise_equal": False,
            "fixed": False,
            "error": None,
        }
        patch = job.get("patch")
        if not patch:
            base["error"] = "no_patch_generated"
            return base
        base["patch_bytes"] = patch.get("patch_bytes")
        base["patch_sha256"] = patch.get("patch_sha256")
        base["buffer_count"] = patch.get("buffer_count")
        dest = runtime_dir / "patched" / job["fixture_name"]
        err = _patched_fixture(
            fixture_dir=job["fixture_dir"], patch=patch, dest_dir=dest
        )
        if err:
            base["error"] = err
            return base
        res = run_scan(dest, emit_patch=False, timeout=timeout, image=image)
        base["after_outcome"] = res.get("outcome")
        base["after_mismatch_count"] = res.get("mismatch_count")
        bitwise_ok = (
            res.get("outcome") == "clean"
            and res.get("mismatch_count") == 0
            and res.get("non_persistent_buffers") == job.get("expected_np")
        )
        base["buffers_bitwise_equal"] = bool(bitwise_ok)
        base["fixed"] = bool(bitwise_ok)
        if not bitwise_ok:
            base["error"] = res.get("error_class") or res.get("outcome")
        return base

    results: list[dict] = []
    if jobs:
        with ThreadPoolExecutor(max_workers=min(workers, len(jobs))) as ex:
            futs = [ex.submit(one, j) for j in jobs]
            for fut in as_completed(futs):
                try:
                    results.append(fut.result())
                except Exception as exc:
                    results.append(
                        {
                            "kind": "unknown",
                            "id": "worker_error",
                            "repo": "worker_error",
                            "fixed": False,
                            "buffers_bitwise_equal": False,
                            "error": type(exc).__name__,
                        }
                    )
    results.sort(key=lambda r: (r["kind"], r["id"]))
    total = len(results)
    fixed = sum(1 for r in results if r.get("fixed"))
    report = {
        "schema": 1,
        "corrupted_cases": total,
        "fixed": fixed,
        "fix_rate": (fixed / total) if total else 0.0,
        "results": results,
    }
    atomic_write_json(runtime_dir / "patch_eval.json", report)
    return report
