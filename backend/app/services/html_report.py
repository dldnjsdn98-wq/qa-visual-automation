"""M4-3b: single self-contained offline HTML diff report for a QA run.

Guarantees (M4-3b / M4-GAP-03):

* one file, no external URLs, CDNs, fonts, or scripts; a restrictive CSP meta
  (``default-src 'none'; img-src data:; style-src 'unsafe-inline'``) blocks script
  execution even if a value slipped through escaping;
* step/baseline/diff/ROI PNGs inlined as Base64 ``data:`` URIs, read only through
  ``qa_runner``'s validated artifact reader (name regex, regular file, no links);
* pure CSS comparison: side-by-side grid plus a radio-button toggle
  (baseline / current / diff) per step;
* every report value is escaped: ``jinja2`` with ``autoescape=True`` when installed,
  otherwise the stdlib ``html.escape(quote=True)`` renderer. Both render the same
  view model; a jinja2 failure falls back to the stdlib renderer.
"""
from __future__ import annotations

import base64
import html
import logging
import re
from pathlib import Path
from typing import Any

from backend.app.services import qa_run_store, qa_runner

log = logging.getLogger(__name__)

MAX_INLINE_IMAGE_BYTES = 20 * 1024 * 1024
MAX_TOTAL_INLINE_BYTES = 96 * 1024 * 1024
_SAFE_RUN_ID_RE = re.compile(r"[^A-Za-z0-9_-]+")

CSP = "default-src 'none'; img-src data:; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"

STYLE = """
*{box-sizing:border-box}body{margin:0;padding:24px;font:14px/1.5 system-ui,-apple-system,"Segoe UI",
"Malgun Gothic",sans-serif;background:#f6f7f9;color:#1d232b}h1{font-size:20px;margin:0 0 4px}
h2{font-size:16px;margin:0}.meta{color:#5a6472;margin:0 0 16px}.card{background:#fff;border:1px solid #dde1e6;
border-radius:8px;padding:16px;margin:0 0 16px}.kv{display:grid;grid-template-columns:max-content 1fr;
gap:2px 16px;margin:8px 0 0}.kv dt{color:#5a6472}.kv dd{margin:0;word-break:break-all}
.badge{display:inline-block;padding:1px 8px;border-radius:999px;font-size:12px;font-weight:600;
background:#e6e9ee;color:#36404d}.s-REGRESSION,.s-FAILED,.s-ERROR,.s-NO_CAPTURE{background:#fde2e1;color:#a4161a}
.s-CHANGED,.s-UI_CHANGED,.s-DATA_CHANGED,.s-CANCELLED{background:#fff1d6;color:#8a5300}
.s-UNCHANGED,.s-BASELINE_SAVED,.s-PASSED,.s-BASELINE{background:#dff5e3;color:#1e6b34}
.s-EXPECTED_CHANGE,.s-NO_BASELINE,.s-SKIPPED{background:#e2ecfb;color:#1d4f91}
.step-head{display:flex;gap:8px;align-items:center;flex-wrap:wrap}.cmp{margin-top:12px}
.cmp input{position:absolute;opacity:0;pointer-events:none}.tabs{display:flex;gap:4px;margin-bottom:8px}
.tabs label{cursor:pointer;padding:4px 10px;border:1px solid #c5cbd3;border-radius:6px;background:#fff;
user-select:none}.panes .pane{display:none}.panes .pane figure{margin:0}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}
figure{margin:0}figcaption{font-size:12px;color:#5a6472;margin-bottom:4px}
img{max-width:100%;height:auto;border:1px solid #dde1e6;border-radius:4px;background:#fff;display:block}
.missing{padding:24px;border:1px dashed #c5cbd3;border-radius:4px;color:#8a94a3;text-align:center;font-size:12px}
.m-sbs:checked~.tabs .l-sbs,.m-base:checked~.tabs .l-base,.m-cur:checked~.tabs .l-cur,
.m-diff:checked~.tabs .l-diff{background:#1d4f91;border-color:#1d4f91;color:#fff}
.m-sbs:checked~.panes .p-sbs,.m-base:checked~.panes .p-base,.m-cur:checked~.panes .p-cur,
.m-diff:checked~.panes .p-diff{display:block}
table{border-collapse:collapse;width:100%;margin-top:12px;font-size:13px}th,td{border:1px solid #dde1e6;
padding:6px 8px;text-align:left;vertical-align:top}th{background:#f0f2f5}td img{max-width:220px}
.text{white-space:pre-wrap;word-break:break-word}footer{color:#8a94a3;font-size:12px;margin-top:24px}
"""


