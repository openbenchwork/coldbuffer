#!/usr/bin/env python3
"""Container-side coldbuffer inspector.

This file is copied into the pinned, no-network, non-root runner image and is
the only code that ever imports untrusted Hugging Face model code. It:

1. copies the fixture to a writable temp dir and shrinks the config,
2. builds a tiny random model with pinned transformers 5 and saves a checkpoint,
3. builds a reference model on CPU from the saved config (the constructor values),
4. reloads the checkpoint with torch.empty_like/torch.empty poisoned by a
   deterministic sentinel so unwritten non-persistent buffers are always visible,
5. compares every non-persistent buffer bitwise against the constructor values,
6. classifies removed-Transformers-API import failures, and
7. for corrupted models, emits an ``_init_weights`` patch that restores the
   constructor buffer values (base64 of reference bytes, bitwise exact).

The final result is printed on stdout as a single ``COLD_BUFFER_RESULT_JSON:``
line. Model warnings/stdout/stderr are discarded.
"""

from __future__ import annotations

import argparse
import base64
import contextlib
import hashlib
import json
import os
import re
import shutil
import sys
import traceback
from pathlib import Path

import torch  # noqa: F401  (imported before transformers)
import transformers
from transformers import AutoConfig

SCHEMA_VERSION = 1
MAX_CHECKPOINT_BYTES = 5 * 1024 * 1024

AUTO_KEYS = [
    "AutoModel",
    "AutoModelForCausalLM",
    "AutoModelForSeq2SeqLM",
    "AutoModelForMaskedLM",
    "AutoModelForSequenceClassification",
    "AutoModelForTokenClassification",
    "AutoModelForQuestionAnswering",
    "AutoModelForImageClassification",
    "AutoModelForVideoClassification",
    "AutoModelForAudioClassification",
    "AutoModelForSpeechSeq2Seq",
    "AutoModelForCTC",
    "AutoModelForVision2Seq",
    "AutoModelForImageTextToText",
    "AutoModelForTextToWaveform",
    "AutoModelForTextToSpectrogram",
    "AutoModelForZeroShotImageClassification",
    "AutoModelForObjectDetection",
    "AutoModelForDepthEstimation",
    "AutoModelForSemanticSegmentation",
    "AutoModelForUniversalSegmentation",
    "AutoModelForAudioFrameClassification",
    "AutoModelForAudioXVector",
    "AutoModelForMaskGeneration",
    "AutoModelForTableQuestionAnswering",
    "AutoModelForDocumentQuestionAnswering",
    "AutoModelForVisualQuestionAnswering",
]

SIZE_FIELDS = {
    "vocab_size": 128,
    "hidden_size": 32,
    "d_model": 32,
    "embed_dim": 32,
    "n_embd": 32,
    "intermediate_size": 64,
    "moe_intermediate_size": 64,
    "ffn_dim": 64,
    "d_ff": 64,
    "n_inner": 64,
    "shared_expert_intermediate_size": 64,
    "max_position_embeddings": 64,
    "max_seq_len": 64,
    "max_sequence_length": 64,
    "seq_length": 64,
    "max_length": 64,
    "n_positions": 64,
    "num_hidden_layers": 1,
    "num_layers": 1,
    "n_layer": 1,
    "encoder_layers": 1,
    "decoder_layers": 1,
    "num_decoder_layers": 1,
    "depth": 1,
    "num_blocks": 1,
    "num_attention_heads": 4,
    "n_head": 4,
    "num_heads": 4,
    "encoder_attention_heads": 4,
    "decoder_attention_heads": 4,
    "num_key_value_heads": 2,
    "n_head_kv": 2,
    "multi_query_group_num": 2,
    "num_experts": 4,
    "n_routed_experts": 4,
    "num_local_experts": 4,
    "num_experts_per_tok": 2,
    "n_shared_experts": 1,
    "moe_topk": 2,
    "head_dim": 8,
    "image_size": 16,
    "patch_size": 8,
    "crop_size": 16,
    "window_size": 8,
    "num_channels": 3,
    "in_channels": 3,
    "state_size": 8,
    "d_state": 8,
    "conv_kernel": 4,
    "kernel_size": 4,
    "vocab": 128,
    "max_scan_length": 64,
    "num_hidden_groups": 1,
}

