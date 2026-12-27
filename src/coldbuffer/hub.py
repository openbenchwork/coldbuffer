"""Hugging Face Hub metadata/code downloader for coldbuffer.

Strictly downloads only config.json and .py source files at pinned commits.
Weight files are never requested. Every request is recorded for the gate audit.
"""

from __future__ import annotations

import hashlib
import json
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

from . import __version__

HF_API = "https://huggingface.co/api"
HF_BASE = "https://huggingface.co"

ALLOWED_EXTS = {".py", ".json"}
WEIGHT_EXTS = {
    ".safetensors",
    ".bin",
    ".pt",
    ".pth",
    ".ckpt",
    ".gguf",
    ".onnx",
    ".h5",
    ".msgpack",
    ".tflite",
    ".ot",
    ".npz",
    ".arrow",
    ".parquet",
    ".pkl",
    ".pickle",
    ".hdf5",
    ".mlmodel",
    ".pb",
    ".engine",
    ".plan",
    ".mar",
    ".paddle",
}

MAX_CONFIG_BYTES = 512 * 1024
MAX_CODE_FILE_BYTES = 1024 * 1024
MAX_TOTAL_CODE_BYTES = 4 * 1024 * 1024
MAX_CODE_FILES = 80


class HubError(RuntimeError):
    pass


class FixtureError(RuntimeError):
    pass


@dataclass
class DownloadLog:
    entries: list[dict] = field(default_factory=list)
    lock: threading.Lock = field(default_factory=threading.Lock)

    def add(self, entry: dict) -> None:
        with self.lock:
            self.entries.append(entry)

    def sorted_entries(self) -> list[dict]:
        return sorted(
            self.entries,
            key=lambda e: (e.get("repo", ""), e.get("revision", ""), e.get("path", "")),
        )

    def summary(self) -> dict:
        entries = self.sorted_entries()
        by_ext: dict[str, int] = {}
        total_bytes = 0
        for e in entries:
            ext = Path(e["path"]).suffix.lower()
            by_ext[ext] = by_ext.get(ext, 0) + 1
            total_bytes += int(e.get("bytes", 0))
        weights = [
            e
            for e in entries
            if Path(e["path"]).suffix.lower() in WEIGHT_EXTS
            or Path(e["path"]).name.endswith(".index.json")
        ]
        return {
            "entries": entries,
            "count": len(entries),
            "total_bytes": total_bytes,
            "by_extension": dict(sorted(by_ext.items())),
            "weight_files_fetched": len(weights),
            "allowed_extensions": sorted(ALLOWED_EXTS),
        }


_DOWNLOAD_SEMAPHORE = threading.Semaphore(8)


