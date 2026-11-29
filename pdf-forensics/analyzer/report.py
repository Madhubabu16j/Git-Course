"""Console + standalone HTML report rendering."""

from __future__ import annotations

import datetime as _dt
import html
import json
import os
from typing import Dict, List

CONF_BADGE = {"high": "HIGH", "medium": "MED ", "low": "low "}
CONF_COLOR = {"high": "#b00020", "medium": "#b06a00", "low": "#4a4a4a"}
VERDICT_COLOR = {
    "LIKELY MODIFIED": "#b00020",
    "POSSIBLY MODIFIED": "#b06a00",
    "WEAK INDICATORS ONLY": "#7a7a00",
    "NO TRACES FOUND": "#1f7a1f",
}


# --------------------------------------------------------------------------- #
# Console
# --------------------------------------------------------------------------- #
def render_console(result: Dict) -> str:
    out = []
    v = result["verdict"]
    out.append("=" * 72)
    out.append(f"PDF FORENSICS REPORT  —  {result['file']}")
    out.append("=" * 72)
    out.append(f"VERDICT: {v['label']}")
    out.append(f"  {v['summary']}")
    c = v["counts"]
    out.append(f"  indicators: high={c['high']} medium={c['medium']} low={c['low']}")
    out.append("")

    for mod in result["modules"]:
        out.append(f"── {mod['module'].upper()} " + "─" * (66 - len(mod["module"])))
        for f in mod["findings"]:
            mark = "⚑" if f["tamper_indicator"] else " "
            badge = CONF_BADGE.get(f["confidence"], "    ")
            out.append(f"  {mark}[{badge}] {f['title']}")
            for line in _wrap(f["detail"], 66):
                out.append(f"        {line}")
        out.append("")

    out.append("-" * 72)
    out.append("NOTE: " + v["caveat"])
    out.append("-" * 72)
    return "\n".join(out)


def _wrap(text: str, width: int) -> List[str]:
    words = text.split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return lines


# --------------------------------------------------------------------------- #
# HTML
# --------------------------------------------------------------------------- #
def _evidence_html(ev: Dict) -> str:
    if not ev:
        return ""
    pretty = html.escape(json.dumps(ev, indent=2, default=str))
    return (
        "<details><summary>evidence</summary>"
        f"<pre>{pretty}</pre></details>"
    )


def render_html(result: Dict) -> str:
    v = result["verdict"]
    vcolor = VERDICT_COLOR.get(v["label"], "#333")
    now = _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    sections = []
    for mod in result["modules"]:
        rows = []
        for f in mod["findings"]:
            ccolor = CONF_COLOR.get(f["confidence"], "#444")
            flagmark = (
                '<span class="flag">⚑ indicator</span>'
                if f["tamper_indicator"]
                else '<span class="infotag">info</span>'
            )
            rows.append(
                f"""
                <div class="finding">
                  <div class="fhead">
                    <span class="conf" style="background:{ccolor}">
                      {html.escape(f['confidence'].upper())}
                    </span>
                    {flagmark}
                    <span class="ftitle">{html.escape(f['title'])}</span>
                  </div>
                  <div class="fdetail">{html.escape(f['detail'])}</div>
                  {_evidence_html(f['evidence'])}
                </div>"""
            )
        sections.append(
            f"""<section>
                  <h2>{html.escape(mod['module'].title())}</h2>
                  {''.join(rows)}
                </section>"""
        )

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>PDF Forensics Report</title>
<style>
  :root {{ color-scheme: light dark; }}
  body {{ font: 15px/1.5 -apple-system, Segoe UI, Roboto, sans-serif;
         margin: 0; background: #f6f6f7; color: #1a1a1a; }}
  @media (prefers-color-scheme: dark) {{
    body {{ background:#17181a; color:#e7e7e7; }}
    .card,section {{ background:#1f2124 !important; }}
    pre {{ background:#111 !important; color:#ddd; }}
  }}
  .wrap {{ max-width: 920px; margin: 0 auto; padding: 24px 16px 60px; }}
  .card {{ background:#fff; border-radius:12px; padding:20px 24px;
           box-shadow:0 1px 4px rgba(0,0,0,.08); margin-bottom:20px; }}
  .verdict {{ font-size:26px; font-weight:700; color:{vcolor}; }}
  .file {{ color:#777; word-break:break-all; font-size:13px; }}
  .counts span {{ display:inline-block; margin-right:14px; font-weight:600; }}
  section {{ background:#fff; border-radius:12px; padding:8px 24px 18px;
             box-shadow:0 1px 4px rgba(0,0,0,.08); margin-bottom:16px; }}
  h2 {{ font-size:18px; border-bottom:1px solid #8883; padding-bottom:6px; }}
  .finding {{ padding:10px 0; border-bottom:1px dashed #8883; }}
  .finding:last-child {{ border-bottom:none; }}
  .fhead {{ display:flex; align-items:center; gap:10px; flex-wrap:wrap; }}
  .conf {{ color:#fff; font-size:11px; font-weight:700; padding:2px 8px;
           border-radius:10px; }}
  .flag {{ color:#b00020; font-weight:700; font-size:12px; }}
  .infotag {{ color:#777; font-size:12px; }}
  .ftitle {{ font-weight:600; }}
  .fdetail {{ color:#555; margin:6px 0 4px; }}
  @media (prefers-color-scheme: dark) {{ .fdetail{{color:#bbb;}} .file{{color:#999;}} }}
  details {{ margin-top:6px; }} summary {{ cursor:pointer; color:#06c; font-size:13px; }}
  pre {{ background:#f0f0f2; padding:12px; border-radius:8px; overflow:auto;
         font-size:12px; max-height:360px; }}
  .caveat {{ background:#fff8e1; border:1px solid #e0c060; color:#6b5300;
             padding:14px 18px; border-radius:10px; font-size:13px; }}
  @media (prefers-color-scheme: dark) {{
    .caveat{{background:#2a2410;border-color:#7a6320;color:#e8d79a;}} }}
</style></head>
<body><div class="wrap">
  <div class="card">
    <div class="verdict">{html.escape(v['label'])}</div>
    <p>{html.escape(v['summary'])}</p>
    <div class="counts">
      <span style="color:#b00020">High: {v['counts']['high']}</span>
      <span style="color:#b06a00">Medium: {v['counts']['medium']}</span>
      <span style="color:#4a4a4a">Low: {v['counts']['low']}</span>
    </div>
    <p class="file">File: {html.escape(result['file'])}<br>Generated: {now}</p>
  </div>
  {''.join(sections)}
  <div class="caveat">{html.escape(v['caveat'])}</div>
</div></body></html>"""


def write_html(result: Dict, out_dir: str, stem: str) -> str:
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"{stem}_report.html")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(render_html(result))
    return path