def safe_run_id(run_id: Any) -> str:
    """Filename-safe run id for ``Content-Disposition`` (never empty)."""
    cleaned = _SAFE_RUN_ID_RE.sub("_", str(run_id or ""))[:64].strip("_")
    return cleaned or "run"


def _text(value: Any) -> str:
    if value is None:
        return "-"
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, float):
        return f"{value:.4f}".rstrip("0").rstrip(".")
    return str(value)


class _ImageBudget:
    def __init__(self, run_dir: Path) -> None:
        self.run_dir = run_dir
        self.remaining = MAX_TOTAL_INLINE_BYTES
        self.omitted = 0

    def data_uri(self, filename: Any) -> str | None:
        if not isinstance(filename, str) or not filename:
            return None
        try:
            data = qa_run_store.read_artifact(self.run_dir, filename)
        except OSError:
            data = None
        if data is None:
            return None
        if len(data) > MAX_INLINE_IMAGE_BYTES or len(data) > self.remaining:
            self.omitted += 1
            return None
        self.remaining -= len(data)
        mime = "image/webp" if filename.lower().endswith(".webp") else "image/png"
        return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def build_view_model(report: dict[str, Any], run_dir: str | Path) -> dict[str, Any]:
    """Plain-data view model; every string is raw (escaping is the renderer's job)."""
    images = _ImageBudget(Path(run_dir))
    summary = report.get("summary") if isinstance(report.get("summary"), dict) else {}
    meta_keys = (
        ("Run ID", "run_id"), ("Mode", "mode"), ("Scenario", "scenario_filename"),
        ("Scenario name", "scenario_name"), ("Platform", "platform"), ("Device", "serial"),
        ("Package", "package_name"), ("Baseline run", "baseline_run_id"), ("Project", "project_slug"),
        ("Created", "created_at"), ("Finished", "finished_at"),
    )
    summary_keys = (
        ("Total steps", "total_steps"), ("Passed steps", "passed_steps"), ("Watched ROIs", "total_rois"),
        ("Unchanged ROIs", "unchanged_rois"), ("UI changed ROIs", "ui_changed_rois"),
        ("Data changed ROIs", "data_changed_rois"), ("Regression ROIs", "regression_rois"),
        ("Expected change ROIs", "expected_change_rois"), ("Screen changed steps", "screen_changed_steps"),
        ("Missing baseline steps", "missing_baseline_steps"),
    )
    steps: list[dict[str, Any]] = []
    for position, step in enumerate(report.get("steps") or []):
        if not isinstance(step, dict):
            continue
        full = step.get("full_diff") if isinstance(step.get("full_diff"), dict) else {}
        if step.get("skipped"):
            status = "SKIPPED"
        else:
            status = "PASSED" if step.get("success") else "FAILED"
        rois = []
        for roi in step.get("rois") or []:
            if not isinstance(roi, dict):
                continue
            rois.append({
                "name": _text(roi.get("name")),
                "status": _text(roi.get("status")),
                "reason": _text(roi.get("reason")),
                "expected_text": _text(roi.get("expected_text")),
                "baseline_text": _text(roi.get("baseline_text")),
                "current_text": _text(roi.get("current_text")),
                "ocr_error": _text(roi.get("ocr_error")),
                "baseline_img": images.data_uri(roi.get("baseline_artifact")),
                "current_img": images.data_uri(roi.get("current_artifact")),
                "diff_img": images.data_uri(roi.get("diff_artifact")),
            })
        steps.append({
            "uid": f"s{position}",
            "index": _text(step.get("step_index")),
            "name": _text(step.get("name")),
            "status": status,
            "reason": _text(step.get("reason")),
            "error": _text(step.get("error")) if step.get("error") else None,
            "detected_state": _text(step.get("detected_state")),
            "similarity": _text(full.get("visual_similarity")),
            "changed_ratio": _text(full.get("changed_pixel_ratio")),
            "visual_changed": full.get("visual_changed") is True,
            "baseline_img": images.data_uri(step.get("baseline_artifact")),
            "current_img": images.data_uri(step.get("screenshot_artifact")),
            "diff_img": images.data_uri(full.get("diff_artifact")),
            "rois": rois,
        })
    return {
        "title": f"QA Report - {_text(report.get('scenario_name') or report.get('scenario_filename'))}",
        "headline": _text(summary.get("headline")),
        "status": _text(summary.get("status")),
        "meta": [(label, _text(report.get(key))) for label, key in meta_keys],
        "summary": [(label, _text(summary.get(key))) for label, key in summary_keys],
        "steps": steps,
        "omitted_images": images.omitted,
    }