# Suffix based fallbacks for nested / unusual configs.
SUFFIX_FIELDS = [
    ("_hidden_size", 32),
    ("_embed_dim", 32),
    ("_d_model", 32),
    ("_intermediate_size", 64),
    ("_ffn_dim", 64),
    ("_d_ff", 64),
    ("_vocab_size", 128),
    ("_max_position_embeddings", 64),
    ("_max_seq_len", 64),
    ("_num_hidden_layers", 1),
    ("_num_layers", 1),
    ("_n_layer", 1),
    ("_num_attention_heads", 4),
    ("_n_head", 4),
    ("_num_heads", 4),
    ("_num_key_value_heads", 2),
    ("_head_dim", 8),
]

SKIP_SHRINK_KEYS = {"auto_map", "architectures", "quantization_config"}

TOKEN_ID_KEYS = {
    "bos_token_id": 1,
    "eos_token_id": 2,
    "pad_token_id": 0,
    "unk_token_id": 3,
    "sep_token_id": 4,
    "cls_token_id": 5,
    "mask_token_id": 6,
    "decoder_start_token_id": 1,
    "image_token_id": 7,
    "video_token_id": 8,
    "audio_token_id": 9,
    "image_token_index": 7,
    "video_token_index": 8,
    "audio_token_index": 9,
}


def _limit_for_key(key: str, value: int) -> int | None:
    low = key.lower()
    if low in SIZE_FIELDS:
        return SIZE_FIELDS[low]
    for suffix, limit in SUFFIX_FIELDS:
        if low.endswith(suffix):
            return limit
    return None


LAYER_LIST_KEYS = {"layer_types", "mixer_types", "layers", "layer_pattern", "block_types"}
LAYER_PATTERN_KEYS = {"hybrid_override_pattern", "layer_pattern"}
LAYER_FACTOR_KEYS = {"short_factor", "long_factor", "factor_list", "scaling_factors"}


def _layer_count(cfg: dict) -> int | None:
    for k in ("num_hidden_layers", "num_layers", "n_layer", "encoder_layers", "decoder_layers"):
        v = cfg.get(k)
        if isinstance(v, int) and not isinstance(v, bool) and v > 0:
            return v
    return None


def shrink_config_dict(obj, depth: int = 0):
    """Recursively shrink model dimensions in a raw config dict."""
    if depth > 8 or not isinstance(obj, dict):
        return obj
    out = {}
    for key, value in obj.items():
        if key in SKIP_SHRINK_KEYS:
            if key == "auto_map" or key == "architectures":
                out[key] = value
            continue
        if isinstance(value, dict):
            out[key] = shrink_config_dict(value, depth + 1)
            continue
        if isinstance(value, list):
            if key in ("added_tokens_decoder",):
                continue
            if len(value) > 64:
                out[key] = value[:64]
            else:
                out[key] = value
            continue
        if isinstance(value, bool):
            out[key] = value
            continue
        if isinstance(value, int):
            if key in TOKEN_ID_KEYS:
                out[key] = TOKEN_ID_KEYS[key]
                continue
            low = key.lower()
            limit = _limit_for_key(key, value)
            if limit is not None:
                out[key] = limit
            elif value > 1024 and (low.endswith("_id") or low.endswith("_index")):
                out[key] = 0
            elif value > 1024 and ("size" in low or "dim" in low or "length" in low):
                out[key] = 64
            else:
                out[key] = value
            continue
        if key in ("torch_dtype", "dtype"):
            out[key] = "float32"
            continue
        if key in ("rope_scaling", "rope_parameters") and value is None:
            continue
        if key == "num_labels":
            out[key] = 2
            continue
        if key in LAYER_PATTERN_KEYS and isinstance(value, str):
            layers = _layer_count(obj) or 1
            if len(value) > layers:
                out[key] = value[:layers]
            else:
                out[key] = value
            continue
        out[key] = value

    if depth == 0:
        layers = _layer_count(out) or 1
        _normalize_layer_structures(out, layers)
        for key, default in (
            ("pad_token_id", 0),
            ("bos_token_id", 1),
            ("eos_token_id", 2),
            ("forced_bos_token_id", None),
            ("forced_eos_token_id", None),
            ("tie_word_embeddings", True),
            ("use_cache", False),
        ):
            if key not in out:
                out[key] = default
    return out


