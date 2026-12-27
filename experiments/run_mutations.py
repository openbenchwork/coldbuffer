#!/usr/bin/env python3
"""Injected buffer-fault mutation recall experiment (S4).

Generates synthetic remote-code models whose constructor computes non-persistent
buffers but whose _init_weights leaves them missing, zeroed, partial or altered
under Transformers 5 meta loading, then runs the real container scanner on each.
"""

from __future__ import annotations

import argparse
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from coldbuffer.docker_runner import IMAGE_TAG, run_scan  # noqa: E402
from coldbuffer.pipeline import atomic_write_json  # noqa: E402
from coldbuffer.synthetic import clean_specs, make_fixture, mutation_specs  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runtime", default=str(ROOT / ".runtime" / "mutations_run"))
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--timeout", type=float, default=30.0)
    ap.add_argument("--count", type=int, default=108)
    ap.add_argument("--clean-count", type=int, default=12)
    ap.add_argument("--image", default=IMAGE_TAG)
    args = ap.parse_args()

    runtime = Path(args.runtime)
    fixtures_root = runtime / "fixtures"
    fixtures_root.mkdir(parents=True, exist_ok=True)

    specs = mutation_specs(args.count)
    clean = clean_specs(args.clean_count)
    for spec in specs + clean:
        make_fixture(fixtures_root / spec["id"], spec)

    def run_one(spec: dict) -> dict:
        res = run_scan(
            fixtures_root / spec["id"],
            emit_patch=False,
            timeout=args.timeout,
            image=args.image,
        )
        expected_corrupted = spec["fault_mode"] != "clean"
        detected = bool(
            res.get("outcome") == "corrupted_buffers"
            and (res.get("mismatch_count") or 0) > 0
        )
        if expected_corrupted:
            ok = detected
        else:
            ok = res.get("outcome") == "clean" and (res.get("mismatch_count") or 0) == 0
        return {
            "id": spec["id"],
            "fault_mode": spec["fault_mode"],
            "variant": spec["variant"],
            "buffer_kinds": spec["buffer_kinds"],
            "num_hidden_layers": spec["num_hidden_layers"],
            "hidden_size": spec["hidden_size"],
            "expected_corrupted": expected_corrupted,
            "outcome": res.get("outcome"),
            "definitive": bool(res.get("definitive")),
            "mismatch_count": res.get("mismatch_count"),
            "mismatch_names": (res.get("mismatch_names") or [])[:8],
            "non_persistent_buffers": res.get("non_persistent_buffers"),
            "detected": detected if expected_corrupted else False,
            "clean_ok": ok if not expected_corrupted else None,
            "error_class": res.get("error_class"),
            "error_message": None if res.get("definitive") else res.get("error_message"),
        }

    rows = []
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(run_one, spec) for spec in specs + clean]
        for fut in as_completed(futs):
            rows.append(fut.result())
    rows.sort(key=lambda r: r["id"])
    injected = [r for r in rows if r["expected_corrupted"]]
    cleans = [r for r in rows if not r["expected_corrupted"]]
    detected = sum(1 for r in injected if r["detected"])
    clean_ok = sum(1 for r in cleans if r["clean_ok"])
    report = {
        "schema": 1,
        "injected_faults": len(injected),
        "detected": detected,
        "recall": (detected / len(injected)) if injected else 0.0,
        "clean_synthetic_controls": len(cleans),
        "clean_synthetic_ok": clean_ok,
        "results": rows,
    }
    atomic_write_json(runtime / "mutations.json", report)
    print(
        f"mutations: injected={len(injected)} detected={detected} "
        f"recall={report['recall']:.4f} clean={clean_ok}/{len(cleans)}"
    )
    for r in injected:
        if not r["detected"]:
            print("MISSED", r["id"], r["fault_mode"], r["outcome"], r["error_class"])
    for r in cleans:
        if not r["clean_ok"]:
            print("CLEAN_FAIL", r["id"], r["outcome"], r.get("error_message"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