# ---------------------------------------------------------------------------
# stdlib renderer (always available)
# ---------------------------------------------------------------------------

def _e(value: Any) -> str:
    return html.escape(str(value), quote=True)


def _cls(value: Any) -> str:
    """Status CSS class: only [A-Za-z_] survives (cannot break the attribute)."""
    return re.sub(r"[^A-Za-z_]", "", str(value))[:40]


def _figure(caption: str, uri: str | None) -> str:
    body = f'<img alt="{_e(caption)}" src="{uri}">' if uri else '<div class="missing">no image</div>'
    return f"<figure><figcaption>{_e(caption)}</figcaption>{body}</figure>"


def _kv(rows: list[tuple[str, str]]) -> str:
    return '<dl class="kv">' + "".join(f"<dt>{_e(k)}</dt><dd>{_e(v)}</dd>" for k, v in rows) + "</dl>"


def _render_step(step: dict[str, Any]) -> str:
    uid = step["uid"]
    radios = "".join(
        f'<input type="radio" name="{uid}" id="{uid}-{mode}" class="m-{mode}"{" checked" if mode == "sbs" else ""}>'
        for mode in ("sbs", "base", "cur", "diff")
    )
    tabs = "".join(
        f'<label for="{uid}-{mode}" class="l-{mode}">{label}</label>'
        for mode, label in (("sbs", "Side by side"), ("base", "Baseline"), ("cur", "Current"), ("diff", "Diff"))
    )
    panes = (
        '<div class="pane p-sbs"><div class="grid">'
        + _figure("Baseline", step["baseline_img"]) + _figure("Current", step["current_img"])
        + _figure("Diff", step["diff_img"]) + "</div></div>"
        + f'<div class="pane p-base">{_figure("Baseline", step["baseline_img"])}</div>'
        + f'<div class="pane p-cur">{_figure("Current", step["current_img"])}</div>'
        + f'<div class="pane p-diff">{_figure("Diff", step["diff_img"])}</div>'
    )
    rows = []
    for roi in step["rois"]:
        cells = "".join(
            f"<td>{_figure(label, roi[key])}</td>"
            for label, key in (("Baseline", "baseline_img"), ("Current", "current_img"), ("Diff", "diff_img"))
        )
        rows.append(
            f'<tr><td>{_e(roi["name"])}</td><td><span class="badge s-{_cls(roi["status"])}">{_e(roi["status"])}</span>'
            f'<div class="text">{_e(roi["reason"])}</div></td><td class="text">{_e(roi["expected_text"])}</td>'
            f'<td class="text">{_e(roi["baseline_text"])}</td><td class="text">{_e(roi["current_text"])}</td>'
            f'<td class="text">{_e(roi["ocr_error"])}</td>{cells}</tr>'
        )
    table = (
        "<table><thead><tr><th>ROI</th><th>Status</th><th>Expected text</th><th>Baseline text</th>"
        "<th>Current text</th><th>OCR error</th><th>Baseline</th><th>Current</th><th>Diff</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table>"
    ) if rows else ""
    error = f'<p class="text">Error: {_e(step["error"])}</p>' if step["error"] else ""
    return (
        f'<section class="card"><div class="step-head"><h2>Step {_e(step["index"])}: {_e(step["name"])}</h2>'
        f'<span class="badge s-{_cls(step["status"])}">{_e(step["status"])}</span>'
        + ('<span class="badge s-CHANGED">screen changed</span>' if step["visual_changed"] else "")
        + "</div>"
        + _kv([("Reason", step["reason"]), ("Detected state", step["detected_state"]),
               ("Visual similarity", step["similarity"]), ("Changed pixel ratio", step["changed_ratio"])])
        + error
        + f'<div class="cmp">{radios}<div class="tabs">{tabs}</div><div class="panes">{panes}</div></div>'
        + table + "</section>"
    )