def _normalize_layer_structures(node, layers: int) -> None:
    if isinstance(node, dict):
        for key, val in list(node.items()):
            if key in LAYER_LIST_KEYS and isinstance(val, list) and len(val) != layers:
                if len(val) >= layers:
                    node[key] = val[:layers]
                else:
                    node[key] = (val * layers)[:layers]
            elif key in LAYER_FACTOR_KEYS and isinstance(val, list) and len(val) > layers:
                node[key] = val[:layers]
            elif key in LAYER_PATTERN_KEYS and isinstance(val, str) and len(val) > layers:
                node[key] = val[:layers]
            else:
                _normalize_layer_structures(val, layers)
    elif isinstance(node, list):
        for item in node:
            if isinstance(item, dict):
                _normalize_layer_structures(item, layers)


def _non_persistent_buffers(model) -> dict[str, torch.Tensor]:
    out: dict[str, torch.Tensor] = {}
    for mod_name, mod in model.named_modules():
        names = getattr(mod, "_non_persistent_buffers_set", None)
        if not names:
            continue
        bufs = getattr(mod, "_buffers", {})
        for bname in names:
            if bname in bufs and bufs[bname] is not None:
                full = f"{mod_name}.{bname}" if mod_name else bname
                out[full] = bufs[bname].detach()
    return out


def _all_buffers(model) -> dict[str, torch.Tensor]:
    out: dict[str, torch.Tensor] = {}
    for mod_name, mod in model.named_modules():
        bufs = getattr(mod, "_buffers", {})
        for bname, buf in bufs.items():
            if buf is not None:
                full = f"{mod_name}.{bname}" if mod_name else bname
                out[full] = buf.detach()
    return out


def _bytes_of(t: torch.Tensor) -> bytes:
    t = t.detach().cpu().contiguous()
    if t.numel() == 0:
        return b""
    return t.reshape(-1).view(torch.uint8).numpy().tobytes()


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _bitwise_equal(a: torch.Tensor, b: torch.Tensor) -> bool:
    if tuple(a.shape) != tuple(b.shape) or a.dtype != b.dtype:
        return False
    ca = a.detach().cpu().contiguous()
    cb = b.detach().cpu().contiguous()
    if ca.numel() == 0:
        return True
    return torch.equal(
        ca.reshape(-1).view(torch.uint8), cb.reshape(-1).view(torch.uint8)
    )


def _preview(t: torch.Tensor, n: int = 4) -> list:
    flat = t.detach().cpu().reshape(-1).flatten()
    vals = []
    for x in flat[:n].tolist():
        if isinstance(x, float):
            vals.append(round(x, 6))
        else:
            vals.append(x)
    return vals


