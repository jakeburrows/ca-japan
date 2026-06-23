#!/usr/bin/env python3
"""Render a consulting-style business HTML report from structured JSON."""

import argparse
import html
import json
import re
from pathlib import Path


CSS = """
    :root {
      --brand:#9b0048;
      --brand-dark:#61002d;
      --brand-soft:#f8edf3;
      --ink:#19171b;
      --muted:#66616a;
      --line:#ded9df;
      --bg:#ffffff;
      --risk:#8f5a00;
      --risk-soft:#f5ead8;
    }
    * { box-sizing:border-box; }
    body {
      margin:0;
      background:var(--bg);
      color:var(--ink);
      font-family:-apple-system,BlinkMacSystemFont,"Hiragino Sans","Yu Gothic","Noto Sans JP","Segoe UI",Arial,sans-serif;
      line-height:1.72;
    }
    main { max-width:1180px; margin:0 auto; padding:44px 34px 80px; }
    header {
      display:grid;
      grid-template-columns:1fr auto;
      gap:28px;
      align-items:start;
      border-top:8px solid var(--brand);
      border-bottom:1px solid var(--line);
      padding:26px 0 24px;
      margin-bottom:30px;
    }
    .brand-mark {
      color:var(--brand);
      font-size:30px;
      font-weight:900;
      letter-spacing:.02em;
      line-height:1;
      white-space:nowrap;
      margin-top:2px;
    }
    .meta-line { color:var(--muted); font-size:13px; letter-spacing:.02em; margin-bottom:10px; }
    h1 { font-size:34px; line-height:1.2; letter-spacing:0; margin:0 0 12px; font-weight:800; }
    .lead { max-width:860px; color:#343039; font-size:15px; margin:0; }
    h2 { font-size:22px; line-height:1.35; letter-spacing:0; margin:42px 0 14px; padding-top:14px; border-top:2px solid var(--brand); font-weight:800; }
    p { margin:0 0 14px; }
    .answer { display:grid; grid-template-columns:1.15fr .85fr; gap:0; border:1px solid var(--line); margin:22px 0 12px; }
    .answer-main { padding:22px 24px; background:#fff; border-right:1px solid var(--line); }
    .answer-side { background:var(--brand-soft); padding:22px 24px; }
    .label { display:block; color:var(--brand); font-size:12px; font-weight:800; letter-spacing:.08em; margin-bottom:8px; text-transform:uppercase; }
    .answer-main b, .answer-side b { color:var(--brand-dark); }
    .finding-grid { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); border:1px solid var(--line); margin:20px 0 8px; }
    .finding { padding:17px 16px; min-height:132px; border-right:1px solid var(--line); background:#fff; }
    .finding:last-child { border-right:0; }
    .finding .num { color:var(--brand); font-size:12px; font-weight:900; margin-bottom:10px; }
    .finding b { display:block; color:var(--ink); margin-bottom:7px; line-height:1.4; }
    .finding span { color:var(--muted); font-size:13px; }
    .chart { border:1px solid var(--line); padding:18px 20px 20px; margin:18px 0 20px; background:#fff; }
    .chart-title { font-weight:800; margin-bottom:2px; color:var(--ink); }
    .chart-subtitle { color:var(--muted); font-size:13px; margin-bottom:18px; }
    .bar-row { display:grid; grid-template-columns:150px 1fr 78px; gap:12px; align-items:center; margin:12px 0; }
    .bar-label { font-size:13px; color:var(--ink); font-weight:700; }
    .bar-track { height:16px; background:#f2eff2; border-radius:0; overflow:hidden; }
    .bar-fill { height:100%; }
    .bar-fill.brand { background:var(--brand); }
    .bar-fill.muted { background:#d8c8d0; }
    .bar-fill.risk { background:var(--risk); }
    .bar-value { font-size:13px; color:var(--muted); text-align:right; font-variant-numeric:tabular-nums; }
    table { width:100%; border-collapse:collapse; border-top:2px solid var(--brand); border-bottom:1px solid var(--line); margin:18px 0 24px; font-size:13px; background:#fff; }
    th, td { border-bottom:1px solid var(--line); padding:10px 11px; vertical-align:top; text-align:left; }
    th { color:var(--brand-dark); background:#fbf6f9; font-weight:800; white-space:nowrap; }
    tr:last-child td { border-bottom:0; }
    .text-block { max-width:980px; border-left:4px solid var(--brand); padding-left:18px; margin:18px 0 24px; }
    .point { display:grid; grid-template-columns:180px 1fr; gap:18px; border-top:1px solid var(--line); padding:16px 0; }
    .point:last-child { border-bottom:1px solid var(--line); }
    .point-title { color:var(--brand-dark); font-weight:800; }
    .callout { border:1px solid #d8bf96; border-left:6px solid var(--risk); background:var(--risk-soft); padding:15px 18px; margin:20px 0; }
    .recommendations { counter-reset:item; list-style:none; padding:0; margin:18px 0 0; border-top:1px solid var(--line); }
    .recommendations li { counter-increment:item; display:grid; grid-template-columns:42px 1fr; gap:14px; padding:16px 0; border-bottom:1px solid var(--line); }
    .recommendations li::before { content:counter(item, decimal-leading-zero); color:var(--brand); font-weight:900; font-variant-numeric:tabular-nums; }
    .recommendations b { color:var(--ink); }
    .note { color:var(--muted); font-size:13px; }
    @media (max-width:820px) {
      main { padding:28px 18px 60px; }
      header, .answer { grid-template-columns:1fr; }
      .brand-mark { font-size:24px; }
      .answer-main { border-right:0; border-bottom:1px solid var(--line); }
      h1 { font-size:28px; }
      .finding-grid { grid-template-columns:1fr; }
      .finding { border-right:0; border-bottom:1px solid var(--line); min-height:auto; }
      .finding:last-child { border-bottom:0; }
      .bar-row { grid-template-columns:1fr; gap:5px; }
      .bar-value { text-align:left; }
      .point { grid-template-columns:1fr; gap:6px; }
      table { display:block; overflow-x:auto; white-space:nowrap; }
    }
"""


