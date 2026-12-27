#!/usr/bin/env python3
"""Native-architecture negative controls for coldbuffer.

Builds shrunken config-only fixtures for built-in (non-remote-code) model
architectures and scans them with the same container scanner. Native
architectures should come back clean; any flagged architecture is a false
positive (S3).

Usage:
  uv run python experiments/run_controls.py --runtime .runtime/controls_run
"""

from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from coldbuffer.container_inspect import shrink_config_dict  # noqa: E402
from coldbuffer.docker_runner import IMAGE_TAG, run_scan  # noqa: E402
from coldbuffer.pipeline import atomic_write_json  # noqa: E402

NATIVE_TYPES = [
    "bert",
    "roberta",
    "distilbert",
    "albert",
    "electra",
    "deberta",
    "deberta-v2",
    "xlm-roberta",
    "xlm-roberta-xl",
    "xlnet",
    "gpt2",
    "gptj",
    "gpt_neo",
    "gpt_neox",
    "gpt_bigcode",
    "llama",
    "mistral",
    "mixtral",
    "qwen2",
    "qwen3",
    "qwen3_moe",
    "gemma",
    "gemma2",
    "gemma3",
    "gemma3_text",
    "phi",
    "phi3",
    "falcon",
    "mpt",
    "bloom",
    "opt",
    "bart",
    "t5",
    "mt5",
    "marian",
    "pegasus",
    "mbart",
    "longt5",
    "led",
    "whisper",
    "wav2vec2",
    "hubert",
    "clap",
    "vit",
    "deit",
    "beit",
    "convnext",
    "resnet",
    "swin",
    "swin2sr",
    "segformer",
    "detr",
    "yolos",
    "dinov2",
    "vit_mae",
    "clip",
    "siglip",
    "blip",
    "mamba",
    "rwkv",
    "recurrent_gemma",
    "starcoder2",
    "cohere",
    "persimmon",
    "olmo",
    "stablelm",
    "modernbert",
    "granite",
    "internlm2",
    "deepseek_v3",
    "smollm3",
    "exaone",
    "gpt_oss",
    "jamba",
    "zamba",
    "zamba2",
    "samba",
    "lfm2",
    "lfm2_moe",
    "seed_oss",
    "glm",
    "glm4",
    "glm4_moe",
]


def build_native_fixture(model_type: str, dest: Path) -> dict | None:
    from transformers.models.auto.configuration_auto import CONFIG_MAPPING

    if model_type not in CONFIG_MAPPING:
        return None
    cls = CONFIG_MAPPING[model_type]
    try:
        cfg = cls()
        raw = cfg.to_dict()
        raw.pop("_name_or_path", None)
        shrunk = shrink_config_dict(raw)
        shrunk["model_type"] = model_type
        # Verify the config class accepts the shrunk dict (host-side validation).
        cls.from_dict(shrunk)
    except Exception as exc:
        return {"model_type": model_type, "prepare_error": type(exc).__name__}
    if dest.exists():
        import shutil

        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    (dest / "config.json").write_text(json.dumps(shrunk, indent=2, sort_keys=True))
    return {"model_type": model_type, "config_class": cls.__name__}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runtime", default=str(ROOT / ".runtime" / "controls_run"))
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--timeout", type=float, default=30.0)
    ap.add_argument("--image", default=IMAGE_TAG)
    args = ap.parse_args()
    runtime = Path(args.runtime)
    runtime.mkdir(parents=True, exist_ok=True)
    fixtures_root = runtime / "fixtures"
    fixtures_root.mkdir(exist_ok=True)

    prepared = []
    prepare_failures = []
    for mt in NATIVE_TYPES:
        dest = fixtures_root / mt
        info = build_native_fixture(mt, dest)
        if info is None:
            prepare_failures.append({"model_type": mt, "prepare_error": "not_in_CONFIG_MAPPING"})
        elif info.get("prepare_error"):
            prepare_failures.append(info)
        else:
            prepared.append(info)

    def one(info: dict) -> dict:
        mt = info["model_type"]
        res = run_scan(
            fixtures_root / mt, emit_patch=False, timeout=args.timeout, image=args.image
        )
        return {
            "model_type": mt,
            "config_class": info["config_class"],
            "outcome": res.get("outcome"),
            "definitive": bool(res.get("definitive")),
            "error_class": res.get("error_class"),
            "model_class": res.get("model_class"),
            "non_persistent_buffers": res.get("non_persistent_buffers"),
            "mismatch_count": res.get("mismatch_count"),
            "mismatch_names": (res.get("mismatch_names") or [])[:8],
            "checkpoint_bytes": res.get("checkpoint_bytes"),
        }

    results = []
    if prepared:
        with ThreadPoolExecutor(max_workers=min(args.workers, len(prepared))) as ex:
            futs = [ex.submit(one, info) for info in prepared]
            for fut in as_completed(futs):
                try:
                    results.append(fut.result())
                except Exception as exc:
                    results.append(
                        {
                            "model_type": "worker_error",
                            "outcome": "worker_error",
                            "definitive": False,
                            "error_class": type(exc).__name__,
                        }
                    )
    results.sort(key=lambda r: r["model_type"])
    scanned = [r for r in results if r["definitive"]]
    flagged = [r for r in scanned if r["outcome"] != "clean"]
    report = {
        "schema": 1,
        "native_architectures_attempted": len(results),
        "native_architectures_scanned": len(scanned),
        "flagged": len(flagged),
        "fp_rate": (len(flagged) / len(scanned)) if scanned else 0.0,
        "results": results,
        "prepare_failures": prepare_failures,
    }
    atomic_write_json(runtime / "controls.json", report)
    print(
        f"controls: prepared={len(prepared)} scanned={len(scanned)} "
        f"flagged={len(flagged)} fp_rate={report['fp_rate']:.4f}"
    )
    for r in flagged:
        print("FLAGGED", r["model_type"], r["outcome"], r.get("mismatch_names"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