class _SentinelEmpty:
    """Poison torch.empty / torch.empty_like results with a deterministic pattern."""

    def __init__(self):
        self._orig_empty_like = torch.empty_like
        self._orig_empty = torch.empty

    def _fill(self, out: torch.Tensor) -> torch.Tensor:
        try:
            if out.is_meta or out.numel() == 0:
                return out
            idx = torch.arange(out.numel(), device=out.device, dtype=torch.int64)
            if out.dtype == torch.bool:
                vals = (idx % 2 == 0).reshape(out.shape)
            else:
                vals = ((idx % 251) + 1000).reshape(out.shape).to(out.dtype)
            out.copy_(vals)
        except Exception:
            pass
        return out

    def empty_like(self, input, *args, **kwargs):
        out = self._orig_empty_like(input, *args, **kwargs)
        return self._fill(out)

    def empty(self, *args, **kwargs):
        out = self._orig_empty(*args, **kwargs)
        return self._fill(out)

    def __enter__(self):
        torch.empty_like = self.empty_like
        torch.empty = self.empty
        return self

    def __exit__(self, exc_type, exc, tb):
        torch.empty_like = self._orig_empty_like
        torch.empty = self._orig_empty
        return False


def _exception_text(exc: BaseException) -> str:
    parts = []
    seen = set()
    cur = exc
    while cur is not None and id(cur) not in seen:
        seen.add(id(cur))
        parts.append(f"{type(cur).__name__}: {cur}")
        cur = cur.__cause__ or cur.__context__
    try:
        parts.append(traceback.format_exc(limit=12))
    except Exception:
        pass
    return "\n".join(parts)


def classify_exception(exc: BaseException, stage: str) -> dict:
    """Classify an exception deterministically (no free-form text in reports)."""
    text = _exception_text(exc)
    info = {
        "outcome": "error",
        "definitive": False,
        "stage": stage,
        "error_class": type(exc).__name__,
        "missing_api": None,
        "missing_module": None,
        "error_message": (f"{type(exc).__name__}: {exc}")[:600],
    }
    m = re.search(r"cannot import name ['\"]([^'\"]+)['\"] from ['\"]([^'\"]+)['\"]", text)
    if m:
        symbol, module = m.group(1), m.group(2)
        if module.startswith("transformers"):
            info.update(
                outcome="removed_api_import_error",
                definitive=True,
                missing_api=symbol,
                missing_module=module,
            )
            return info
        info.update(outcome="missing_dependency", missing_module=module)
        return info
    m = re.search(
        r"No module named ['\"]([^'\"]+)['\"]", text
    )
    if m:
        module = m.group(1)
        if module.startswith("transformers"):
            info.update(
                outcome="removed_api_import_error",
                definitive=True,
                missing_api=module.split(".")[-1],
                missing_module=module,
            )
        else:
            info.update(outcome="missing_dependency", missing_module=module)
        return info
    m = re.search(
        r"module ['\"]([^'\"]*transformers[^'\"]*)['\"] has no attribute ['\"]([^'\"]+)['\"]",
        text,
    )
    if m:
        info.update(
            outcome="removed_api_import_error",
            definitive=True,
            missing_api=m.group(2),
            missing_module=m.group(1),
        )
        return info
    if "requires the following packages that were not found" in text:
        m = re.search(r"not found in your environment: ([^.]+)", text)
        pkg = m.group(1).strip() if m else None
        info.update(outcome="missing_dependency", missing_module=pkg)
        return info
    if isinstance(exc, ModuleNotFoundError):
        info.update(outcome="missing_dependency", missing_module=getattr(exc, "name", None))
        return info
    if isinstance(exc, ImportError):
        info.update(outcome="import_error_other")
        return info
    if isinstance(exc, MemoryError):
        info.update(outcome="memory_error")
        return info
    info.update(outcome=f"{stage}_error")
    return info


def _is_rope_scaling_compat_error(exc: BaseException) -> bool:
    text = _exception_text(exc)
    if "rope_scaling" not in text and "rope_parameters" not in text:
        return False
    return "KeyError: 'type'" in text or "KeyError: 'factor'" in text


