from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

import pytest
import torch
from torch import nn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from coldbuffer.container_inspect import (  # noqa: E402
    _all_buffers,
    _bitwise_equal,
    _encode_buffer,
    _is_rope_scaling_compat_error,
    _non_persistent_buffers,
    _preview,
    _SentinelEmpty,
    classify_exception,
    make_patch,
    shrink_config_dict,
)
from coldbuffer.hub import (  # noqa: E402
    DownloadLog,
    FixtureError,
    _assert_allowed_path,
    is_candidate,
)


def test_shrink_config_dict_basic():
    raw = {
        "model_type": "demo",
        "auto_map": {"AutoModel": "modeling.DemoModel"},
        "architectures": ["DemoModel"],
        "hidden_size": 4096,
        "intermediate_size": 14336,
        "num_hidden_layers": 32,
        "num_attention_heads": 32,
        "num_key_value_heads": 8,
        "vocab_size": 128000,
        "max_position_embeddings": 8192,
        "some_unknown_flag": True,
        "quantization_config": {"bits": 4},
        "torch_dtype": "bfloat16",
        "eos_token_id": 100001,
    }
    out = shrink_config_dict(raw)
    assert out["hidden_size"] == 32
    assert out["intermediate_size"] == 64
    assert out["num_hidden_layers"] == 1
    assert out["num_attention_heads"] == 4
    assert out["num_key_value_heads"] == 2
    assert out["vocab_size"] == 128
    assert out["max_position_embeddings"] == 64
    assert out["auto_map"] == raw["auto_map"]
    assert out["architectures"] == ["DemoModel"]
    assert "quantization_config" not in out
    assert out["torch_dtype"] == "float32"
    assert out["eos_token_id"] == 2
    assert out["pad_token_id"] == 0


def test_shrink_config_nested_sizes_and_token_ids():
    raw = {
        "model_type": "outer",
        "text_config": {
            "hidden_size": 2048,
            "num_hidden_layers": 24,
            "vocab_size": 32000,
            "max_position_embeddings": 4096,
            "eos_token_id": 32000,
        },
        "vision_config": {
            "hidden_size": 1024,
            "num_hidden_layers": 24,
            "image_size": 384,
            "patch_size": 14,
        },
    }
    out = shrink_config_dict(raw)
    assert out["text_config"]["hidden_size"] == 32
    assert out["text_config"]["num_hidden_layers"] == 1
    assert out["text_config"]["vocab_size"] == 128
    assert out["text_config"]["eos_token_id"] == 2
    assert out["vision_config"]["hidden_size"] == 32
    assert out["vision_config"]["image_size"] == 16
    assert out["vision_config"]["patch_size"] == 8


def test_shrink_config_layer_structures():
    raw = {
        "model_type": "hybrid",
        "num_hidden_layers": 8,
        "layer_types": ["mamba", "mlp", "mamba", "mlp", "mamba", "mlp", "mamba", "mlp"],
        "mixer_types": ["mamba", "mamba", "mamba", "mamba", "mamba", "mamba", "mamba", "mamba"],
        "hybrid_override_pattern": "M*M*M*M*",
        "rope_scaling": {
            "type": "longrope",
            "short_factor": [1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7],
            "long_factor": [1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7],
        },
    }
    out = shrink_config_dict(raw)
    assert len(out["layer_types"]) == 1
    assert len(out["mixer_types"]) == 1
    assert out["hybrid_override_pattern"] == "M"
    assert len(out["rope_scaling"]["short_factor"]) == 1
    assert len(out["rope_scaling"]["long_factor"]) == 1


def test_shrink_config_preserves_rope_scaling_dict():
    raw = {
        "model_type": "demo",
        "num_hidden_layers": 2,
        "rope_scaling": {"type": "ntk", "factor": 8.0},
    }
    out = shrink_config_dict(raw)
    assert out["rope_scaling"] == {"type": "ntk", "factor": 8.0}


def test_non_persistent_and_all_buffer_listing():
    class Inner(nn.Module):
        def __init__(self):
            super().__init__()
            self.register_buffer("persistent_buf", torch.arange(3))
            self.register_buffer("temp_buf", torch.arange(4), persistent=False)

    class Model(nn.Module):
        def __init__(self):
            super().__init__()
            self.inner = Inner()
            self.register_buffer("top_buf", torch.ones(2), persistent=False)

    model = Model()
    npb = _non_persistent_buffers(model)
    assert set(npb) == {"inner.temp_buf", "top_buf"}
    allb = _all_buffers(model)
    assert set(allb) == {"inner.persistent_buf", "inner.temp_buf", "top_buf"}


