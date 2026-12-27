#!/usr/bin/env python3
"""Build the static coldbuffer atlas (Markdown + HTML) from checked-in reports."""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(path: Path) -> dict:
    return json.loads(path.read_text()) if path.is_file() else {}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reports", default=str(ROOT / "reports"))
    args = ap.parse_args()
    rd = Path(args.reports)
    scan = load(rd / "scan.json")
    cited = load(rd / "cited.json")
    controls = load(rd / "controls.json")
    mutations = load(rd / "mutations.json")
    patch_eval = load(rd / "patch_eval.json")
    gate = load(rd / "gate.json")

    results = scan.get("results") or []
    affected = [r for r in results if r.get("outcome") in ("corrupted_buffers", "removed_api_import_error")]
    corrupted = [r for r in results if r.get("outcome") == "corrupted_buffers"]

    md = []
    md.append("# coldbuffer atlas")
    md.append("")
    md.append("Static atlas generated from checked-in reports by `experiments/build_atlas.py`.")
    md.append("")
    md.append("## Summary")
    md.append("")
    md.append(f"- Gate passed: `{gate.get('gate_passed')}`")
    md.append(f"- Corpus candidates: {len(scan.get('results') or [])} attempted, {scan.get('definitive')} definitive verdicts")
    md.append(f"- Affected: {scan.get('affected')} (`corrupted_buffers`: {scan.get('corrupted')}, `removed_api_import_error`: {scan.get('removed_api')}); clean: {scan.get('clean')}; skipped: {scan.get('skipped')}")
    md.append(f"- Cited failures reproduced: {cited.get('reproduced')}/{cited.get('total')}")
    md.append(f"- Native controls: {controls.get('native_architectures_scanned')} scanned, {controls.get('flagged')} flagged (FP rate {controls.get('fp_rate')})")
    md.append(f"- Injected buffer faults: {mutations.get('detected')}/{mutations.get('injected_faults')} detected (recall {mutations.get('recall')})")
    md.append(f"- Generated patches: {patch_eval.get('fixed')}/{patch_eval.get('corrupted_cases')} fixed bitwise (rate {patch_eval.get('fix_rate')})")
    md.append("")
    md.append("## Affected repos (buffer corruption)")
    md.append("")
    md.append("| repo | pinned revision | mismatched non-persistent buffers | config shim |")
    md.append("|---|---|---|---|")
    for r in sorted(corrupted, key=lambda x: x["repo"]):
        names = ", ".join(r.get("mismatch_names") or [])
        md.append(
            f"| `{r['repo']}` | `{r['revision']}` | {r.get('mismatch_count')}: {names} | {r.get('config_shim') or ''} |"
        )
    md.append("")
    md.append("## Affected repos (removed Transformers API import failures)")
    md.append("")
    md.append("| repo | pinned revision | missing API | missing module |")
    md.append("|---|---|---|---|")
    for r in sorted(
        [x for x in affected if x.get("outcome") == "removed_api_import_error"],
        key=lambda x: x["repo"],
    ):
        md.append(
            f"| `{r['repo']}` | `{r['revision']}` | `{r.get('missing_api')}` | `{r.get('missing_module')}` |"
        )
    md.append("")
    md.append("## Cited failures")
    md.append("")
    md.append("| id | repo | pinned revision | outcome | reproduced | observed |")
    md.append("|---|---|---|---|---|---|")
    for r in cited.get("results") or []:
        md.append(
            f"| {r.get('id')} | `{r.get('repo')}` | `{r.get('revision')}` | {r.get('outcome')} | {r.get('reproduced')} | {str(r.get('observed') or '').replace('|', '/')} |"
        )
    md.append("")
    md.append("## Patch evaluation")
    md.append("")
    md.append("| kind | id | buffers | patch bytes | after | fixed | bitwise equal |")
    md.append("|---|---|---:|---:|---|---|---|")
    for r in patch_eval.get("results") or []:
        md.append(
            f"| {r.get('kind')} | `{r.get('id')}` | {r.get('buffer_count')} | {r.get('patch_bytes')} | {r.get('after_outcome')} | {r.get('fixed')} | {r.get('buffers_bitwise_equal')} |"
        )
    md.append("")
    md.append("## Full corpus verdicts")
    md.append("")
    md.append("| repo | pinned revision | outcome | definitive | non-persistent buffers | mismatched | detail |")
    md.append("|---|---|---|---|---:|---:|---|")
    for r in sorted(results, key=lambda x: x["repo"]):
        detail = r.get("missing_api") or r.get("error_class") or ""
        if r.get("config_shim"):
            detail = f"{detail} shim={r.get('config_shim')}"
        md.append(
            f"| `{r['repo']}` | `{r['revision'][:12]}` | {r.get('outcome')} | {r.get('definitive')} | {r.get('non_persistent_buffers') if r.get('non_persistent_buffers') is not None else ''} | {r.get('mismatch_count') if r.get('mismatch_count') is not None else ''} | {detail} |"
        )
    md_text = "\n".join(md) + "\n"
    (rd / "atlas.md").write_text(md_text)

    # Simple self-contained HTML rendering of the same tables.
    rows_html = []
    for r in sorted(results, key=lambda x: x["repo"]):
        cls = "bad" if r.get("outcome") == "corrupted_buffers" else (
            "warn" if r.get("outcome") == "removed_api_import_error" else ""
        )
        detail = r.get("missing_api") or r.get("error_class") or ""
        if r.get("config_shim"):
            detail = f"{detail} shim={r.get('config_shim')}"
        rows_html.append(
            f"<tr class='{cls}'><td>{html.escape(r['repo'])}</td>"
            f"<td><code>{html.escape(r['revision'][:12])}</code></td>"
            f"<td>{html.escape(str(r.get('outcome')))}</td>"
            f"<td>{html.escape(str(r.get('definitive')))}</td>"
            f"<td>{html.escape(str(r.get('non_persistent_buffers')))}</td>"
            f"<td>{html.escape(str(r.get('mismatch_count')))}</td>"
            f"<td>{html.escape(str(detail))}</td></tr>"
        )
    affected_html = []
    for r in sorted(corrupted, key=lambda x: x["repo"]):
        affected_html.append(
            f"<tr class='bad'><td>{html.escape(r['repo'])}</td><td><code>{html.escape(r['revision'][:12])}</code></td>"
            f"<td>{html.escape(str(r.get('mismatch_count')))}</td>"
            f"<td>{html.escape(', '.join(r.get('mismatch_names') or []))}</td>"
            f"<td>{html.escape(str(r.get('config_shim') or ''))}</td></tr>"
        )
    html_doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>coldbuffer atlas</title>