def _request(
    url: str,
    *,
    max_bytes: int,
    timeout: float = 30.0,
    retries: int = 6,
) -> bytes:
    headers = {
        "User-Agent": f"coldbuffer/{__version__} (metadata/code-only scanner)",
        "Accept": "*/*",
    }
    last_exc: Exception | None = None
    with _DOWNLOAD_SEMAPHORE:
        for attempt in range(retries):
            req = urllib.request.Request(url, headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    cl = resp.headers.get("Content-Length")
                    if cl is not None and int(cl) > max_bytes:
                        raise FixtureError(
                            f"content-length {cl} exceeds cap {max_bytes} for {url}"
                        )
                    chunks = []
                    total = 0
                    while True:
                        chunk = resp.read(64 * 1024)
                        if not chunk:
                            break
                        total += len(chunk)
                        if total > max_bytes:
                            raise FixtureError(
                                f"download exceeds cap {max_bytes} for {url}"
                            )
                        chunks.append(chunk)
                    return b"".join(chunks)
            except urllib.error.HTTPError as exc:
                last_exc = exc
                if exc.code in (404, 401, 403):
                    raise HubError(f"HTTP {exc.code} for {url}") from exc
                if exc.code == 429 or exc.code >= 500:
                    retry_after = exc.headers.get("Retry-After") if exc.headers else None
                    try:
                        delay = float(retry_after) if retry_after else float(min(2**attempt, 8))
                    except ValueError:
                        delay = float(min(2**attempt, 8))
                    time.sleep(min(delay, 10.0))
                    continue
                raise HubError(f"HTTP {exc.code} for {url}") from exc
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                last_exc = exc
                time.sleep(min(2**attempt, 8))
                continue
    raise HubError(f"failed to fetch {url}: {last_exc}")


def api_get_json(path_or_url: str, *, max_bytes: int = 8 * 1024 * 1024) -> object:
    url = path_or_url if path_or_url.startswith("http") else HF_API + path_or_url
    return json.loads(_request(url, max_bytes=max_bytes).decode("utf-8"))


def list_custom_code_models(limit: int = 1000, offset: int = 0) -> list[dict]:
    q = urllib.parse.urlencode(
        {
            "filter": "custom_code",
            "sort": "downloads",
            "direction": -1,
            "limit": limit,
            "offset": offset,
            "full": "true",
        }
    )
    data = api_get_json(f"/models?{q}", max_bytes=32 * 1024 * 1024)
    if not isinstance(data, list):
        raise HubError("unexpected model list response")
    return data


def get_model_info(repo_id: str, revision: str | None = None) -> dict:
    encoded = urllib.parse.quote(repo_id, safe="/")
    if revision:
        rev = urllib.parse.quote(revision, safe="")
        data = api_get_json(f"/models/{encoded}/revision/{rev}")
    else:
        data = api_get_json(f"/models/{encoded}")
    if not isinstance(data, dict) or "id" not in data:
        raise HubError(f"unexpected model info for {repo_id}")
    return data


def _assert_allowed_path(path: str) -> None:
    p = Path(path)
    if p.name == "config.json":
        return
    if p.suffix.lower() != ".py":
        raise FixtureError(f"refusing non-code file {path!r}")
    if p.suffix.lower() in WEIGHT_EXTS:
        raise FixtureError(f"refusing weight file {path!r}")
    if p.name.endswith(".index.json"):
        raise FixtureError(f"refusing index file {path!r}")


def _download_file(
    *,
    repo_id: str,
    revision: str,
    path: str,
    dest: Path,
    log: DownloadLog,
    kind: str,
    max_bytes: int,
) -> bytes:
    _assert_allowed_path(path)
    quoted_repo = urllib.parse.quote(repo_id, safe="/")
    quoted_path = urllib.parse.quote(path, safe="/")
    url = f"{HF_BASE}/{quoted_repo}/resolve/{revision}/{quoted_path}"
    data = _request(url, max_bytes=max_bytes)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    log.add(
        {
            "repo": repo_id,
            "revision": revision,
            "path": path,
            "kind": kind,
            "url": url,
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        }
    )
    return data


def _rewrite_auto_map(
    config: dict,
    fixture_dir: Path,
    log: DownloadLog,
    cache: dict,
    pinned_code_revisions: dict[str, str] | None = None,
) -> dict:
    auto_map = config.get("auto_map")
    if not isinstance(auto_map, dict):
        return {"rewrites": [], "code_repos": []}
    pinned_code_revisions = pinned_code_revisions or {}
    rewrites = []
    code_repos = []
    new_auto_map = {}
    for key, value in auto_map.items():
        if not isinstance(value, str) or "--" not in value:
            new_auto_map[key] = value
            continue
        repo_id, rest = value.split("--", 1)
        if "/" not in repo_id:
            new_auto_map[key] = value
            continue
        if repo_id not in cache:
            pin = pinned_code_revisions.get(repo_id)
            info = get_model_info(repo_id, revision=pin) if pin else get_model_info(repo_id)
            if info.get("gated"):
                raise FixtureError(f"cross-repo code {repo_id} is gated")
            code_sha = info.get("sha")
            if not code_sha:
                raise FixtureError(f"cross-repo code {repo_id} has no sha")
            siblings = [
                s.get("rfilename", "")
                for s in info.get("siblings", [])
                if isinstance(s, dict)
            ]
            py_files = sorted(p for p in siblings if p.endswith(".py"))
            cache[repo_id] = {
                "sha": code_sha,
                "files": py_files,
                "downloaded": set(),
                "total_bytes": 0,
            }
        code_info = cache[repo_id]
        if code_info["sha"] not in code_repos:
            code_repos.append(code_info["sha"])
        base = rest.split(".")[0]
        for i, rel in enumerate(code_info["files"][:MAX_CODE_FILES]):
            if rel.count("/") > 5 or rel in code_info["downloaded"]:
                continue
            if code_info["total_bytes"] >= MAX_TOTAL_CODE_BYTES:
                break
            # Only fetch files relevant to the referenced module path and its
            # package neighbours (plus top-level helpers).
            if i >= 20 and "/" in rel and not rel.split("/")[0] == base:
                continue
            dest = fixture_dir / rel
            try:
                data = _download_file(
                    repo_id=repo_id,
                    revision=code_info["sha"],
                    path=rel,
                    dest=dest,
                    log=log,
                    kind="cross_repo_code",
                    max_bytes=MAX_CODE_FILE_BYTES,
                )
            except (HubError, FixtureError):
                continue
            code_info["downloaded"].add(rel)
            code_info["total_bytes"] += len(data)
        rewrites.append(
            {
                "key": key,
                "from": value,
                "to": rest,
                "code_repo": repo_id,
                "code_revision": code_info["sha"],
            }
        )
        new_auto_map[key] = rest
    config["auto_map"] = new_auto_map
    return {
        "rewrites": rewrites,
        "code_repos": [
            {"repo": r, "revision": cache[r]["sha"]}
            for r in sorted(cache)
            if any(w["code_repo"] == r for w in rewrites)
        ],
    }


def prepare_fixture(
    repo_id: str,
    *,
    revision: str | None = None,
    dest_dir: Path,
    log: DownloadLog,
    model_info: dict | None = None,
    pinned_code_revisions: dict[str, str] | None = None,
) -> dict:
    """Download config + code only for a pinned repo into ``dest_dir``.

    Returns fixture metadata including pinned revisions and auto_map rewrites.
    Refuses gated repos and weight files.
    """
    if model_info is None:
        model_info = get_model_info(repo_id, revision)
    if model_info.get("gated"):
        raise FixtureError(f"{repo_id} is gated")
    sha = model_info.get("sha")
    if not sha:
        raise FixtureError(f"{repo_id} has no pinned sha")
    if revision and revision != sha:
        # If caller gave a branch name, pin to what the API resolved to.
        revision = sha
    siblings = model_info.get("siblings") or []
    filenames = sorted(
        s.get("rfilename", "") for s in siblings if isinstance(s, dict)
    )
    if "config.json" not in filenames:
        raise FixtureError(f"{repo_id} has no config.json")

    if dest_dir.exists():
        import shutil

        shutil.rmtree(dest_dir)
    dest_dir.mkdir(parents=True)

    raw_config = _download_file(
        repo_id=repo_id,
        revision=sha,
        path="config.json",
        dest=dest_dir / "config.json",
        log=log,
        kind="config",
        max_bytes=MAX_CONFIG_BYTES,
    )
    try:
        config = json.loads(raw_config.decode("utf-8"))
    except Exception as exc:
        raise FixtureError(f"invalid config.json for {repo_id}: {exc}") from exc

    py_files = [
        p
        for p in filenames
        if p.endswith(".py") and p.count("/") <= 5
    ][:MAX_CODE_FILES]
    total = 0
    downloaded_code = []
    for rel in py_files:
        if total >= MAX_TOTAL_CODE_BYTES:
            break
        try:
            data = _download_file(
                repo_id=repo_id,
                revision=sha,
                path=rel,
                dest=dest_dir / rel,
                log=log,
                kind="code",
                max_bytes=MAX_CODE_FILE_BYTES,
            )
        except FixtureError:
            raise
        except HubError:
            continue
        total += len(data)
        downloaded_code.append(rel)

    cache: dict = {}
    rewrite_info = _rewrite_auto_map(
        config,
        dest_dir,
        log,
        cache,
        pinned_code_revisions=pinned_code_revisions,
    )
    (dest_dir / "config.json").write_text(
        json.dumps(config, indent=2, sort_keys=True) + "\n"
    )

    if not config.get("auto_map"):
        raise FixtureError(f"{repo_id} config has no auto_map")
    if not list(dest_dir.rglob("*.py")):
        raise FixtureError(f"{repo_id} has no model code files")

    meta = {
        "repo": repo_id,
        "revision": sha,
        "gated": bool(model_info.get("gated")),
        "downloads": model_info.get("downloads"),
        "pipeline_tag": model_info.get("pipeline_tag"),
        "config_model_type": config.get("model_type"),
        "architectures": config.get("architectures"),
        "auto_map": sorted(config.get("auto_map", {}).keys()),
        "auto_map_rewrites": rewrite_info["rewrites"],
        "code_repos": rewrite_info["code_repos"],
        "code_files": sorted(downloaded_code),
        "code_bytes": total,
    }
    (dest_dir.parent / (dest_dir.name + ".meta.json")).write_text(
        json.dumps(meta, indent=2, sort_keys=True) + "\n"
    )
    return meta


def is_candidate(model_info: dict) -> bool:
    if model_info.get("gated"):
        return False
    siblings = model_info.get("siblings") or []
    names = [s.get("rfilename", "") for s in siblings if isinstance(s, dict)]
    if "config.json" not in names:
        return False
    has_py = any(n.endswith(".py") for n in names)
    if not has_py:
        return False
    return True