def render_view_model_stdlib(vm: dict[str, Any]) -> str:
    omitted = (
        f'<p class="meta">{vm["omitted_images"]} image(s) omitted: inline size limit reached.</p>'
        if vm["omitted_images"] else ""
    )
    return (
        '<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">'
        f'<meta http-equiv="Content-Security-Policy" content="{_e(CSP)}">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{_e(vm['title'])}</title><style>{STYLE}</style></head><body>"
        f"<h1>{_e(vm['title'])}</h1>"
        f'<p class="meta"><span class="badge s-{_cls(vm["status"])}">{_e(vm["status"])}</span> {_e(vm["headline"])}</p>'
        f"{omitted}"
        f'<section class="card"><h2>Run</h2>{_kv(vm["meta"])}</section>'
        f'<section class="card"><h2>Summary</h2>{_kv(vm["summary"])}</section>'
        + "".join(_render_step(step) for step in vm["steps"])
        + "<footer>Generated offline by QA Visual Automation. No external resources.</footer></body></html>"
    )


# ---------------------------------------------------------------------------
# jinja2 renderer (preferred when installed; autoescape=True)
# ---------------------------------------------------------------------------

_JINJA_TEMPLATE = """<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{{ csp }}">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{ vm.title }}</title><style>{{ style|safe }}</style></head><body>
<h1>{{ vm.title }}</h1>
<p class="meta"><span class="badge s-{{ cls(vm.status) }}">{{ vm.status }}</span> {{ vm.headline }}</p>
{% if vm.omitted_images %}<p class="meta">{{ vm.omitted_images }} image(s) omitted: inline size limit reached.</p>{% endif %}
{% macro kv(rows) %}<dl class="kv">{% for k, v in rows %}<dt>{{ k }}</dt><dd>{{ v }}</dd>{% endfor %}</dl>{% endmacro %}
{% macro fig(caption, uri) %}<figure><figcaption>{{ caption }}</figcaption>{% if uri %}<img alt="{{ caption }}" src="{{ uri }}">{% else %}<div class="missing">no image</div>{% endif %}</figure>{% endmacro %}
<section class="card"><h2>Run</h2>{{ kv(vm.meta) }}</section>
<section class="card"><h2>Summary</h2>{{ kv(vm.summary) }}</section>
{% for s in vm.steps %}<section class="card"><div class="step-head"><h2>Step {{ s.index }}: {{ s.name }}</h2>
<span class="badge s-{{ cls(s.status) }}">{{ s.status }}</span>{% if s.visual_changed %}<span class="badge s-CHANGED">screen changed</span>{% endif %}</div>
{{ kv([("Reason", s.reason), ("Detected state", s.detected_state), ("Visual similarity", s.similarity), ("Changed pixel ratio", s.changed_ratio)]) }}
{% if s.error %}<p class="text">Error: {{ s.error }}</p>{% endif %}
<div class="cmp">{% for mode in ["sbs", "base", "cur", "diff"] %}<input type="radio" name="{{ s.uid }}" id="{{ s.uid }}-{{ mode }}" class="m-{{ mode }}"{% if mode == "sbs" %} checked{% endif %}>{% endfor %}
<div class="tabs">{% for mode, label in [("sbs", "Side by side"), ("base", "Baseline"), ("cur", "Current"), ("diff", "Diff")] %}<label for="{{ s.uid }}-{{ mode }}" class="l-{{ mode }}">{{ label }}</label>{% endfor %}</div>
<div class="panes"><div class="pane p-sbs"><div class="grid">{{ fig("Baseline", s.baseline_img) }}{{ fig("Current", s.current_img) }}{{ fig("Diff", s.diff_img) }}</div></div>
<div class="pane p-base">{{ fig("Baseline", s.baseline_img) }}</div><div class="pane p-cur">{{ fig("Current", s.current_img) }}</div><div class="pane p-diff">{{ fig("Diff", s.diff_img) }}</div></div></div>
{% if s.rois %}<table><thead><tr><th>ROI</th><th>Status</th><th>Expected text</th><th>Baseline text</th><th>Current text</th><th>OCR error</th><th>Baseline</th><th>Current</th><th>Diff</th></tr></thead><tbody>
{% for r in s.rois %}<tr><td>{{ r.name }}</td><td><span class="badge s-{{ cls(r.status) }}">{{ r.status }}</span><div class="text">{{ r.reason }}</div></td>
<td class="text">{{ r.expected_text }}</td><td class="text">{{ r.baseline_text }}</td><td class="text">{{ r.current_text }}</td><td class="text">{{ r.ocr_error }}</td>
<td>{{ fig("Baseline", r.baseline_img) }}</td><td>{{ fig("Current", r.current_img) }}</td><td>{{ fig("Diff", r.diff_img) }}</td></tr>{% endfor %}</tbody></table>{% endif %}
</section>{% endfor %}
<footer>Generated offline by QA Visual Automation. No external resources.</footer></body></html>"""