def _select_auto_class(config, raw_auto_map: dict | None):
    if raw_auto_map:
        for key in AUTO_KEYS:
            if key in raw_auto_map:
                cls = getattr(transformers, key, None)
                if cls is not None:
                    return key, cls
        return None, None
    # native control: try AutoModel, then common task heads
    for key in AUTO_KEYS[:6]:
        cls = getattr(transformers, key, None)
        if cls is not None:
            return key, cls
    return None, None


def _encode_buffer(t: torch.Tensor) -> tuple[str, list[int], str]:
    dtype_name = str(t.dtype).replace("torch.", "")
    shape = [int(x) for x in t.shape]
    if t.dtype == torch.int64 and t.numel() > 0:
        expected = torch.arange(t.numel(), dtype=torch.int64)
        if torch.equal(t.detach().cpu().reshape(-1), expected):
            return dtype_name, shape, f"arange:{t.numel()}"
    data = base64.b64encode(_bytes_of(t)).decode("ascii")
    return dtype_name, shape, data


def make_patch(model, ref_model, buffer_status: dict, module_file_basename: str, class_name: str) -> dict:
    ref_buffers = _non_persistent_buffers(ref_model)
    specs = {}
    for name, info in sorted(buffer_status.items()):
        if info["status"] == "match":
            continue
        ref = ref_buffers.get(name)
        if ref is None:
            continue
        dtype_name, shape, data = _encode_buffer(ref)
        specs[name] = [dtype_name, shape, data]

    patch_lines = [
        "",
        "",
        "# --- coldbuffer generated _init_weights buffer patch (v0.1.0) ---",
        "import base64 as _cb_base64",
        "import torch as _cb_torch",
        "",
        "_CB_BUFFER_SPECS = {",
    ]
    for name, (dtype_name, shape, data) in specs.items():
        patch_lines.append(
            f"    {name!r}: ({dtype_name!r}, {shape!r}, {data!r}),"
        )
    patch_lines += [
        "}",
        f"_CB_TARGET_CLASS = {class_name!r}",
        "",
        "def _cb_list_non_persistent(model):",
        "    out = {}",
        "    for mod_name, mod in model.named_modules():",
        "        names = getattr(mod, '_non_persistent_buffers_set', None)",
        "        if not names:",
        "            continue",
        "        bufs = getattr(mod, '_buffers', {})",
        "        for bname in names:",
        "            if bname in bufs and bufs[bname] is not None:",
        "                full = f'{mod_name}.{bname}' if mod_name else bname",
        "                out[full] = bufs[bname]",
        "    return out",
        "",
        "def _cb_decode(dtype_name, shape, data):",
        "    dtype = getattr(_cb_torch, dtype_name)",
        "    if isinstance(data, str) and data.startswith('arange:'):",
        "        return _cb_torch.arange(int(data.split(':', 1)[1]), dtype=dtype)",
        "    raw = _cb_base64.b64decode(data)",
        "    if not raw:",
        "        return _cb_torch.empty(shape, dtype=dtype)",
        "    t = _cb_torch.frombuffer(bytearray(raw), dtype=_cb_torch.uint8).view(dtype)",
        "    return t.reshape(shape).clone()",
        "",
        "def _cb_restore_buffers(model, only_prefix=None):",
        "    buffers = _cb_list_non_persistent(model)",
        "    restored = 0",
        "    for name, (dtype_name, shape, data) in _CB_BUFFER_SPECS.items():",
        "        if only_prefix is not None and name != only_prefix and not name.startswith(only_prefix + '.'):",
        "            continue",
        "        buf = buffers.get(name)",
        "        if buf is None:",
        "            continue",
        "        val = _cb_decode(dtype_name, shape, data)",
        "        if tuple(buf.shape) == tuple(shape) and str(buf.dtype) == 'torch.' + dtype_name:",
        "            buf.copy_(val)",
        "        else:",
        "            parts = name.split('.')",
        "            parent = model",
        "            for part in parts[:-1]:",
        "                parent = getattr(parent, part)",
        "            parent.register_buffer(parts[-1], val, persistent=False)",
        "        restored += 1",
        "    return restored",
        "",
        "_cb_cls = globals().get(_CB_TARGET_CLASS)",
        "if _cb_cls is not None and not getattr(_cb_cls, '_coldbuffer_patched', False):",
        "    _cb_orig_init_weights = _cb_cls._init_weights",
        "    def _cb_patched_init_weights(self, module):",
        "        _cb_orig_init_weights(self, module)",
        "        if isinstance(module, _cb_cls):",
        "            _cb_restore_buffers(module)",
        "        else:",
        "            try:",
        "                paths = [n for n, m in self.named_modules() if m is module]",
        "            except Exception:",
        "                paths = []",
        "            for p in paths:",
        "                _cb_restore_buffers(self, only_prefix=p)",
        "    _cb_cls._init_weights = _cb_patched_init_weights",
        "    _cb_orig_initialize_weights = getattr(_cb_cls, 'initialize_weights', None)",
        "    if _cb_orig_initialize_weights is not None:",
        "        def _cb_patched_initialize_weights(self, *args, **kwargs):",
        "            result = _cb_orig_initialize_weights(self, *args, **kwargs)",
        "            _cb_restore_buffers(self)",
        "            return result",
        "        _cb_cls.initialize_weights = _cb_patched_initialize_weights",
        "    _cb_cls._coldbuffer_patched = True",
        "",
    ]
    append = "\n".join(patch_lines)
    return {
        "file": module_file_basename,
        "class_name": class_name,
        "append": append,
        "buffer_count": len(specs),
        "buffers": sorted(specs),
        "patch_sha256": _sha256_bytes(append.encode("utf-8")),
        "patch_bytes": len(append.encode("utf-8")),
    }


