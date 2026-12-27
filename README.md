# coldbuffer

Find Hugging Face Hub remote-code models that Transformers 5 silently corrupts
because their custom model code never refills non-persistent buffers (for
example RoPE `inv_freq`, `position_ids`, `cos`/`sin` caches and linear-attention
decay slopes) after meta-device construction and `from_pretrained`, and generate
an `_init_weights` buffer-restore patch.

`coldbuffer` is a pre-registered, gate-checked research tool. It downloads only
`config.json` and `.py` source files at pinned commits (never weight files),
shrinks the config, saves a tiny random checkpoint, reloads it under pinned
Transformers 5 inside an isolated no-network non-root Docker container with
`torch.empty_like` poisoned by a deterministic sentinel, compares every
non-persistent buffer bitwise with fresh constructor values, classifies
removed-Transformers-API import failures, and emits a patch for corrupted cases.

## Snapshot (v0.1.0)

| Metric | Gate result |
|---|---|
| Pre-registered gate | **PASSED** (`gate_passed=true`, `all_success_passed=true`, `kill_triggered=false`) |
| S1 corpus + hygiene | 590/600 pinned custom-code repos attempted; 236 definitive verdicts (100 clean, 40 `corrupted_buffers`, 96 `removed_api_import_error`); 10 deterministic fixture skips; 3,479 downloads (595 `.json`, 2,884 `.py`, 62.1 MB), **0 weight files**; checked-in fixtures 19,911 B; max tiny checkpoint 4,604,919 B (31 oversized rejected) |
| S2 cited failures | **4/5 reproduced**: gte-multilingual-base pre-fix, EXAONE-3.0, internlm2 (recorded `rope_scaling_identity` shim), deepseek-moe `is_torch_fx_available` import error; Ling-2.6-flash not reproduced (blocked by optional `fla` dependency / removed API at pinned commit) |
| S3 native controls | 62 built-in architectures scanned, **0 flagged**, FP rate 0.0% |
| S4 injected faults | **108/108** detected (recall 100%); 12/12 clean synthetic controls clean |
| S5 generated patch | **41/43** corrupted cases fixed with buffers bitwise equal (95.35%); 2 unfixed are extra-buffer-only `vllm-sr/d3-{flash,mini}` |
| S6 determinism | all 5 verdict reports byte-identical across two runs (`reports/determinism.json`) |
| Kill criteria | K1 135 affected beyond cited, K2 4 cited reproduced, K3 0.0% FP — none triggered |

See `reports/gate.json`, `reports/atlas.md`, `reports/findings.md` and
`reports/determinism.json` for the checked-in evidence.

## Quick start

Requirements: Python 3.12, `uv`, and Docker (for the isolated runner).

```bash
uv sync --frozen
uv run coldbuffer build-image

# Inspect the checked-in buggy synthetic fixture:
uv run coldbuffer inspect fixtures/tiny_remote_missing --emit-patch

# Scan a real Hub repo at a pinned commit (downloads config.json + *.py only):
uv run coldbuffer scan-hub Alibaba-NLP/gte-multilingual-base \
  --revision 9bbca17d9273fd0d03d5725c7a4b0f6b45142062 --emit-patch

# Generate and apply a patch to a local fixture copy:
uv run coldbuffer patch fixtures/tiny_remote_missing /tmp/tiny_patched
```

`scan-hub` accepts an optional `--revision` (commit sha / branch / tag; the
resolved commit is pinned for the run) and prints per-buffer evidence. Use
`--json` for machine-readable output and `--patch-out DIR` to write the generated
patch block.

## CLI

| Command | Purpose |
|---|---|
| `coldbuffer build-image` | Build the pinned runner image (`python:3.12-slim`, torch 2.9.1+cpu, transformers 5.27.1). |
| `coldbuffer inspect FIXTURE [--emit-patch] [--save-patch PATH] [--json]` | Scan a local fixture directory containing `config.json` and remote `.py` code in the isolated container. |
| `coldbuffer scan-hub REPO [--revision REV] [--emit-patch] [--patch-out DIR] [--keep-fixture] [--json]` | Download only config + code files at a pinned Hub commit and scan. |
| `coldbuffer patch FIXTURE OUT_DIR` | Scan a fixture, generate the patch, and write a patched fixture copy. |

### Outcome taxonomy

| Outcome | Definitive? | Meaning |
|---|---|---|
| `clean` | yes | reload succeeded and every non-persistent buffer is bitwise equal to fresh `from_config` values |
| `corrupted_buffers` | yes | reload succeeded but >= 1 non-persistent buffer differs from reference (silent corruption) |
| `removed_api_import_error` | yes | remote code imports a Transformers symbol/module removed in v5 (`is_torch_fx_available`, `transformers.modeling_attn_mask_utils`, ...) |
| `missing_dependency`, `config_error`, `construct_error`, `reload_error`, `timeout`, `fixture_too_large`, `no_remote_auto_class`, `fixture_error` | no | environment/optional dependency/bounded-fixture failure; not counted as a definitive verdict |