<style>
body{{font-family:system-ui,sans-serif;margin:2rem;color:#111}}
table{{border-collapse:collapse;width:100%;font-size:13px;margin-bottom:2rem}}
th,td{{border:1px solid #ddd;padding:4px 6px;text-align:left;vertical-align:top}}
th{{background:#f4f4f4;position:sticky;top:0}}
tr.bad{{background:#fff1f0}} tr.warn{{background:#fffbe6}}
code{{font-size:12px}} .summary{{background:#f6f8fa;padding:1rem;border-radius:6px}}
</style></head><body>
<h1>coldbuffer atlas</h1>
<div class="summary">
<p>Gate passed: <b>{html.escape(str(gate.get('gate_passed')))}</b></p>
<p>Attempted: {scan.get('attempted')} &middot; definitive: {scan.get('definitive')} &middot; affected: {scan.get('affected')} ({scan.get('corrupted')} corrupted buffers, {scan.get('removed_api')} removed API import errors) &middot; clean: {scan.get('clean')}</p>
<p>Cited reproduced: {cited.get('reproduced')}/{cited.get('total')} &middot; native control FP: {controls.get('fp_rate')} ({controls.get('flagged')}/{controls.get('native_architectures_scanned')}) &middot; mutation recall: {mutations.get('recall')} ({mutations.get('detected')}/{mutations.get('injected_faults')}) &middot; patch fix rate: {patch_eval.get('fix_rate')} ({patch_eval.get('fixed')}/{patch_eval.get('corrupted_cases')})</p>
</div>
<h2>Affected repos: non-persistent buffer corruption</h2>
<table><thead><tr><th>repo</th><th>pinned revision</th><th>mismatched</th><th>buffer names</th><th>config shim</th></tr></thead>
<tbody>{''.join(affected_html)}</tbody></table>
<h2>Full corpus verdicts</h2>
<table><thead><tr><th>repo</th><th>revision</th><th>outcome</th><th>definitive</th><th>non-persistent buffers</th><th>mismatched</th><th>detail</th></tr></thead>
<tbody>{''.join(rows_html)}</tbody></table>
</body></html>
"""
    (rd / "atlas.html").write_text(html_doc)
    print(f"wrote {rd / 'atlas.md'} and {rd / 'atlas.html'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