def _module_basename_for_class(cls) -> str:
    try:
        mod = sys.modules.get(cls.__module__)
        f = getattr(mod, "__file__", None)
        if f:
            return os.path.basename(f)
    except Exception:
        pass
    return "modeling.py"


def _copy_fixture(src: Path, dst: Path) -> None:
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(
        src,
        dst,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.bin", "*.safetensors", "*.pt"),
    )


def _attempt_scan(work_dir: Path, emit_patch: bool) -> dict:
    config_path = work_dir / "config.json"
    raw_cfg = json.loads(config_path.read_text())
    shrunk = shrink_config_dict(raw_cfg)
    config_path.write_text(json.dumps(shrunk, indent=2, sort_keys=True))
    raw_auto_map = shrunk.get("auto_map") if isinstance(shrunk.get("auto_map"), dict) else None

    try:
        config = AutoConfig.from_pretrained(
            str(work_dir), trust_remote_code=True, local_files_only=True
        )
    except BaseException as exc:
        raise _StageError("config", exc) from exc

    auto_key, auto_cls = _select_auto_class(config, raw_auto_map)
    if auto_cls is None:
        return {
            "outcome": "no_remote_auto_class",
            "definitive": False,
            "stage": "config",
            "error_class": "NoAutoClass",
        }

    try:
        torch.manual_seed(0)
        if hasattr(torch, "random"):
            torch.random.manual_seed(0)
        if raw_auto_map:
            model = auto_cls.from_config(config, trust_remote_code=True)
        else:
            # Native control: find the first built-in auto class able to build
            # this config (AutoModel, causal/seq2seq/masked-LM, etc.).
            model = None
            last_exc: BaseException | None = None
            for key in AUTO_KEYS[:12]:
                candidate_cls = getattr(transformers, key, None)
                if candidate_cls is None:
                    continue
                try:
                    model = candidate_cls.from_config(config, trust_remote_code=True)
                except BaseException as exc:
                    last_exc = exc
                    continue
                auto_key, auto_cls = key, candidate_cls
                break
            if model is None:
                raise last_exc or RuntimeError("no native auto class could build config")
    except BaseException as exc:
        raise _StageError("construct", exc) from exc

    ckpt_dir = Path("/tmp/cb_ckpt")
    if ckpt_dir.exists():
        shutil.rmtree(ckpt_dir)
    try:
        # Refuse oversized checkpoints before writing them (keeps fixtures <=5MB
        # and avoids filling the container tmpfs with huge random state dicts).
        raw_state = model.state_dict()
        state_bytes = sum(
            int(t.numel()) * int(t.element_size())
            for t in raw_state.values()
            if isinstance(t, torch.Tensor)
        )
        code_bytes = sum(p.stat().st_size for p in work_dir.rglob("*.py"))
        config_bytes = (work_dir / "config.json").stat().st_size
        estimated_total = state_bytes + code_bytes + config_bytes + 1024
        if estimated_total > MAX_CHECKPOINT_BYTES:
            return {
                "outcome": "fixture_too_large",
                "definitive": False,
                "stage": "save",
                "error_class": "FixtureTooLarge",
                "checkpoint_bytes": estimated_total,
            }
        # Manual tiny checkpoint save: some transformers-4-era remote code breaks
        # transformers 5's save_pretrained helpers (e.g. list _tied_weights_keys).
        from safetensors.torch import save_file as _safe_save_file

        ckpt_dir.mkdir(parents=True)
        for py in work_dir.rglob("*.py"):
            rel = py.relative_to(work_dir)
            dst = ckpt_dir / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(py, dst)
        shutil.copy2(work_dir / "config.json", ckpt_dir / "config.json")
        state = {
            k: v.detach().cpu().contiguous().clone()
            for k, v in raw_state.items()
        }
        _safe_save_file(state, str(ckpt_dir / "model.safetensors"))
    except BaseException as exc:
        raise _StageError("save", exc) from exc

    total_bytes = 0
    for p in ckpt_dir.rglob("*"):
        if p.is_file():
            total_bytes += p.stat().st_size
    if total_bytes > MAX_CHECKPOINT_BYTES:
        return {
            "outcome": "fixture_too_large",
            "definitive": False,
            "stage": "save",
            "error_class": "FixtureTooLarge",
            "checkpoint_bytes": total_bytes,
        }

    try:
        ref_config = AutoConfig.from_pretrained(
            str(ckpt_dir), trust_remote_code=True, local_files_only=True
        )
        ref_model = auto_cls.from_config(ref_config, trust_remote_code=True)
    except BaseException as exc:
        raise _StageError("reference", exc) from exc

    ref_buffers = _non_persistent_buffers(ref_model)
    ref_hashes = {n: _sha256_bytes(_bytes_of(t)) for n, t in ref_buffers.items()}

    try:
        with _SentinelEmpty():
            loaded = auto_cls.from_pretrained(
                str(ckpt_dir),
                trust_remote_code=True,
                local_files_only=True,
            )
    except BaseException as exc:
        raise _StageError("reload", exc) from exc

    loaded_buffers = _non_persistent_buffers(loaded)
    buffer_status: dict[str, dict] = {}
    for name in sorted(set(ref_buffers) | set(loaded_buffers)):
        ref = ref_buffers.get(name)
        got = loaded_buffers.get(name)
        if ref is None:
            status = "extra"
            entry = {
                "status": status,
                "shape": list(got.shape),
                "dtype": str(got.dtype).replace("torch.", ""),
            }
        elif got is None:
            status = "missing"
            entry = {
                "status": status,
                "shape": list(ref.shape),
                "dtype": str(ref.dtype).replace("torch.", ""),
                "ref_preview": _preview(ref),
            }
        else:
            equal = _bitwise_equal(ref, got)
            status = "match" if equal else "mismatch"
            entry = {
                "status": status,
                "shape": list(ref.shape),
                "dtype": str(ref.dtype).replace("torch.", ""),
                "ref_sha256": ref_hashes[name],
                "loaded_sha256": _sha256_bytes(_bytes_of(got)),
                "ref_preview": _preview(ref),
                "loaded_preview": _preview(got),
            }
        buffer_status[name] = entry

    mismatched = [n for n, s in buffer_status.items() if s["status"] != "match"]
    loads_ok = True
    model_cls_name = type(loaded).__name__
    result = {
        "schema": SCHEMA_VERSION,
        "outcome": "corrupted_buffers" if mismatched else "clean",
        "definitive": True,
        "stage": "done",
        "model_class": model_cls_name,
        "config_class": type(config).__name__,
        "auto_class": auto_key,
        "non_persistent_buffers": len(ref_buffers),
        "all_buffers": len(_all_buffers(loaded)),
        "mismatch_count": len(mismatched),
        "checkpoint_bytes": total_bytes,
        "loads_ok": loads_ok,
        "buffers": buffer_status,
        "mismatch_names": mismatched[:64],
    }
    if mismatched and emit_patch:
        ref_cls = type(ref_model)
        file_base = _module_basename_for_class(ref_cls)
        patch = make_patch(ref_model, ref_model, buffer_status, file_base, ref_cls.__name__)
        result["patch"] = patch
    return result