### Generated patch

For a corrupted case the container emits a code block to append to the defining
modeling file. It encodes the reference bytes of the mismatched non-persistent
buffers (base64, or compact `arange:N` for int64 ranges) and wraps the model
class's `_init_weights` (plus an `initialize_weights` safety net for composite
models) so reloaded modules get those buffers restored bitwise. The patch is
validated by re-scanning the patched fixture in a fresh container; the gate
requires >= 80% of corrupted cases to become `clean` with all non-persistent
buffers bitwise equal.

## Evidence pipeline

```bash
# Full reproducible run: 600 pinned custom-code repos + 5 cited failures +
# native controls + 108 injected faults + patch evaluation, twice for determinism.
uv run python experiments/run_all.py --runtime .runtime/full --out-reports reports
uv run python experiments/manifest_fixtures.py
uv run python experiments/build_atlas.py
uv run python experiments/check_gate.py            # writes reports/gate.json
uv run python experiments/check_gate.py --verify-fresh
```

Pre-registered criteria live in `GATE.md` and are copied verbatim from
`proposals/batch-06-selected.md`. `experiments/check_gate.py` computes all
observed values from checked-in reports; `--verify-fresh` recomputes the gate
and verifies determinism hashes offline (used in CI).

`experiments/run_all.py` run 2 reuses run 1's pinned fixture files (same commit
pins) and reruns every container scan independently; the five verdict reports
must be byte-identical (`reports/determinism.json`).

## Security model

- Untrusted Hub model code runs **only** in Docker:
  `--network none --read-only --user 65534:65534 --cap-drop ALL
  --security-opt no-new-privileges --memory 4g --memory-swap 4g --pids-limit 128
  --cpus 1 --cpu-shares 128`, tmpfs `/tmp` (512 MiB), read-only fixture mount,
  no host HOME or secrets, `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, host
  process under `nice -n 10`.
- Downloader whitelist: only `config.json` (<= 512 KiB) and `.py` files (<= 1 MiB
  each, <= 4 MiB and <= 80 files per repo), including pinned cross-repo
  `auto_map` code; weight extensions (`.safetensors`, `.bin`, `.pt`, `.gguf`,
  `.onnx`, ...) are refused and never requested. Every successful download is
  recorded in `reports/download_log.json` and gate-checked for zero weight files.
- Gated repos are skipped (respecting Hub access terms); only public code/config
  is fetched. No Hub token or secret is used.
- Checked-in fixtures total < 5 MB (`reports/fixtures_manifest.json`); generated
  tiny checkpoints over 5 MB are rejected (`fixture_too_large`).
- No GPU, no paid APIs, no automatic upstream issue/PR filing.

## Prior art and honesty

The underlying Transformers 5 mechanism is known prior art. See
`docs/prior-art.md` for links: transformers #43950, #44561, #48892/#48932
(closed unmerged), #49880; Unsloth #11609; GPTQModel #5311/#5323, #10612/#10623;
TransformerLens `buffer_restore`; `mlinter`; `hf-code-audit`.

What this project adds is a local containerized scanner with sentinel poisoning
and bitwise comparison, a deterministic atlas over hundreds of pinned Hub
custom-code repos separating silent buffer corruption from removed-API import
breaks, and an evaluated `_init_weights` patch generator. Reproduced cited
issues are labeled reproductions; additional affected Hub repos in the atlas are
candidate findings from this bounded scan and were not reported to or confirmed
by their publishers/maintainers. See `reports/findings.md` and
`docs/methodology.md` for exact scope, deviations (gated EXAONE mirror,
`rope_scaling` identity shim, Ling-2.6-flash not reproduced as buffer
corruption) and limitations.

## Development and tests

```bash
uv run ruff check .
uv run pytest -m "not live" -q   # fast offline tests, no Docker/network
uv run pytest -m live -q         # Docker runner; one test uses Hub network
```

CI runs an offline job (lint, offline tests, gate freshness) and a live job
(build pinned Docker image, live tests, bounded live smoke of 5 cited repos +
native controls + 16 injected faults + gate freshness; no secrets/paid APIs).

## Repository layout

- `src/coldbuffer/` — scanner (`container_inspect.py`), Hub downloader,
  hardened Docker runner, pipeline, synthetic mutation fixtures, CLI.
- `docker/` — pinned runner image and requirements.
- `experiments/` — corpus/cited manifests, report generators, live smoke,
  `check_gate.py`, atlas builder.
- `fixtures/` — checked-in synthetic remote-code fixtures (< 5 MB total).
- `tests/` — 31 offline tests + 2 live tests.
- `reports/` — checked-in evidence, atlas, findings, `gate.json`.
- `docs/` — methodology, prior art; `GATE.md` — pre-registered gate; `AGENTS.md`
  — project instructions; `CHANGELOG.md` — release notes.

## License

Apache-2.0. See `LICENSE`.
