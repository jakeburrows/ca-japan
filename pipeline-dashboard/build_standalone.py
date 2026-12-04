#!/usr/bin/env python3
"""Write a single HTML file that opens without a server.

Inlines styles.css, app.js, and every data/*.json file, including summary.json.
Output goes to dist/ and is gitignored.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_IDS = {
    "deals.json": "data-deals",
    "booked.json": "data-booked",
    "quotas.json": "data-quotas",
    "summary.json": "data-summary",
}


def embed_json(element_id: str, payload: object) -> str:
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    # Keep a literal "</script>" in the JSON from closing the tag.
    text = text.replace("<", "\\u003c")
    return f'<script type="application/json" id="{element_id}">{text}</script>'


def build(root: Path, out: Path) -> Path:
    root = Path(root)
    out = Path(out)
    html = (root / "index.html").read_text(encoding="utf-8")
    # The published explorer is already one file. Copy it through.
    if '<link rel="stylesheet" href="styles.css">' not in html and '<script src="app.js"></script>' not in html:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
        return out
    css = (root / "styles.css").read_text(encoding="utf-8")
    js = (root / "app.js").read_text(encoding="utf-8")
    if "</style" in css.lower():
        raise SystemExit("styles.css contains a style closing tag")
    if "</script" in js.lower():
        raise SystemExit("app.js contains a script closing tag")

    data_dir = root / "data"
    blocks = []
    found = set()
    for path in sorted(data_dir.glob("*.json")):
        element_id = DATA_IDS.get(path.name, "data-" + path.stem)
        blocks.append(embed_json(element_id, json.loads(path.read_text(encoding="utf-8"))))
        found.add(path.name)
    missing = [name for name in ("deals.json", "booked.json", "quotas.json", "summary.json") if name not in found]
    if missing:
        raise SystemExit("missing " + ", ".join(missing) + " — run python3 calc.py first")

    style = "<style>\n" + css.rstrip() + "\n</style>"
    if '<link rel="stylesheet" href="styles.css">' not in html:
        raise SystemExit("index.html has no styles.css link to inline")
    html = html.replace('<link rel="stylesheet" href="styles.css">', style, 1)

    inline = "\n".join(blocks) + "\n<script>\n" + js.rstrip() + "\n</script>"
    if '<script src="app.js"></script>' not in html:
        raise SystemExit("index.html has no app.js script to inline")
    html = html.replace('<script src="app.js"></script>', inline, 1)

    if 'src="app.js"' in html or 'href="styles.css"' in html:
        raise SystemExit("standalone file still points at an external asset")

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build a standalone pipeline dashboard HTML file.")
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "dist" / "pipeline-dashboard-standalone.html",
        help="Output path. Default: dist/pipeline-dashboard-standalone.html",
    )
    args = parser.parse_args(argv)
    out = build(ROOT, args.out)
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
