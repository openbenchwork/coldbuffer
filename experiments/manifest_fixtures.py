#!/usr/bin/env python3
"""Write reports/fixtures_manifest.json for the checked-in fixtures/ tree."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 5 * 1024 * 1024


def main() -> int:
    fixtures = ROOT / "fixtures"
    entries = []
    total = 0
    for p in sorted(fixtures.rglob("*")):
        if p.is_file():
            data = p.read_bytes()
            total += len(data)
            entries.append(
                {
                    "path": str(p.relative_to(ROOT)),
                    "bytes": len(data),
                    "sha256": hashlib.sha256(data).hexdigest(),
                }
            )
    out = {
        "schema": 1,
        "fixtures_root": "fixtures",
        "file_count": len(entries),
        "total_bytes": total,
        "limit_bytes": LIMIT,
        "within_limit": total <= LIMIT,
        "files": entries,
    }
    reports = ROOT / "reports"
    reports.mkdir(exist_ok=True)
    (reports / "fixtures_manifest.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(f"fixtures: {len(entries)} files, {total} bytes (limit {LIMIT})")
    return 0 if total <= LIMIT else 1


if __name__ == "__main__":
    raise SystemExit(main())
