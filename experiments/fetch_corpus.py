#!/usr/bin/env python3
"""Snapshot a deterministic custom-code corpus manifest from the Hub API.

Only metadata (repo id, pinned sha, download count, file names) is stored.
No weights are fetched.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from coldbuffer.hub import is_candidate, list_custom_code_models  # noqa: E402


def build_manifest(eligible_limit: int = 600, pages: int = 3) -> list[dict]:
    raw: list[dict] = []
    seen: set[str] = set()
    for page in range(pages):
        batch = list_custom_code_models(limit=1000, offset=page * 1000)
        if not batch:
            break
        for m in batch:
            rid = m.get("id")
            if not rid or rid in seen:
                continue
            seen.add(rid)
            raw.append(m)
        if len(raw) >= 3000:
            break
    eligible = []
    for m in raw:
        if not is_candidate(m):
            continue
        siblings = m.get("siblings") or []
        names = sorted(
            s.get("rfilename", "") for s in siblings if isinstance(s, dict)
        )
        py_files = [n for n in names if n.endswith(".py") and n.count("/") <= 5]
        if not py_files:
            continue
        eligible.append(
            {
                "repo": m["id"],
                "revision": m["sha"],
                "downloads": m.get("downloads"),
                "pipeline_tag": m.get("pipeline_tag"),
                "files": ["config.json"] + py_files[:80],
            }
        )
        if len(eligible) >= eligible_limit:
            break
    for i, e in enumerate(eligible, 1):
        e["rank"] = i
    return eligible


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--out",
        default=str(ROOT / "experiments" / "corpus_manifest.json"),
    )
    ap.add_argument("--limit", type=int, default=600)
    args = ap.parse_args()
    manifest = build_manifest(eligible_limit=args.limit)
    Path(args.out).write_text(json.dumps(manifest, indent=2, sort_keys=False) + "\n")
    print(f"wrote {len(manifest)} candidates to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