def test_sentinel_empty_fills_and_restores_patches():
    before = torch.empty_like
    with _SentinelEmpty():
        out = torch.empty_like(torch.zeros(8, dtype=torch.int64))
        assert out.tolist() == [1000 + i for i in range(8)]
        b = torch.empty((4,), dtype=torch.bool)
        assert b.tolist() == [True, False, True, False]
        f = torch.empty((3,), dtype=torch.float32)
        assert f.tolist() == [1000.0, 1001.0, 1002.0]
    assert torch.empty_like is before
    # restored to original implementation
    raw = torch.empty_like(torch.zeros(2, dtype=torch.int64))
    assert raw.numel() == 2


def test_bitwise_equal_handles_nan_bool_and_dtype_mismatch():
    a = torch.tensor([float("nan"), 1.0, -0.0])
    b = torch.tensor([float("nan"), 1.0, -0.0])
    assert _bitwise_equal(a, b)
    c = torch.tensor([0.0, 1.0, 0.0])
    assert not _bitwise_equal(a, c)
    assert not _bitwise_equal(torch.zeros(3, dtype=torch.int32), torch.zeros(3, dtype=torch.int64))
    assert not _bitwise_equal(torch.zeros(2), torch.zeros(3))
    assert _bitwise_equal(torch.tensor([True, False]), torch.tensor([True, False]))


def test_encode_buffer_arange_and_base64_roundtrip():
    dtype_name, shape, data = _encode_buffer(torch.arange(16, dtype=torch.int64))
    assert dtype_name == "int64"
    assert shape == [16]
    assert data == "arange:16"
    vals = torch.tensor([0.5, -1.25, 3.0], dtype=torch.float32)
    dtype_name, shape, data = _encode_buffer(vals)
    raw = base64.b64decode(data)
    decoded = torch.frombuffer(bytearray(raw), dtype=torch.uint8).view(torch.float32)
    assert torch.equal(decoded, vals)
    assert _preview(vals, n=2) == [0.5, -1.25]


def test_classify_removed_api_import_error():
    exc = ImportError(
        "cannot import name 'is_torch_fx_available' from 'transformers.utils.import_utils' "
        "(/x/transformers/utils/import_utils.py)"
    )
    info = classify_exception(exc, "construct")
    assert info["outcome"] == "removed_api_import_error"
    assert info["definitive"] is True
    assert info["missing_api"] == "is_torch_fx_available"
    assert info["missing_module"] == "transformers.utils.import_utils"


def test_classify_removed_api_module_and_attribute():
    exc = ModuleNotFoundError("No module named 'transformers.modeling_attn_mask_utils'")
    info = classify_exception(exc, "config")
    assert info["outcome"] == "removed_api_import_error"
    assert info["missing_module"] == "transformers.modeling_attn_mask_utils"
    exc2 = AttributeError("module 'transformers.pytorch_utils' has no attribute 'foo_bar'")
    info2 = classify_exception(exc2, "construct")
    assert info2["outcome"] == "removed_api_import_error"
    assert info2["missing_api"] == "foo_bar"


def test_classify_missing_dependency_is_not_definitive():
    exc = ModuleNotFoundError("No module named 'fla'")
    info = classify_exception(exc, "construct")
    assert info["outcome"] == "missing_dependency"
    assert info["definitive"] is False
    assert info["missing_module"] == "fla"
    exc2 = ImportError(
        "This modeling file requires the following packages that were not found in your environment: ftfy, open_clip. Run `pip install ftfy open_clip`"
    )
    info2 = classify_exception(exc2, "config")
    assert info2["outcome"] == "missing_dependency"
    assert info2["definitive"] is False


def test_classify_generic_errors():
    info = classify_exception(ValueError("bad config"), "config")
    assert info["outcome"] == "config_error"
    assert info["definitive"] is False
    info2 = classify_exception(RuntimeError("boom"), "reload")
    assert info2["outcome"] == "reload_error"


def test_config_compat_error_narrowing():
    def plain_dict_lookup(d):
        return d["type"]

    try:
        plain_dict_lookup({})
    except KeyError as exc:
        assert _is_rope_scaling_compat_error(exc) is False

    def rope_dict_lookup(rope_scaling):
        return rope_scaling["type"]

    try:
        rope_dict_lookup({})
    except KeyError as exc:
        assert _is_rope_scaling_compat_error(exc) is True

    exc = ValueError("`rope_scaling` must be a dictionary with three fields")
    assert _is_rope_scaling_compat_error(exc) is False


