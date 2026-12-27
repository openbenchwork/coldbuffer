# Prior art and positioning

This project is a scanner/atlas + patch generator for a mechanism that is
already known in the ecosystem. It does not claim to have discovered the
underlying Transformers 5 buffer bug.

## Closest prior work

- **transformers #43950** — `from_pretrained()` silently corrupts non-persistent
  buffers under Transformers 5 (`gte-multilingual-base` repro). Closed with the
  maintainer note that remote code must initialize buffers in `_init_weights`:
  https://github.com/huggingface/transformers/issues/43950
- **transformers #48892 / PR #48932** — non-persistent buffers materialized
  uninitialized by `_move_missing_keys_from_meta_to_device`; PR #48932 ("Preserve
  non-persistent buffer values...") was closed unmerged:
  https://github.com/huggingface/transformers/issues/48892 ,
  https://github.com/huggingface/transformers/pull/48932
- **transformers PR #49880** — documentation-only PR on handling non-persistent
  buffer initialization in custom models: https://github.com/huggingface/transformers/pull/49880
- **Unsloth PR #11609** — `restore_remote_code_non_persistent_buffers` inside
  Unsloth loaders; reports Ling-2.6-flash (58 uncomputed buffers) and loss/logit
  divergence: https://github.com/unslothai/unsloth/pull/11609
- **GPTQModel #5311 / PR #5323** — EXAONE-3.0 rotary `inv_freq` left
  uninitialized (PPL 13.0 -> 478.9) on the Transformers bridge; fixed inside
  GPTQModel: https://github.com/ModelCloud/GPTQModel/issues/5311 ,
  https://github.com/ModelCloud/GPTQModel/pull/5323
- **GPTQModel #10612 / PR #10623** — InternLM2/InternVL composite-config
  non-persistent rotary buffer restore: https://github.com/ModelCloud/GPTQModel/issues/10612
- **GPTQModel #5433** — EXAONE-3.0 AWQ bridge missed the restore fix-ups.
- **TransformerLens `buffer_restore`** — loader-side repair of buffers:
  https://transformerlensorg.github.io/TransformerLens/generated/code/transformer_lens.model_bridge.buffer_restore.html
- **transformers `mlinter`** — modeling-convention linting (no Hub-wide verdict
  atlas): https://huggingface.co/blog/huggingface/mlinter
- **hf-code-audit** — Hub remote-code security auditing:
  https://github.com/eltociear/hf-code-audit
- **transformers #44561** — removal of `is_torch_fx_available` breaking
  `trust_remote_code` models such as `deepseek-moe-16b-base`:
  https://github.com/huggingface/transformers/issues/44561

## What coldbuffer adds

- A local, containerized scanner that gives a per-repo verdict from an actual
  Tiny-checkpoint save/reload under pinned Transformers 5, using sentinel
  poisoning of `torch.empty_like` and bitwise comparison against fresh
  `from_config` values.
- A deterministic static atlas over hundreds of pinned Hub custom-code repos,
  including separate categories for silent buffer corruption and removed-API
  import failures.
- A generated `_init_weights`/initializer patch that restores reference buffer
  bytes, evaluated by re-scanning patched fixtures for bitwise equality.
- Native-architecture controls and injected-fault mutation recall evidence.

## Known-vs-new labeling

The mechanism and the specific citations above are prior-known; reproductions
of gte-multilingual-base, EXAONE-3.0, internlm2 and deepseek-moe are
reproductions of known issues rather than new discoveries. Additional affected
Hub repos in the atlas are candidate findings from this bounded scan and have
not been confirmed by model publishers or maintainers. The corpus ranking is by
downloads and is not an exhaustive Hub census.