def esc(value):
    return html.escape(str(value), quote=True)


def render_rich(text):
    escaped = esc(text)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escaped)


def render_bars(rows, value_key="value", label_key="label", display_key="display", risk=False):
    if not rows:
        return ""
    max_value = max(float(row.get(value_key, 0)) for row in rows) or 1
    out = []
    for row in rows:
        value = float(row.get(value_key, 0))
        width = round(value / max_value * 100, 1)
        tone = "risk" if risk and value >= 0.10 else ("muted" if risk else "brand")
        out.append(
            f'<div class="bar-row"><div class="bar-label">{esc(row.get(label_key, ""))}</div>'
            f'<div class="bar-track"><div class="bar-fill {tone}" style="width:{width}%"></div></div>'
            f'<div class="bar-value">{esc(row.get(display_key, value))}</div></div>'
        )
    return "\n".join(out)


def render_table(table):
    headers = table.get("headers", [])
    rows = table.get("rows", [])
    head = "".join(f"<th>{esc(h)}</th>" for h in headers)
    body = []
    for row in rows:
        body.append("<tr>" + "".join(f"<td>{render_rich(c)}</td>" for c in row) + "</tr>")
    return f"<table><thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table>"


def render_report(data):
    lang = data.get("language", "ja")
    answer_label = data.get("answer_label", "結論" if lang == "ja" else "Answer")
    caveat_label = data.get("caveat_label", "留意点" if lang == "ja" else "Watchout")
    html_lang = "ja" if lang == "ja" else "en"

    findings = []
    for i, finding in enumerate(data.get("findings", [])[:4], 1):
        findings.append(
            f'<div class="finding"><div class="num">{i:02d}</div>'
            f'<b>{esc(finding.get("title", ""))}</b><span>{esc(finding.get("text", ""))}</span></div>'
        )

    sections = []
    for section in data.get("sections", []):
        sections.append(f'<section><h2>{esc(section.get("title", ""))}</h2>')
        for para in section.get("paragraphs", []):
            sections.append(f"<p>{render_rich(para)}</p>")
        for point in section.get("points", []):
            sections.append(
                f'<div class="point"><div class="point-title">{esc(point.get("title", ""))}</div>'
                f'<div>{render_rich(point.get("text", ""))}</div></div>'
            )
        chart = section.get("chart")
        if chart:
            sections.append(
                f'<div class="chart"><div class="chart-title">{esc(chart.get("title", ""))}</div>'
                f'<div class="chart-subtitle">{esc(chart.get("subtitle", ""))}</div>'
                f'{render_bars(chart.get("rows", []), risk=chart.get("risk", False))}</div>'
            )
        if section.get("table"):
            sections.append(render_table(section["table"]))
        if section.get("callout"):
            sections.append(f'<div class="callout">{render_rich(section["callout"])}</div>')
        if section.get("recommendations"):
            items = "".join(f"<li><span>{render_rich(item)}</span></li>" for item in section["recommendations"])
            sections.append(f'<ol class="recommendations">{items}</ol>')
        if section.get("questions"):
            questions = "".join(f"<p>{render_rich(q)}</p>" for q in section["questions"])
            sections.append(f'<div class="text-block">{questions}</div>')
        sections.append("</section>")

    return f"""<!doctype html>
<html lang="{html_lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(data.get("title", "Business Report"))}</title>
  <style>{CSS}</style>
</head>
<body>
<main>
  <header>
    <div>
      <div class="meta-line">{esc(data.get("meta", ""))}</div>
      <h1>{esc(data.get("title", ""))}</h1>
      <p class="lead">{esc(data.get("lead", ""))}</p>
    </div>
    <div class="brand-mark">{esc(data.get("brand", ""))}</div>
  </header>
  <section>
    <div class="answer">
      <div class="answer-main"><span class="label">{esc(answer_label)}</span><p>{render_rich(data.get("answer", ""))}</p></div>
      <div class="answer-side"><span class="label">{esc(caveat_label)}</span><p>{render_rich(data.get("caveat", ""))}</p></div>
    </div>
    <div class="finding-grid">{''.join(findings)}</div>
  </section>
  {''.join(sections)}
</main>
</body>
</html>
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input_json", help="Structured report JSON")
    parser.add_argument("output_html", help="Output HTML path")
    args = parser.parse_args()
    data = json.loads(Path(args.input_json).read_text(encoding="utf-8"))
    output = Path(args.output_html)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render_report(data), encoding="utf-8")


if __name__ == "__main__":
    main()
