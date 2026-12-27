#!/usr/bin/env python3
"""Bounded live CI smoke: cited failures + native controls + small mutation set.

Requires Docker and network access to huggingface.co for small config/code files
(never weights). Does not regenerate checked-in reports.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from coldbuffer.docker_runner import IMAGE_TAG, ensure_image  # noqa: E402
from coldbuffer.pipeline import read_json, run_cited  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runtime", default=str(ROOT / ".runtime" / "ci_live"))
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--image", default=IMAGE_TAG)
    args = ap.parse_args()
    runtime = Path(args.runtime)
    if runtime.exists():
        shutil.rmtree(runtime)
    runtime.mkdir(parents=True)
    ensure_image(args.image)

    cited = run_cited(
        runtime_dir=runtime / "cited",
        workers=min(args.workers, 4),
        timeout=60.0,
        image=args.image,
    )
    cited_report = cited["report"]
    dl = cited["download_summary"]
    print(
        f"[live] cited reproduced={cited_report['reproduced']}/{cited_report['total']} "
        f"downloads={dl['count']} weights={dl['weight_files_fetched']}"
    )
    assert cited_report["reproduced"] >= 3, cited_report
    assert dl["weight_files_fetched"] == 0
    assert set(dl["by_extension"]) <= {".json", ".py"}

    controls_rt = runtime / "controls"
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "experiments" / "run_controls.py"),
            "--runtime",
            str(controls_rt),
            "--workers",
            str(args.workers),
            "--timeout",
            "30",
            "--image",
            args.image,
        ],
        check=True,
    )
    controls = read_json(controls_rt / "controls.json")
    print(
        f"[live] controls scanned={controls['native_architectures_scanned']} "
        f"flagged={controls['flagged']} fp_rate={controls['fp_rate']}"
    )
    assert controls["native_architectures_scanned"] >= 50
    assert controls["fp_rate"] <= 0.02

    mutations_rt = runtime / "mutations"
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "experiments" / "run_mutations.py"),
            "--runtime",
            str(mutations_rt),
            "--workers",
            str(args.workers),
            "--timeout",
            "30",
            "--count",
            "16",
            "--clean-count",
            "4",
            "--image",
            args.image,
        ],
        check=True,
    )
    mutations = read_json(mutations_rt / "mutations.json")
    print(
        f"[live] mutations detected={mutations['detected']}/{mutations['injected_faults']} "
        f"recall={mutations['recall']} clean={mutations['clean_synthetic_ok']}/{mutations['clean_synthetic_controls']}"
    )
    assert mutations["injected_faults"] >= 16
    assert mutations["recall"] >= 0.95
    assert mutations["clean_synthetic_ok"] == mutations["clean_synthetic_controls"]
    print("[live] bounded live smoke passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
