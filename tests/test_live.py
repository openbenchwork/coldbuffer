from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from coldbuffer.docker_runner import ensure_image, run_scan  # noqa: E402
from coldbuffer.hub import DownloadLog, prepare_fixture  # noqa: E402

pytestmark = pytest.mark.live


def test_live_docker_scan_clean_and_corrupted_and_patch(tmp_path):
    ensure_image()
    clean = run_scan(ROOT / "fixtures" / "tiny_remote_clean", emit_patch=True)
    assert clean["outcome"] == "clean"
    assert clean["definitive"] is True
    assert clean["mismatch_count"] == 0

    buggy = tmp_path / "buggy"
    shutil.copytree(ROOT / "fixtures" / "tiny_remote_missing", buggy)
    res = run_scan(buggy, emit_patch=True)
    assert res["outcome"] == "corrupted_buffers"
    assert res["mismatch_count"] > 0
    patch = res["patch"]
    assert patch["buffer_count"] >= 1
    patched = tmp_path / "patched"
    shutil.copytree(buggy, patched)
    with (patched / patch["file"]).open("a", encoding="utf-8") as fh:
        fh.write(patch["append"])
    res2 = run_scan(patched, emit_patch=False)
    assert res2["outcome"] == "clean"
    assert res2["mismatch_count"] == 0
    assert res2["non_persistent_buffers"] == res["non_persistent_buffers"]


def test_live_hub_cited_gte_metadata_only(tmp_path):
    ensure_image()
    log = DownloadLog()
    model_info = {
        "id": "Alibaba-NLP/gte-multilingual-base",
        "sha": "9bbca17d9273fd0d03d5725c7a4b0f6b45142062",
        "gated": False,
        "siblings": [{"rfilename": "config.json"}],
    }
    fixture = tmp_path / "gte"
    meta = prepare_fixture(
        "Alibaba-NLP/gte-multilingual-base",
        revision="9bbca17d9273fd0d03d5725c7a4b0f6b45142062",
        dest_dir=fixture,
        log=log,
        model_info=model_info,
        pinned_code_revisions={
            "Alibaba-NLP/new-impl": "40ced75c3017eb27626c9d4ea981bde21a2662f4"
        },
    )
    assert meta["revision"] == "9bbca17d9273fd0d03d5725c7a4b0f6b45142062"
    summary = log.summary()
    assert summary["weight_files_fetched"] == 0
    assert set(summary["by_extension"]) <= {".json", ".py"}
    res = run_scan(fixture, emit_patch=True)
    assert res["outcome"] == "corrupted_buffers"
    assert any("inv_freq" in n or n.endswith("position_ids") for n in res["mismatch_names"])
    assert res["patch"]["buffer_count"] >= 1
