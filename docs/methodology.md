# coldbuffer methodology

## Mechanism being tested

Transformers 5 constructs `PreTrainedModel.from_pretrained` models on the meta
device and materializes missing keys and all non-persistent buffers with
`torch.empty_like(...)` in `PreTrainedModel._move_missing_keys_from_meta_to_device`.
Native models refill those buffers in `_init_weights`; remote model code written
against Transformers 4.x often computes buffers in module `__init__` (RoPE
`inv_freq`, `cos_cached`, `sin_cached`, `position_ids`, linear-attention decay
slopes, masks) and its `_init_weights` only touches `nn.Linear`/`nn.Embedding`.
After `from_pretrained`, those buffers therefore hold allocator memory: zeros on
a fresh allocation or garbage reused from the heap. Nothing raises, and output is
silently wrong. The upstream response in transformers #43950 was that remote
code must initialize its own buffers; #48932 (a proposed preserve-non-persistent
buffers fix) was closed unmerged.

## Scanner pipeline (inside the container)

The scanner (`src/coldbuffer/container_inspect.py`) runs only inside a pinned
`python:3.12-slim` image with `torch==2.9.1+cpu` and `transformers==5.27.1`.
Every fixture is a copy of a Hub repo's `config.json` and `.py` files at a pinned
commit (never weights).

1. **Config shrink.** The raw config is recursively shrunken so a toy model can
   be constructed: hidden/intermediate/vocab/position dimensions, layer counts,
   heads, expert counts, image/patch sizes, nested `text_config`/`vision_config`,
   removed `quantization_config`, `dtype` normalized to float32, token ids
   clamped, defaults added for common missing config attributes, and layer-indexed
   lists/patterns (`layer_types`, `mixer_types`, `hybrid_override_pattern`,
   `short_factor`/`long_factor`) truncated to the shrunken layer count.
2. **Model selection.** Remote configs use the first available `auto_map` auto
   class (`AutoModel`, `AutoModelForCausalLM`, ...). Native controls try
   `AutoModel` then common task auto classes until one builds the config.
3. **Tiny checkpoint.** The model is constructed on CPU with seed 0, a manual
   safetensors checkpoint containing `model.state_dict()` (persistent parameters
   and buffers only) is written alongside the shrunken config and remote code.
   `save_pretrained` is deliberately avoided because many 4.x-era remote classes
   break Transformers 5's save helpers (e.g. list-valued `_tied_weights_keys`).
   Saved fixtures over 5 MB are rejected (`fixture_too_large`, non-definitive).
4. **Reference values ("constructor values").** A fresh model is built from the
   saved config with the same auto class on CPU (`from_config`). Its
   non-persistent buffers are hashed bitwise as the reference.
5. **Sentinel reload.** During `from_pretrained` we wrap `torch.empty_like` and
   `torch.empty` to fill newly allocated buffers with a deterministic pattern
   (`1000 + (index % 251)`, alternating booleans). This makes uninitialized
   buffers show up every run rather than depending on allocator reuse.
6. **Bitwise comparison.** Every non-persistent buffer in the reloaded model is
   compared bitwise (raw bytes after shape/dtype match) against the reference.
   Missing/extra buffers and shape/dtype differences count as mismatches.
7. **Removed API detection.** Import/config/construct/reload exceptions are
   classified deterministically. `ImportError: cannot import name 'X' from
   'transformers...'`, missing `transformers.*` modules and missing attributes on
   transformers modules become `removed_api_import_error` (definitive, affected).
   Missing third-party packages (e.g. `fla`, `flash_attn`, `timm`,
   `mamba_ssm`) are `missing_dependency` (non-definitive). Other exceptions are
   non-definitive stage errors.
8. **Config shim.** Legacy configs whose `_init_rope` accesses
   `config.rope_scaling["type"]` hit Transformers 5's normalization that returns
   `rope_parameters` without `"type"` (`KeyError: 'type'`). The scanner retries
   once with `rope_scaling={"type":"linear","factor":1.0}` (mathematically
   identity for factor 1) and records `config_shim=rope_scaling_identity`.

### Outcome taxonomy

| Outcome | Definitive? | Meaning |
|---|---|---|
| `clean` | yes | reload succeeded; all non-persistent buffers bitwise equal reference |
| `corrupted_buffers` | yes | reload succeeded; at least one non-persistent buffer differs from reference |
| `removed_api_import_error` | yes | import/load failed because a Transformers API used by remote code was removed in v5 |
| `missing_dependency`, `*_error`, `timeout`, `fixture_too_large`, `no_remote_auto_class`, `fixture_error` | no | environment/optional dependency/complexity/config failure; not counted as definitive verdict |

"Affected" = `corrupted_buffers` or `removed_api_import_error`.

## Generated `_init_weights` patch

For every corrupted case the scanner encodes the reference bytes of each
mismatched non-persistent buffer (base64, plus a compact `arange:N` encoding for
int64 `torch.arange` buffers) and emits a block appended to the defining modeling
file. The block wraps the target model class's `_init_weights` so that after the
original initializer runs it restores the reference buffers for the module (and
its subtree); it also wraps `initialize_weights` as a safety net for composite
models where Transformers dispatches child sub-models' own initializers. Buffers
are copied in place when shape/dtype match, preserving device placement and
aliases; otherwise the buffer is re-registered.

