# coldbuffer — project instructions

## Purpose

`coldbuffer` scans Hugging Face Hub remote-code models for a Transformers 5
regression/contract issue: models constructed on the meta device have their
non-persistent buffers replaced with `torch.empty_like(...)` storage during
`from_pretrained`, and remote model code that computes buffers in `__init__`
(e.g. RoPE `inv_freq`, `position_ids`, decay slopes) but does not refill them
in `_init_weights` returns silently corrupted buffers. The tool also detects
removed-Transformers-API import failures and generates an `_init_weights`
buffer-restore patch for corrupted cases.

## Layout

- `src/coldbuffer/container_inspect.py` — code executed inside the pinned
  no-network, non-root Docker runner against untrusted Hub model code.
- `src/coldbuffer/hub.py` — metadata/config/`.py`-only downloader with strict
  extension whitelist and download log (never fetches weights).
- `src/coldbuffer/docker_runner.py` — hardened `docker run` wrapper.
- `src/coldbuffer/pipeline.py` — restart-safe corpus/cited/patch-eval stages.
- `src/coldbuffer/synthetic.py` — synthetic remote-code fixture generator for
  mutation testing.
- `src/coldbuffer/cli.py` — user CLI (`inspect`, `scan-hub`, `patch`,
  `build-image`).
- `docker/` — pinned runner image (`python:3.12-slim`, torch 2.9.1+cpu,
  transformers 5.27.1, pinned dependencies).
- `experiments/` — reproducible report generators and `check_gate.py`.
- `fixtures/` — small checked-in synthetic remote-code fixtures (total <= 5 MB).
- `tests/` — offline unit/functional tests (`-m "not live"`) and live tests
  (`-m live`; need Docker image and, for one test, Hub network).
- `reports/` — checked-in evidence (`scan.json`, `cited.json`, `controls.json`,
  `mutations.json`, `patch_eval.json`, `download_log.json`, `determinism.json`,
  `gate.json`, atlas, findings).
- `.runtime/` — ignored working data (fixtures, checkpoints, cases, logs).

## Commands

```bash
# Host dev env (pinned in uv.lock; torch CPU index configured in pyproject.toml)
uv sync --frozen
uv run ruff check .
uv run pytest -m "not live"      # fast offline tests, zero skips
uv run pytest -m live            # requires Docker; one test also needs Hub network

# Runner image (rebuild whenever container_inspect.py or docker/ changes)
uv run coldbuffer build-image
# or: docker build -f docker/Dockerfile -t coldbuffer-runner:tf5.27.1-torch2.9.1 .

# Scan one local fixture / one Hub repo (downloads config.json + *.py only)
uv run coldbuffer inspect fixtures/tiny_remote_missing --emit-patch
uv run coldbuffer scan-hub Alibaba-NLP/gte-multilingual-base \
  --revision 9bbca17d9273fd0d03d5725c7a4b0f6b45142062 --emit-patch
uv run coldbuffer patch fixtures/tiny_remote_missing /tmp/patched_fixture

# Full reproducible evidence (two runs, ~20 min on 14 cores; uses local Docker)
uv run python experiments/run_all.py --runtime .runtime/full --out-reports reports
uv run python experiments/build_atlas.py
uv run python experiments/check_gate.py            # writes reports/gate.json
uv run python experiments/check_gate.py --verify-fresh
```

## Safety and security rules

- Untrusted Hub model code is executed **only** inside the Docker runner with
  `--network none --read-only --user 65534:65534 --cap-drop ALL
  --security-opt no-new-privileges --memory 4g --pids-limit 128`, a read-only
  fixture mount, tmpfs `/tmp`, no host HOME, and no secrets.
- Never fetch model weight files (`.safetensors`, `.bin`, `.pt`, `.gguf`,
  `.onnx`, ...). The downloader whitelist allows only `config.json` and `.py`;
  every successful download is recorded in `reports/download_log.json`.
- Checked-in fixtures must stay <= 5 MB total; tiny generated checkpoints must
  stay <= 5 MB (larger cases are rejected as `fixture_too_large`).
- Keep workers bounded (<= 8) and container memory cap at 4 GB; processes run
  under `nice -n 10` with low `--cpu-shares`.
- No secrets, no tokens, no paid APIs, no GPU use. Do not push to the Hub or
  file upstream issues automatically.
- Do not weaken `GATE.md`; `experiments/check_gate.py` computes all observed
  values from checked-in evidence. Public repo/release happens only after
  `gate_passed=true`.

## Gotchas

- Editing `src/coldbuffer/container_inspect.py` requires rebuilding the Docker
  image; the runner executes the baked `/app/container_inspect.py`.
- `run_all.py` run 2 reuses run 1's pinned fixture files (same commit pins) and
  reruns every container scan independently; verdict reports must match
  byte-for-byte (`reports/determinism.json`).
- The scanner retries once with an identity `rope_scaling={"type":"linear",
  "factor":1.0}` shim for old remote configs that trigger transformers 5's
  `rope_scaling` normalization `KeyError('type')`; this is recorded as
  `config_shim=rope_scaling_identity`.
- LGAI-EXAONE/EXAONE-3.0-7.8B-Instruct is gated; the cited EXAONE-3.0 code is
  exercised from the ungated ModelCloud mirror.
- `config_shim`, `fixture_too_large`, `missing_dependency`, and other
  non-definitive outcomes are reported separately and are not counted as
  definitive verdicts.