class _StageError(Exception):
    def __init__(self, stage: str, exc: BaseException):
        super().__init__(str(exc))
        self.stage = stage
        self.original = exc


def scan_fixture(model_dir: str, emit_patch: bool = False) -> dict:
    src = Path(model_dir)
    if not (src / "config.json").is_file():
        return {
            "schema": SCHEMA_VERSION,
            "outcome": "missing_config",
            "definitive": False,
            "stage": "prepare",
            "error_class": "MissingConfig",
        }
    versions = {
        "torch": torch.__version__,
        "transformers": transformers.__version__,
        "python": sys.version.split()[0],
    }
    work = Path("/tmp/cb_work")
    _copy_fixture(src, work)
    base_cfg = json.loads((src / "config.json").read_text())
    shim = None
    try:
        try:
            result = _attempt_scan(work, emit_patch)
        except _StageError as se:
            if _is_rope_scaling_compat_error(se.original):
                # Retry once with an identity RoPE scaling config to get past
                # transformers 5's PretrainedConfig.rope_scaling normalization
                # in old remote code (factor 1.0 is mathematically identity).
                _copy_fixture(src, work)
                cfg = dict(base_cfg)
                cfg.pop("rope_parameters", None)
                cfg["rope_scaling"] = {"type": "linear", "factor": 1.0}
                (work / "config.json").write_text(json.dumps(cfg, indent=2, sort_keys=True))
                shim = "rope_scaling_identity"
                result = _attempt_scan(work, emit_patch)
            else:
                raise
        result["config_shim"] = shim
        result["versions"] = versions
        return result
    except _StageError as se:
        info = classify_exception(se.original, se.stage)
        info.update(
            schema=SCHEMA_VERSION,
            config_shim=shim,
            versions=versions,
        )
        return info
    except BaseException as exc:  # keep container alive for unexpected errors
        info = classify_exception(exc, "unexpected")
        info.update(schema=SCHEMA_VERSION, config_shim=shim, versions=versions)
        return info


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("model_dir")
    ap.add_argument("--emit-patch", action="store_true")
    args = ap.parse_args()

    real_stdout = os.fdopen(os.dup(1), "w")
    devnull = open(os.devnull, "w")
    try:
        with contextlib.redirect_stdout(devnull), contextlib.redirect_stderr(devnull):
            result = scan_fixture(args.model_dir, emit_patch=args.emit_patch)
    except BaseException as exc:
        result = classify_exception(exc, "fatal")
        result["schema"] = SCHEMA_VERSION
    payload = json.dumps(result, sort_keys=True, separators=(",", ":"))
    real_stdout.write("COLD_BUFFER_RESULT_JSON:" + payload + "\n")
    real_stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