The patch is checkpoint/config-specific (embeds reference tensor bytes rather
than re-deriving formulas). That makes bitwise equality testable and generic
across opaque remote constructors, but it is not a human-minimal upstream patch:
a maintainer would normally write the missing formula into `_init_weights`.
The gate counts a case fixed only when a patched re-scan returns `clean` with
the same non-persistent buffer count (all buffers bitwise equal to the fresh
reference).

## Corpus, citations, controls, mutations

- **Corpus:** `experiments/corpus_manifest.json` is a snapshot of the Hugging
  Face Hub API `filter=custom_code&sort=downloads&direction=-1`, filtered to
  non-gated repos with `config.json` and at least one `.py` file (top 600 by
  downloads; pinned `sha` and `.py` file list stored). Every attempted repo is
  scanned at its pinned commit. Only `config.json` and `.py` files (including
  pinned cross-repo `auto_map` code repos) are downloaded; all successful
  downloads are recorded in `reports/download_log.json` and checked to be only
  `.json`/`.py`. No weight files are requested.
- **Cited failures (`experiments/cited_manifest.json`):**
  - `gte-multilingual-base` at pre-fix commit `9bbca17d9273` (cross-repo code
    `Alibaba-NLP/new-impl` pinned `40ced75c3017`); expected corrupted
    `position_ids`/rotary buffers.
  - `EXAONE-3.0`: the original LGAI repo is gated (HTTP 401), so the ungated
    `ModelCloud/EXAONE-3.0-7.8B-Instruct-gptq-4bit` mirror supplying the same
    EXAONE-3.0 remote code is pinned at `d0fb2f780279`; quantization config is
    stripped for the tiny dense model.
  - `Ling-2.6-flash` at `89f8441a8702`: at the pinned commit the modeling file
    imports the removed symbol `is_torch_fx_available` and the optional `fla`
    package before construction; the cited buffer corruption is not reached and
    is reported as not reproduced unless `corrupted_buffers` is observed.
  - `internlm2` (`internlm/internlm2-7b` at `8fbef1b948aa`): the config's
    `rope_scaling: null` triggers the recorded identity shim; then corrupted
    rotary `inv_freq` is observed.
  - `deepseek-moe` (`deepseek-ai/deepseek-moe-16b-base` at `521d2bc4fb69`):
    expected `removed_api_import_error` for `is_torch_fx_available`.
- **Native controls (`experiments/run_controls.py`):** deterministic list of
  built-in Transformers architectures; shrunken config-only fixtures scanned
  through the same container pipeline; a native architecture is a false positive
  if it is not `clean`. S3 requires >= 50 definitively scanned and FP rate <= 2%.
- **Injected buffer faults (`experiments/run_mutations.py`):** synthetic
  remote-code fixtures (`src/coldbuffer/synthetic.py`) with constructor-computed
  non-persistent buffers and `_init_weights` omission/partial-refill faults
  (`missing`, `half` in-place partial copy, `skip_last`, `skip_first`,
  `skip_int`, `skip_float`, `only_layer0`, `only_even`) across four module
  layouts and varied buffer kinds/shapes. A fault is detected only when the
  container returns `corrupted_buffers` with mismatches. Twelve clean synthetic
  fixtures run as sanity controls.
- **Patch evaluation:** every corrupted real case (scan + cited) is re-run with
  its generated patch appended to the target modeling file; fixed requires
  `clean` with matching non-persistent buffer count.
- **Determinism:** `run_all.py` runs the full pipeline twice. Run 2 reuses run
  1's pinned fixture files and reruns every container scan independently. The
  five verdict reports are canonical JSON sorted deterministically and must have
  identical sha256 across both runs; `reports/determinism.json` records hashes
  and `check_gate.py --verify-fresh` re-checks them against the checked-in files.

## Isolation and hygiene

`docker run --rm --name cb-<id> --network none --read-only --user 65534:65534
--cap-drop ALL --security-opt no-new-privileges --memory 4g --memory-swap 4g
--pids-limit 128 --cpus 1 --cpu-shares 128 --tmpfs /tmp:rw,nosuid,nodev,size=512m`
with only the fixture mounted read-only at `/job/model`; env sets `HOME=/tmp`,
`HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `PYTHONDONTWRITEBYTECODE=1`,
`CUDA_VISIBLE_DEVICES=`, and the host command runs under `nice -n 10`. Result
JSON is printed on a marker line; model stdout/stderr are discarded inside the
container. Downloads run through a whitelist (`config.json` or `.py` only),
size caps (config 512 KiB, code file 1 MiB, total code 4 MiB, <= 80 files), and
a bounded HTTP semaphore with retries.

## Limitations

- Only custom-code repos tagged `custom_code` in the top 600 by downloads were
  scanned; this is a bounded, download-biased sample, not all ~36k+ custom-code
  repos.
- Tiny shrunken configs, bfloat16/float16 configs normalized to float32, and
  tokenizer/processor-free construction mean some real failures are not
  exercised; missing GPU kernels/optional deps are non-definitive.
- The scanner tests non-persistent buffer integrity, not full numerical output;
  removed-API import failures are a separate compatibility category.
- The config-shim, gated-mirror EXAONE code, and non-reproduced Ling case are
  documented deviations; the same-config shim applies only after a specific
  `KeyError('type'/'factor')` on rope config.
- Patches embed reference tensor bytes for the scanned tiny config and are
  validated only on the tiny checkpoint/config, not on full-size weights.
- CPU-only; GPU-specific model code paths are not exercised.
