"""coldbuffer command line interface."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path

from . import __version__
from .docker_runner import (
    IMAGE_TAG,
    DockerError,
    build_image,
    ensure_image,
    image_exists,
    run_scan,
)
from .hub import DownloadLog, FixtureError, HubError, prepare_fixture


def _print_result(result: dict, as_json: bool, downloads: dict | None = None) -> None:
    if as_json:
        payload = {"result": result}
        if downloads is not None:
            payload["downloads"] = {
                k: v
                for k, v in downloads.items()
                if k != "entries"
            }
        print(json.dumps(payload, indent=2, sort_keys=True))
        return
    print(f"outcome: {result.get('outcome')} (definitive={result.get('definitive')})")
    if result.get("model_class"):
        print(
            f"model_class: {result.get('model_class')} "
            f"auto_class={result.get('auto_class')} "
            f"config_shim={result.get('config_shim')}"
        )
    if result.get("non_persistent_buffers") is not None:
        print(
            f"non_persistent_buffers: {result.get('non_persistent_buffers')} "
            f"mismatched: {result.get('mismatch_count')}"
        )
    if result.get("mismatch_names"):
        print("mismatched buffers:")
        for name in result["mismatch_names"]:
            print(f"  - {name}")
    if result.get("missing_api"):
        print(
            f"removed transformers API: {result.get('missing_api')} "
            f"from {result.get('missing_module')}"
        )
    if result.get("error_class"):
        print(
            f"error: {result.get('error_class')} at stage {result.get('stage')} "
            f"(missing_module={result.get('missing_module')})"
        )
    patch = result.get("patch")
    if patch:
        print(
            f"patch generated: {patch.get('buffer_count')} buffers, "
            f"{patch.get('patch_bytes')} bytes in {patch.get('file')} "
            f"(sha256={patch.get('patch_sha256')})"
        )


def cmd_build_image(args: argparse.Namespace) -> int:
    try:
        build_image(args.image)
    except DockerError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(f"built image {args.image}")
    return 0


def cmd_inspect(args: argparse.Namespace) -> int:
    fixture = Path(args.fixture).resolve()
    if not (fixture / "config.json").is_file():
        print(f"{fixture} has no config.json", file=sys.stderr)
        return 2
    ensure_image(args.image)
    result = run_scan(
        fixture,
        emit_patch=args.emit_patch,
        timeout=args.timeout,
        image=args.image,
    )
    _print_result(result, args.json)
    if args.save_patch and result.get("patch"):
        out = Path(args.save_patch)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(result["patch"]["append"])
        print(f"patch block written to {out}")
    return 0


def cmd_scan_hub(args: argparse.Namespace) -> int:
    assert args.repo and (args.revision or args.repo)
    log = DownloadLog()
    tmp = Path(tempfile.mkdtemp(prefix="coldbuffer-"))
    fixture = tmp / "fixture"
    try:
        try:
            model_info = None
            if args.revision:
                from .hub import get_model_info

                model_info = get_model_info(args.repo, revision=args.revision)
            prepare_fixture(
                args.repo,
                revision=args.revision,
                dest_dir=fixture,
                log=log,
                model_info=model_info,
            )
        except (FixtureError, HubError, OSError) as exc:
            print(f"fixture error: {type(exc).__name__}: {exc}", file=sys.stderr)
            return 2
        ensure_image(args.image)
        result = run_scan(
            fixture,
            emit_patch=args.emit_patch,
            timeout=args.timeout,
            image=args.image,
        )
        _print_result(result, args.json, downloads=log.summary())
        if args.save_patch and result.get("patch"):
            out = Path(args.save_patch)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(result["patch"]["append"])
            print(f"patch block written to {out}")
        if args.emit_patch and result.get("patch") and args.patch_out:
            outdir = Path(args.patch_out)
            outdir.mkdir(parents=True, exist_ok=True)
            name = args.repo.replace("/", "__")
            (outdir / f"{name}.patch.py").write_text(result["patch"]["append"])
            print(f"patch written to {outdir / (name + '.patch.py')}")
        return 0
    finally:
        if not args.keep_fixture:
            shutil.rmtree(tmp, ignore_errors=True)


def cmd_patch(args: argparse.Namespace) -> int:
    fixture = Path(args.fixture).resolve()
    out_dir = Path(args.out_dir)
    ensure_image(args.image)
    result = run_scan(
        fixture,
        emit_patch=True,
        timeout=args.timeout,
        image=args.image,
    )
    patch = result.get("patch")
    if result.get("outcome") != "corrupted_buffers" or not patch:
        _print_result(result, False)
        print("no patch needed or no patch generated")
        return 0 if result.get("outcome") == "clean" else 1
    if out_dir.exists():
        shutil.rmtree(out_dir)
    shutil.copytree(fixture, out_dir)
    target = out_dir / patch.get("file", "modeling.py")
    if not target.is_file():
        candidates = list(out_dir.rglob(patch.get("file", "modeling.py")))
        if not candidates:
            print(f"patch target {patch.get('file')} not found", file=sys.stderr)
            return 1
        target = candidates[0]
    with target.open("a", encoding="utf-8") as fh:
        fh.write(patch["append"])
    print(
        f"wrote patched fixture to {out_dir} "
        f"({patch['buffer_count']} buffers restored, patch sha256={patch['patch_sha256']})"
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        prog="coldbuffer",
        description=(
            "Find Hugging Face Hub remote-code models whose non-persistent "
            "buffers Transformers 5 leaves uninitialized after from_pretrained, "
            "and generate an _init_weights patch."
        ),
    )
    ap.add_argument("--version", action="version", version=f"coldbuffer {__version__}")
    ap.add_argument(
        "--image",
        default=IMAGE_TAG,
        help=f"runner Docker image (default: {IMAGE_TAG})",
    )
    sub = ap.add_subparsers(dest="command", required=True)

    p_build = sub.add_parser("build-image", help="build the pinned runner Docker image")
    p_build.set_defaults(func=cmd_build_image)

    p_inspect = sub.add_parser(
        "inspect",
        help="scan a local fixture directory (config.json + remote code)",
        description="Scan a local fixture directory inside the isolated Docker runner.",
    )
    p_inspect.add_argument("fixture")
    p_inspect.add_argument("--emit-patch", action="store_true")
    p_inspect.add_argument("--save-patch", help="write generated _init_weights block here")
    p_inspect.add_argument("--json", action="store_true")
    p_inspect.add_argument("--timeout", type=float, default=90.0)
    p_inspect.set_defaults(func=cmd_inspect)

    p_scan = sub.add_parser(
        "scan-hub",
        help="download only config.json + *.py at a pinned Hub commit and scan",
        description="Download only config.json + *.py at a pinned Hub commit and scan it in the isolated runner.",
    )
    p_scan.add_argument("repo")
    p_scan.add_argument("--revision", help="commit sha or branch/tag (pinned in report)")
    p_scan.add_argument("--emit-patch", action="store_true")
    p_scan.add_argument("--save-patch", help="write generated _init_weights block here")
    p_scan.add_argument(
        "--patch-out", help="with --emit-patch, write <repo>.patch.py here"
    )
    p_scan.add_argument("--keep-fixture", action="store_true")
    p_scan.add_argument("--json", action="store_true")
    p_scan.add_argument("--timeout", type=float, default=120.0)
    p_scan.set_defaults(func=cmd_scan_hub)

    p_patch = sub.add_parser(
        "patch",
        help="generate and apply the _init_weights patch to a local fixture copy",
        description="Scan a fixture, generate an _init_weights buffer patch, and write a patched copy.",
    )
    p_patch.add_argument("fixture")
    p_patch.add_argument("out_dir")
    p_patch.add_argument("--timeout", type=float, default=90.0)
    p_patch.set_defaults(func=cmd_patch)
    return ap


def main(argv: list[str] | None = None) -> int:
    ap = build_parser()
    args = ap.parse_args(argv)
    if args.command == "build-image" and not image_exists(args.image):
        pass
    try:
        return int(args.func(args) or 0)
    except DockerError as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
