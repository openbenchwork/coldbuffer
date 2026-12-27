# Changelog

## v0.1.0

Initial public release of `coldbuffer` (pre-registered gate passed).

### Added

- Isolated, no-network, non-root Docker runner (`python:3.12-slim`,
  `torch==2.9.1+cpu`, `transformers==5.27.1`, pinned deps) with sentinel
  poisoning of `torch.empty_like`/`torch.empty`, bitwise non-persistent buffer
  comparison against fresh `from_config` values, and deterministic removed-API
  classification.
- `coldbuffer` CLI (`build-image`, `inspect`, `scan-hub`, `patch`) with
  config/code-only Hub downloader (strict whitelist, zero weight files,
  download log).
- `_init_weights` buffer-restore patch generator (base64/arange-encoded reference
  bytes) and patch evaluation.
- Reproducible evidence pipeline (`experiments/run_all.py`) with two-run
  determinism check, 600-repo pinned custom-code corpus, 5 cited failure repros,
  62 native controls, 108 injected buffer faults, static atlas
  (`reports/atlas.md`, `reports/atlas.html`), findings and machine-checked
  `reports/gate.json`.
- Offline (31 tests) and live (2 tests) test suites, GitHub Actions CI with
  offline + bounded live jobs, uv packaging, Apache-2.0 license, docs.

### Gate results

- S1: 590 attempted / 236 definitive, 0 weight files, fixtures 19,911 B (<5 MB).
- S2: 4/5 cited failures reproduced (gte pre-fix, EXAONE-3.0, internlm2,
  deepseek-moe import); Ling-2.6-flash blocked by `fla`/removed API at pinned
  commit.
- S3: 0/62 native architectures flagged (0.0% FP).
- S4: 108/108 injected buffer faults detected (100% recall).
- S5: 41/43 corrupted cases fixed bitwise (95.35%).
- S6: two runs byte-identical for all five verdict reports; no kill triggered.

### Known limitations

- Bounded download-ranked top-600 `custom_code` corpus; candidate findings are
  not maintainer-confirmed.
- Tiny shrunken float32 configs, CPU only; non-definitive outcomes
  (`missing_dependency`, construct/config errors, timeouts, oversized fixtures)
  are excluded from definitive verdicts.
- EXAONE-3.0 cited code comes from an ungated ModelCloud mirror (LGAI repo is
  gated); internlm2 required an identity `rope_scaling` shim; Ling-2.6-flash not
  reproduced as buffer corruption.
- Patch embeds reference bytes for the scanned tiny config and does not fix
  extra-only buffer mismatches (`vllm-sr/d3-flash`, `d3-mini`).

