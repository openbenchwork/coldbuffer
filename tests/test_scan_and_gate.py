from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def _load_gate_module():
    spec = importlib.util.spec_from_file_location(
        "coldbuffer_check_gate", ROOT / "experiments" / "check_gate.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def _make_evidence(tmp_path: Path, monkeypatch, *, overrides: dict | None = None) -> Path:
    gate_mod = _load_gate_module()
    fixtures = tmp_path / "fixtures"
    (fixtures / "tiny").mkdir(parents=True)
    (fixtures / "tiny" / "config.json").write_text('{"a": 1}')
    monkeypatch.setattr(gate_mod, "FIXTURES_DIR", fixtures)
    monkeypatch.setattr(gate_mod, "ROOT", tmp_path)

    rd = tmp_path / "reports"
    rd.mkdir()

    scan_results = []
    for i in range(10):
        scan_results.append(
            {"repo": f"corrupt/r{i}", "revision": "a" * 40, "outcome": "corrupted_buffers", "definitive": True}
        )
    for i in range(10):
        scan_results.append(
            {"repo": f"api/r{i}", "revision": "b" * 40, "outcome": "removed_api_import_error", "definitive": True}
        )
    for i in range(180):
        scan_results.append(
            {"repo": f"clean/r{i}", "revision": "c" * 40, "outcome": "clean", "definitive": True}
        )
    for i in range(110):
        scan_results.append(
            {"repo": f"err/r{i}", "revision": "d" * 40, "outcome": "config_error", "definitive": False}
        )
    scan_results.sort(key=lambda r: r["repo"])
    scan = {
        "schema": 1,
        "attempted": 310,
        "definitive": 200,
        "affected": 20,
        "corrupted": 10,
        "removed_api": 10,
        "clean": 180,
        "skipped": 0,
        "max_checkpoint_bytes": 123456,
        "oversized_fixture_rejections": 0,
        "results": scan_results,
    }
    cited = {
        "schema": 1,
        "reproduced": 4,
        "total": 5,
        "results": [
            {"id": i, "repo": f"cited/{i}", "revision": "e" * 40, "outcome": "corrupted_buffers" if j != 2 else "missing_dependency", "reproduced": j != 2, "observed": "ok", "config_shim": None, "code_repos": []}
            for j, i in enumerate(
                [
                    "gte-multilingual-base",
                    "EXAONE-3.0",
                    "Ling-2.6-flash",
                    "internlm2",
                    "deepseek-moe-import",
                ]
            )
        ],
    }
    controls = {
        "schema": 1,
        "native_architectures_attempted": 55,
        "native_architectures_scanned": 50,
        "flagged": 0,
        "fp_rate": 0.0,
        "results": [
            {"model_type": f"m{i}", "outcome": "clean", "definitive": True}
            for i in range(50)
        ],
    }
    mutations = {
        "schema": 1,
        "injected_faults": 100,
        "detected": 96,
        "recall": 0.96,
        "clean_synthetic_controls": 10,
        "clean_synthetic_ok": 10,
        "results": [],
    }
    patch_eval = {
        "schema": 1,
        "corrupted_cases": 10,
        "fixed": 8,
        "fix_rate": 0.8,
        "results": [
            {
                "kind": "scan",
                "id": f"corrupt/r{i}",
                "fixed": i < 8,
                "buffers_bitwise_equal": i < 8,
            }
            for i in range(10)
        ],
    }
    downloads = {
        "schema": 1,
        "entries": [
            {"repo": "a/b", "revision": "a" * 40, "path": "config.json", "bytes": 10},
            {"repo": "a/b", "revision": "a" * 40, "path": "modeling.py", "bytes": 20},
        ],
        "count": 2,
        "total_bytes": 30,
        "by_extension": {".json": 1, ".py": 1},
        "weight_files_fetched": 0,
    }
    overrides = overrides or {}
    if "scan" in overrides:
        overrides["scan"](scan)
    if "cited" in overrides:
        overrides["cited"](cited)
    if "controls" in overrides:
        overrides["controls"](controls)
    if "mutations" in overrides:
        overrides["mutations"](mutations)
    if "patch_eval" in overrides:
        overrides["patch_eval"](patch_eval)
    if "downloads" in overrides:
        overrides["downloads"](downloads)

    files = {
        "scan.json": scan,
        "cited.json": cited,
        "controls.json": controls,
        "mutations.json": mutations,
        "patch_eval.json": patch_eval,
        "download_log.json": downloads,
    }
    for name, obj in files.items():
        (rd / name).write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n")
    det_files = {}
    for name in ["scan.json", "cited.json", "controls.json", "mutations.json", "patch_eval.json"]:
        h = hashlib.sha256((rd / name).read_bytes()).hexdigest()
        det_files[name] = {"sha256_run1": h, "sha256_run2": h, "identical": True}
    det = {"schema": 1, "files": det_files, "all_identical": True}
    if "determinism" in overrides:
        overrides["determinism"](det)
    (rd / "determinism.json").write_text(json.dumps(det, indent=2, sort_keys=True) + "\n")
    monkeypatch.setattr(gate_mod, "REPORTS", rd)
    return rd


def _gate(tmp_path, monkeypatch, overrides=None):
    rd = _make_evidence(tmp_path, monkeypatch, overrides=overrides)
    gate_mod = _load_gate_module()
    return gate_mod.compute_gate(rd)


def test_gate_passes_with_fully_passing_evidence(tmp_path, monkeypatch):
    gate = _gate(tmp_path, monkeypatch)
    assert gate["all_success_passed"] is True
    assert gate["kill_triggered"] is False
    assert gate["gate_passed"] is True
    assert [c["id"] for c in gate["criteria"]] == ["S1", "S2", "S3", "S4", "S5", "S6"]
    assert [k["id"] for k in gate["kill_criteria"]] == ["K1", "K2", "K3"]


def test_gate_s1_attempted_threshold_and_weight_guard(tmp_path, monkeypatch):
    gate = _gate(
        tmp_path,
        monkeypatch,
        overrides={"scan": lambda s: s.update(attempted=299)},
    )
    s1 = gate["criteria"][0]
    assert s1["passed"] is False and gate["gate_passed"] is False
    gate2 = _gate(
        tmp_path / "b",
        monkeypatch,
        overrides={"downloads": lambda d: d.update(weight_files_fetched=1)},
    )
    assert gate2["criteria"][0]["passed"] is False


def test_gate_s2_and_kill_k2(tmp_path, monkeypatch):
    def only_two(c):
        for i, r in enumerate(c["results"]):
            r["reproduced"] = i < 2
        c["reproduced"] = 2

    gate = _gate(tmp_path, monkeypatch, overrides={"cited": only_two})
    assert gate["criteria"][1]["passed"] is False
    assert gate["kill_criteria"][1]["triggered"] is True
    assert gate["gate_passed"] is False


def test_gate_s3_and_kill_k3_fp_thresholds(tmp_path, monkeypatch):
    gate = _gate(
        tmp_path / "a",
        monkeypatch,
        overrides={"controls": lambda c: c.update(flagged=2)},
    )
    assert gate["criteria"][2]["passed"] is False
    assert gate["kill_criteria"][2]["triggered"] is False  # 4% <= 5% kill
    gate2 = _gate(
        tmp_path / "b",
        monkeypatch,
        overrides={"controls": lambda c: c.update(flagged=3)},
    )
    assert gate2["criteria"][2]["passed"] is False
    assert gate2["kill_criteria"][2]["triggered"] is True  # 6% > 5%


def test_gate_s4_recall_threshold(tmp_path, monkeypatch):
    gate = _gate(
        tmp_path,
        monkeypatch,
        overrides={"mutations": lambda m: m.update(detected=94, recall=0.94)},
    )
    assert gate["criteria"][3]["passed"] is False
    assert gate["gate_passed"] is False


def test_gate_s5_patch_fix_rate_threshold(tmp_path, monkeypatch):
    def seven_fixed(p):
        p["fixed"] = 7
        p["fix_rate"] = 0.7
        for i, r in enumerate(p["results"]):
            r["fixed"] = i < 7
            r["buffers_bitwise_equal"] = i < 7

    gate = _gate(tmp_path, monkeypatch, overrides={"patch_eval": seven_fixed})
    assert gate["criteria"][4]["passed"] is False


def test_gate_s6_determinism_and_kill_k1(tmp_path, monkeypatch):
    gate = _gate(
        tmp_path / "a",
        monkeypatch,
        overrides={"determinism": lambda d: d.update(all_identical=False)},
    )
    assert gate["criteria"][5]["passed"] is False

    def fewer_affected(s):
        # Flip most affected results to clean while keeping counts otherwise valid.
        count = 0
        for r in s["results"]:
            if r["outcome"] in ("corrupted_buffers", "removed_api_import_error"):
                count += 1
                if count > 9:
                    r["outcome"] = "clean"

    gate2 = _gate(tmp_path / "b", monkeypatch, overrides={"scan": fewer_affected})
    assert gate2["kill_criteria"][0]["triggered"] is True
    assert gate2["gate_passed"] is False


def test_check_gate_cli_writes_and_verifies_fresh(tmp_path, monkeypatch):
    rd = _make_evidence(tmp_path, monkeypatch)
    gate_mod = _load_gate_module()
    monkeypatch.setattr(sys, "argv", ["check_gate.py", "--reports-dir", str(rd)])
    assert gate_mod.main() == 0
    gate = json.loads((rd / "gate.json").read_text())
    assert gate["gate_passed"] is True
    monkeypatch.setattr(
        sys, "argv", ["check_gate.py", "--reports-dir", str(rd), "--verify-fresh"]
    )
    assert gate_mod.main() == 0
    scan = json.loads((rd / "scan.json").read_text())
    scan["attempted"] = 1
    (rd / "scan.json").write_text(json.dumps(scan))
    assert gate_mod.main() == 1


def test_cli_help_and_version():
    env = dict(os.environ)
    env["PYTHONPATH"] = str(ROOT / "src")
    p = subprocess.run(
        [sys.executable, "-m", "coldbuffer", "--version"],
        capture_output=True,
        text=True,
        env=env,
    )
    assert p.returncode == 0
    assert "coldbuffer 0.1.0" in p.stdout
    p2 = subprocess.run(
        [sys.executable, "-m", "coldbuffer", "scan-hub", "--help"],
        capture_output=True,
        text=True,
        env=env,
    )
    assert p2.returncode == 0
    assert "--revision" in p2.stdout


def test_in_process_scan_clean_and_corrupted_patch_offline(tmp_path):
    from coldbuffer.container_inspect import scan_fixture

    clean = scan_fixture(str(ROOT / "fixtures" / "tiny_remote_clean"), emit_patch=True)
    assert clean["outcome"] == "clean"
    assert clean["definitive"] is True
    assert clean["mismatch_count"] == 0
    assert clean["non_persistent_buffers"] > 0

    buggy_src = ROOT / "fixtures" / "tiny_remote_missing"
    buggy = tmp_path / "buggy"
    shutil.copytree(buggy_src, buggy)
    res = scan_fixture(str(buggy), emit_patch=True)
    assert res["outcome"] == "corrupted_buffers"
    assert res["definitive"] is True
    assert res["mismatch_count"] == res["non_persistent_buffers"]
    patch = res["patch"]
    assert patch["class_name"] == "CBModel"
    assert patch["buffer_count"] >= 1

    patched = tmp_path / "patched"
    shutil.copytree(buggy, patched)
    target = patched / patch["file"]
    with target.open("a", encoding="utf-8") as fh:
        fh.write(patch["append"])
    # The container runs one scan per process; in this in-process test clear
    # transformers' dynamic-module sys.modules cache so the patched file reloads.
    for name in list(sys.modules):
        if name.startswith("transformers_modules"):
            del sys.modules[name]
    res2 = scan_fixture(str(patched), emit_patch=False)
    assert res2["outcome"] == "clean"
    assert res2["mismatch_count"] == 0
    assert res2["non_persistent_buffers"] == res["non_persistent_buffers"]


def test_pipeline_prepare_helper_forwards_repo_id_and_retries(monkeypatch):
    from coldbuffer import pipeline
    from coldbuffer.hub import HubError

    captured = {}

    def fake_prepare(**kwargs):
        captured.update(kwargs)
        return {"repo": kwargs["repo_id"]}

    monkeypatch.setattr(pipeline, "prepare_fixture", fake_prepare)
    out = pipeline._prepare_fixture_with_retries(repo_id="org/model", revision="abc")
    assert out == {"repo": "org/model"}
    assert captured["repo_id"] == "org/model"
    assert captured["revision"] == "abc"

    calls = {"n": 0}

    def flaky_prepare(**kwargs):
        calls["n"] += 1
        if calls["n"] < 3:
            raise HubError("transient")
        return {"repo": kwargs["repo_id"]}

    monkeypatch.setattr(pipeline, "prepare_fixture", flaky_prepare)
    monkeypatch.setattr(pipeline.time, "sleep", lambda _s: None)
    out2 = pipeline._prepare_fixture_with_retries(repo_id="org/model2", attempts=3)
    assert out2 == {"repo": "org/model2"}
    assert calls["n"] == 3