def render_view_model_jinja(vm: dict[str, Any]) -> str | None:
    try:
        import jinja2
    except ImportError:
        return None
    env = jinja2.Environment(autoescape=True, undefined=jinja2.StrictUndefined)
    return env.from_string(_JINJA_TEMPLATE).render(vm=vm, csp=CSP, style=STYLE, cls=_cls)


def render_qa_run_html(report: dict[str, Any], run_dir: str | Path, *, engine: str = "auto") -> str:
    """Render ``report`` (``qa_runner`` report dict) with artifacts from ``run_dir``.

    ``engine``: ``"auto"`` (jinja2 if installed, else stdlib), ``"stdlib"``, or ``"jinja2"``.
    """
    vm = build_view_model(report, run_dir)
    if engine in ("auto", "jinja2"):
        try:
            rendered = render_view_model_jinja(vm)
        except Exception:  # noqa: BLE001 - template/runtime issue: degrade to the stdlib renderer
            if engine == "jinja2":
                raise
            log.exception("jinja2 report rendering failed; using stdlib renderer")
            rendered = None
        if rendered is not None:
            return rendered
        if engine == "jinja2":
            raise RuntimeError("jinja2 is not installed")
    return render_view_model_stdlib(vm)


def render_run_report(run_id: str, project_slug: str | None = None) -> tuple[str, str]:
    """``(html, filename)`` for a stored run; 400/404 come from ``qa_runner.get_qa_run``."""
    report = qa_runner.get_qa_run(run_id, project_slug=project_slug)
    run_dir = qa_runner.default_runs_root(project_slug) / run_id
    return render_qa_run_html(report, run_dir), f"qa_report_{safe_run_id(run_id)}.html"
