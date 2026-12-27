#!/usr/bin/env python3
"""Run the full coldbuffer evidence pipeline twice and emit checked-in reports.

Stages per run:
  1. Hub corpus scan (600 pinned custom-code repos, code/config only)
  2. 5 cited failures (gte-multilingual-base, EXAONE-3.0, Ling-2.6-flash,
     internlm2, deepseek-moe import error)
  3. >=50 native architecture controls (false-positive check)
  4. 108 injected non-persistent buffer faults + 12 clean synthetic controls
  5. Generated _init_weights patch evaluation on every corrupted real case

Run 2 reuses the pinned fixtures downloaded in run 1 (same commit pins) but
executes every container scan independently; verdict reports must be
byte-identical (S6).

Usage:
  uv run python experiments/run_all.py --runtime .runtime/full --out-reports reports
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from coldbuffer.docker_runner import IMAGE_TAG, ensure_image  # noqa: E402
from coldbuffer.pipeline import (  # noqa: E402
    atomic_write_json,
    read_json,
    run_cited,
    run_corpus,
    run_patch_eval,
)

REPORT_FILES = [
    "scan.json",
    "cited.json",
    "controls.json",
    "mutations.json",
    "patch_eval.json",
]


def _copy_fixture_tree(src: Path, dst: Path) -> None:
    if not src.exists():
        return
    dst.mkdir(parents=True, exist_ok=True)
    for item in src.iterdir():
        target = dst / item.name
        if item.is_dir():
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(item, target)
        else:
            shutil.copy2(item, target)


def merge_download_logs(scan_log: dict, cited_log: dict) -> dict:
    entries = list(scan_log.get("entries", [])) + list(
        cited_log.get("entries", [])
    )
    entries.sort(key=lambda e: (e.get("repo", ""), e.get("revision", ""), e.get("path", "")))
    by_ext: dict[str, int] = {}
    total = 0
    for e in entries:
        ext = Path(e["path"]).suffix.lower()
        by_ext[ext] = by_ext.get(ext, 0) + 1
        total += int(e.get("bytes", 0))
    weight_exts = {".safetensors", ".bin", ".pt", ".pth", ".ckpt", ".gguf", ".onnx", ".h5", ".msgpack", ".tflite", ".ot", ".npz", ".pkl", ".pickle", ".arrow", ".parquet", ".hdf5"}
    weight_files = [
        e
        for e in entries
        if Path(e["path"]).suffix.lower() in weight_exts
        or Path(e["path"]).name.endswith(".index.json")
    ]
    return {
        "schema": 1,
        "entries": entries,
        "count": len(entries),
        "total_bytes": total,
        "by_extension": dict(sorted(by_ext.items())),
        "weight_files_fetched": len(weight_files),
        "weight_file_paths": [e["path"] for e in weight_files],
        "allowed_extensions": [".json", ".py"],
        "scan_entries": len(scan_log.get("entries", [])),
        "cited_entries": len(cited_log.get("entries", [])),
    }


def run_one_pipeline(
    runtime_dir: Path,
    *,
    manifest: list[dict],
    manifest_path_for_controls: Path,
    workers: int,
    timeout: float,
    image: str,
    fixture_cache: Path | None,
) -> dict:
    runtime_dir.mkdir(parents=True, exist_ok=True)
    if fixture_cache is not None:
        _copy_fixture_tree(fixture_cache / "fixtures", runtime_dir / "fixtures")
        _copy_fixture_tree(
            fixture_cache / "cited" / "fixtures", runtime_dir / "cited" / "fixtures"
        )
    t0 = time.time()
    print(f"[{runtime_dir.name}] stage 1/5 corpus scan ({len(manifest)} candidates)", flush=True)
    scan_res = run_corpus(
        manifest,
        runtime_dir=runtime_dir,
        workers=workers,
        timeout=timeout,
        emit_patch=True,
        image=image,
    )
    scan_report = scan_res["report"]
    print(
        f"[{runtime_dir.name}] scan attempted={scan_report['attempted']} "
        f"definitive={scan_report['definitive']} affected={scan_report['affected']} "
        f"corrupted={scan_report['corrupted']} removed_api={scan_report['removed_api']} "
        f"clean={scan_report['clean']} skipped={scan_report['skipped']}",
        flush=True,
    )

    print(f"[{runtime_dir.name}] stage 2/5 cited failures", flush=True)
    cited_res = run_cited(
        runtime_dir=runtime_dir,
        workers=min(4, workers),
        timeout=max(timeout, 45.0),
        image=image,
    )
    print(
        f"[{runtime_dir.name}] cited reproduced={cited_res['report']['reproduced']}/{cited_res['report']['total']}",
        flush=True,
    )

    print(f"[{runtime_dir.name}] stage 3/5 native controls", flush=True)
    ctrl_stage = runtime_dir / "controls_stage"
    ctrl_cmd = [
        sys.executable,
        str(ROOT / "experiments" / "run_controls.py"),
        "--runtime",
        str(ctrl_stage),
        "--workers",
        str(workers),
        "--timeout",
        "30",
        "--image",
        image,
    ]
    subprocess.run(ctrl_cmd, check=True)
    ctrl = read_json(ctrl_stage / "controls.json")
    atomic_write_json(runtime_dir / "controls.json", ctrl)
    print(
        f"[{runtime_dir.name}] controls scanned={ctrl['native_architectures_scanned']} "
        f"flagged={ctrl['flagged']} fp_rate={ctrl['fp_rate']:.4f}",
        flush=True,
    )

    print(f"[{runtime_dir.name}] stage 4/5 injected buffer faults", flush=True)
    mut_stage = runtime_dir / "mutations_stage"
    mut_cmd = [
        sys.executable,
        str(ROOT / "experiments" / "run_mutations.py"),
        "--runtime",
        str(mut_stage),
        "--workers",
        str(workers),
        "--timeout",
        "30",
        "--image",
        image,
    ]
    subprocess.run(mut_cmd, check=True)
    mut = read_json(mut_stage / "mutations.json")
    atomic_write_json(runtime_dir / "mutations.json", mut)
    print(
        f"[{runtime_dir.name}] mutations injected={mut['injected_faults']} "
        f"detected={mut['detected']} recall={mut['recall']:.4f} "
        f"clean={mut['clean_synthetic_ok']}/{mut['clean_synthetic_controls']}",
        flush=True,
    )

    print(f"[{runtime_dir.name}] stage 5/5 patch evaluation", flush=True)
    pe = run_patch_eval(
        runtime_dir=runtime_dir,
        workers=workers,
        timeout=max(timeout, 45.0),
        image=image,
    )
    print(
        f"[{runtime_dir.name}] patch_eval corrupted={pe['corrupted_cases']} "
        f"fixed={pe['fixed']} rate={pe['fix_rate']:.4f}",
        flush=True,
    )

    merged = merge_download_logs(
        read_json(runtime_dir / "download_log.json"),
        read_json(runtime_dir / "cited_download_log.json"),
    )
    atomic_write_json(runtime_dir / "download_log.json", merged)
    elapsed = round(time.time() - t0, 1)
    print(f"[{runtime_dir.name}] finished in {elapsed}s", flush=True)
    return {
        "elapsed_seconds": elapsed,
        "scan": scan_report,
        "cited": cited_res["report"],
        "controls": ctrl,
        "mutations": mut,
        "patch_eval": pe,
        "download_log": merged,
    }


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runtime", default=str(ROOT / ".runtime" / "full"))
    ap.add_argument(
        "--manifest",
        default=str(ROOT / "experiments" / "corpus_manifest.json"),
    )
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--timeout", type=float, default=30.0)
    ap.add_argument("--image", default=IMAGE_TAG)
    ap.add_argument(
        "--out-reports",
        default=None,
        help="copy run-1 reports + determinism.json into this directory",
    )
    ap.add_argument(
        "--single-run",
        action="store_true",
        help="only run once (for development; determinism.json will be incomplete)",
    )
    args = ap.parse_args()

    ensure_image(args.image)
    manifest = read_json(Path(args.manifest))
    runtime_root = Path(args.runtime)
    runtime_root.mkdir(parents=True, exist_ok=True)

    run1 = run_one_pipeline(
        runtime_root / "run1",
        manifest=manifest,
        manifest_path_for_controls=Path(args.manifest),
        workers=args.workers,
        timeout=args.timeout,
        image=args.image,
        fixture_cache=None,
    )

    determinism = {
        "schema": 1,
        "files": {},
        "all_identical": False,
        "note": "Run 2 reuses the pinned fixture files from run 1 but reruns every container scan independently.",
    }
    if not args.single_run:
        run2 = run_one_pipeline(
            runtime_root / "run2",
            manifest=manifest,
            manifest_path_for_controls=Path(args.manifest),
            workers=args.workers,
            timeout=args.timeout,
            image=args.image,
            fixture_cache=runtime_root / "run1",
        )
        all_identical = True
        for fname in REPORT_FILES:
            p1 = runtime_root / "run1" / fname
            p2 = runtime_root / "run2" / fname
            h1 = file_sha256(p1) if p1.exists() else None
            h2 = file_sha256(p2) if p2.exists() else None
            same = h1 is not None and h1 == h2
            all_identical = all_identical and same
            determinism["files"][fname] = {
                "sha256_run1": h1,
                "sha256_run2": h2,
                "identical": same,
            }
        determinism["all_identical"] = all_identical
        determinism["run1_elapsed_seconds"] = run1["elapsed_seconds"]
        determinism["run2_elapsed_seconds"] = run2["elapsed_seconds"]
    atomic_write_json(runtime_root / "determinism.json", determinism)

    if args.out_reports:
        out = Path(args.out_reports)
        out.mkdir(parents=True, exist_ok=True)
        for fname in REPORT_FILES + ["download_log.json"]:
            src = runtime_root / "run1" / fname
            if src.exists():
                shutil.copy2(src, out / fname)
        shutil.copy2(runtime_root / "determinism.json", out / "determinism.json")
        print(f"wrote reports to {out}", flush=True)
    print(
        f"determinism all_identical={determinism['all_identical']}", flush=True
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