def test_make_patch_contains_exact_reference_buffers():
    class ToyModel(nn.Module):
        def __init__(self):
            super().__init__()
            self.register_buffer("rot", torch.tensor([1.5, 0.25], dtype=torch.float32), persistent=False)
            self.register_buffer("pos", torch.arange(4, dtype=torch.int64), persistent=False)

    ref = ToyModel()
    status = {
        "rot": {"status": "mismatch"},
        "pos": {"status": "missing"},
        "extra": {"status": "extra"},
    }
    patch = make_patch(ref, ref, status, "modeling_toy.py", "ToyModel")
    assert patch["file"] == "modeling_toy.py"
    assert patch["class_name"] == "ToyModel"
    assert patch["buffer_count"] == 2
    assert "arange:4" in patch["append"]
    assert "_cb_patched_init_weights" in patch["append"]
    assert "_cb_patched_initialize_weights" in patch["append"]
    assert len(patch["patch_sha256"]) == 64
    # Deterministic for identical inputs.
    patch2 = make_patch(ref, ref, status, "modeling_toy.py", "ToyModel")
    assert patch2["patch_sha256"] == patch["patch_sha256"]


def test_synthetic_fixture_generation(tmp_path):
    from coldbuffer.synthetic import clean_specs, make_fixture, mutation_specs

    specs = mutation_specs(108)
    assert len(specs) == 108
    assert len(clean_specs(12)) == 12
    assert {s["fault_mode"] for s in specs} >= {
        "missing",
        "half",
        "skip_last",
        "skip_first",
        "skip_int",
        "skip_float",
        "only_layer0",
        "only_even",
    }
    spec = specs[0]
    dest = tmp_path / "fixture"
    make_fixture(dest, spec)
    cfg = json.loads((dest / "config.json").read_text())
    assert cfg["auto_map"]["AutoModel"] == "modeling_cb.CBModel"
    assert cfg["init_mode"] == spec["fault_mode"]
    assert cfg["cb_layers"] == spec["cb_layers"]
    assert (dest / "modeling_cb.py").is_file()
    assert (dest / "configuration_cb.py").is_file()


def test_mutation_specs_avoid_noop_faults():
    from coldbuffer.synthetic import mutation_specs

    specs = mutation_specs(108)
    for s in specs:
        if s["fault_mode"] in ("only_layer0", "only_even"):
            assert s["variant"] != "single"
            assert s["cb_layers"] >= 3
        if s["fault_mode"] == "half":
            assert s["hidden_size"] >= 16


def test_hub_assert_allowed_path_rejects_weights_and_other_json():
    _assert_allowed_path("config.json")
    _assert_allowed_path("modeling_demo.py")
    with pytest.raises(FixtureError):
        _assert_allowed_path("model.safetensors")
    with pytest.raises(FixtureError):
        _assert_allowed_path("pytorch_model.bin")
    with pytest.raises(FixtureError):
        _assert_allowed_path("tokenizer.json")
    with pytest.raises(FixtureError):
        _assert_allowed_path("model.safetensors.index.json")
    with pytest.raises(FixtureError):
        _assert_allowed_path("README.md")


def test_hub_download_log_summary():
    log = DownloadLog()
    log.add({"repo": "a/b", "revision": "r", "path": "config.json", "kind": "config", "bytes": 10, "sha256": "x"})
    log.add({"repo": "a/b", "revision": "r", "path": "modeling.py", "kind": "code", "bytes": 20, "sha256": "y"})
    s = log.summary()
    assert s["count"] == 2
    assert s["total_bytes"] == 30
    assert s["weight_files_fetched"] == 0
    assert s["by_extension"] == {".json": 1, ".py": 1}
    assert s["entries"][0]["path"] == "config.json"
    log.add({"repo": "a/b", "revision": "r", "path": "model.safetensors", "kind": "bad", "bytes": 1, "sha256": "z"})
    assert log.summary()["weight_files_fetched"] == 1


def test_hub_is_candidate_rules():
    def info(gated=False, files=None):
        return {
            "gated": gated,
            "siblings": [{"rfilename": f} for f in (files or [])],
        }

    assert is_candidate(info(files=["config.json", "modeling_x.py"])) is True
    assert is_candidate(info(gated=True, files=["config.json", "modeling_x.py"])) is False
    assert is_candidate(info(files=["modeling_x.py"])) is False
    assert is_candidate(info(files=["config.json", "model.safetensors"])) is False


def test_checked_in_fixtures_under_5mb_and_wellformed():
    fixtures = ROOT / "fixtures"
    total = sum(p.stat().st_size for p in fixtures.rglob("*") if p.is_file())
    assert 0 < total <= 5 * 1024 * 1024
    for name in ("tiny_remote_clean", "tiny_remote_missing"):
        d = fixtures / name
        cfg = json.loads((d / "config.json").read_text())
        assert cfg["auto_map"]["AutoConfig"] == "configuration_cb.CBConfig"
        assert (d / "configuration_cb.py").is_file()
        assert (d / "modeling_cb.py").is_file()
