"""Isolated Docker runner for untrusted Hub model code."""

from __future__ import annotations

import json
import shutil
import subprocess
import uuid
from pathlib import Path

IMAGE_TAG = "coldbuffer-runner:tf5.27.1-torch2.9.1"
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DOCKERFILE = PROJECT_ROOT / "docker" / "Dockerfile"

RESULT_MARKER = "COLD_BUFFER_RESULT_JSON:"


class DockerError(RuntimeError):
    pass


def docker_available() -> bool:
    return shutil.which("docker") is not None


def image_exists(tag: str = IMAGE_TAG) -> bool:
    if not docker_available():
        return False
    p = subprocess.run(
        ["docker", "image", "inspect", tag],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return p.returncode == 0


def build_image(tag: str = IMAGE_TAG) -> None:
    if not docker_available():
        raise DockerError("docker is not available")
    cmd = [
        "docker",
        "build",
        "-f",
        str(DOCKERFILE),
        "-t",
        tag,
        str(PROJECT_ROOT),
    ]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise DockerError(f"docker build failed: {p.stderr[-2000:]}")


def ensure_image(tag: str = IMAGE_TAG) -> None:
    if not image_exists(tag):
        build_image(tag)


def run_scan(
    fixture_dir: Path,
    *,
    emit_patch: bool = False,
    timeout: float = 60.0,
    image: str = IMAGE_TAG,
    memory: str = "4g",
    cpus: str = "1",
) -> dict:
    """Run the containerized scanner on a fixture directory.

    Isolation: --network none, --read-only, non-root uid 65534, --cap-drop ALL,
    no-new-privileges, memory capped at 4g, pids capped, tmpfs /tmp, only the
    fixture is mounted (read-only), no host HOME/secrets mounted.
    """
    name = f"cb-{uuid.uuid4().hex[:12]}"
    fixture_dir = fixture_dir.resolve()
    cmd = [
        "docker",
        "run",
        "--rm",
        "--name",
        name,
        "--network",
        "none",
        "--read-only",
        "--user",
        "65534:65534",
        "--cap-drop",
        "ALL",
        "--security-opt",
        "no-new-privileges",
        "--memory",
        memory,
        "--memory-swap",
        memory,
        "--pids-limit",
        "128",
        "--cpus",
        cpus,
        "--cpu-shares",
        "128",
        "--tmpfs",
        "/tmp:rw,nosuid,nodev,size=512m",
        "-e",
        "HOME=/tmp",
        "-e",
        "HF_HUB_OFFLINE=1",
        "-e",
        "TRANSFORMERS_OFFLINE=1",
        "-e",
        "PYTHONDONTWRITEBYTECODE=1",
        "-e",
        "CUDA_VISIBLE_DEVICES=",
        "-v",
        f"{fixture_dir}:/job/model:ro",
        image,
        "python",
        "/app/container_inspect.py",
        "/job/model",
    ]
    if emit_patch:
        cmd.append("--emit-patch")
    if shutil.which("nice"):
        cmd = ["nice", "-n", "10"] + cmd
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        stdout, stderr = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        subprocess.run(
            ["docker", "rm", "-f", name],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        try:
            stdout, _ = proc.communicate(timeout=5)
        except Exception:
            stdout = ""
        return {
            "schema": 1,
            "outcome": "timeout",
            "definitive": False,
            "stage": "container",
            "error_class": "Timeout",
            "timeout_seconds": timeout,
        }
    if proc.returncode != 0 and RESULT_MARKER not in stdout:
        return {
            "schema": 1,
            "outcome": "container_error",
            "definitive": False,
            "stage": "container",
            "error_class": f"Exit{proc.returncode}",
        }
    lines = [ln for ln in stdout.splitlines() if ln.startswith(RESULT_MARKER)]
    if not lines:
        return {
            "schema": 1,
            "outcome": "container_error",
            "definitive": False,
            "stage": "container",
            "error_class": "NoResultMarker",
        }
    try:
        return json.loads(lines[-1][len(RESULT_MARKER) :])
    except Exception:
        return {
            "schema": 1,
            "outcome": "container_error",
            "definitive": False,
            "stage": "container",
            "error_class": "InvalidResultJSON",
        }
