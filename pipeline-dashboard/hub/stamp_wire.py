#!/usr/bin/env python3
"""Advance the sales-intelligence wire on weekdays, 08:00–19:00 Asia/Tokyo.

Rebuilds hub.json from the files already on disk. A commit is written only
when a booking, a move, or the extract changed. A new hour on its own is
not a commit. This script does not open a browser.

    python3 pipeline-dashboard/hub/stamp_wire.py --commit
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

HUB_DIR = Path(__file__).resolve().parent
REPO = HUB_DIR.parents[1]
LIVE_PATH = HUB_DIR / "data" / "live.json"
HUB_PATH = HUB_DIR / "data" / "hub.json"
LIVE_REL = "pipeline-dashboard/hub/data/live.json"
HUB_REL = "pipeline-dashboard/hub/data/hub.json"
TOKYO = ZoneInfo("Asia/Tokyo")


def in_stamp_window(now: datetime) -> bool:
    """True on weekdays from 08:00 through 19:00 Asia/Tokyo, inclusive."""
    if now.tzinfo is None:
        now = now.replace(tzinfo=TOKYO)
    tokyo = now.astimezone(TOKYO)
    return tokyo.weekday() < 5 and 8 <= tokyo.hour <= 19


def _scrub_live(doc: dict) -> dict:
    cleaned = json.loads(json.dumps(doc))
    cleaned.pop("pulled_at", None)
    return cleaned


def _scrub_hub(doc: dict) -> dict:
    cleaned = json.loads(json.dumps(doc))
    wire = dict(cleaned.get("wire") or {})
    wire.pop("refreshed", None)
    wire.pop("refreshed_label", None)
    cleaned["wire"] = wire
    return cleaned


def material_live_change(before: dict, after: dict) -> bool:
    return _scrub_live(before) != _scrub_live(after)


def material_hub_change(before: dict, after: dict) -> bool:
    return _scrub_hub(before) != _scrub_hub(after)


def _git(*args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=REPO, text=True)


def _head_json(rel: str) -> dict:
    return json.loads(_git("show", f"HEAD:{rel}"))


def _stamp(now: datetime) -> str:
    tokyo = now.astimezone(TOKYO)
    return tokyo.strftime("%Y-%m-%dT%H:00:00+09:00")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Stamp the hub wire during weekday office hours.")
    parser.add_argument("--commit", action="store_true", help="Commit hub.json and live.json when something changed.")
    parser.add_argument("--now", help="ISO time. Default: current time.")
    parser.add_argument("--snapshot", type=Path, help="Overlay a box snapshot in memory. Never committed.")
    args = parser.parse_args(argv)
    sys.path.insert(0, str(HUB_DIR))
    import build_hub

    if args.now:
        sys.path.insert(0, str(HUB_DIR.parent))
        import refresh_from_snapshot as snap

        now = snap.parse_time(args.now)
        if now is None:
            raise SystemExit("--now is not an ISO timestamp")
    else:
        now = datetime.now(timezone.utc)
    if not in_stamp_window(now):
        print("Outside the weekday 08:00-19:00 JST window; no commit.")
        return 0
    if args.snapshot and args.commit:
        raise SystemExit("Refusing to commit a Salesforce snapshot. The site is public.")

    before_live = _head_json(LIVE_REL)
    before_hub = _head_json(HUB_REL)
    build_args = []
    if args.snapshot:
        build_args.extend(["--snapshot", str(args.snapshot)])
    if args.now:
        build_args.extend(["--now", args.now])
    build_hub.main(build_args)

    after_live = json.loads(LIVE_PATH.read_text(encoding="utf-8"))
    after_hub = json.loads(HUB_PATH.read_text(encoding="utf-8"))
    changed = material_live_change(before_live, after_live) or material_hub_change(before_hub, after_hub)
    if not changed:
        _git("checkout", "--", LIVE_REL, HUB_REL)
        print("Nothing changed; skip commit.")
        return 0
    if not args.commit:
        print("The feed changed. Pass --commit to record it.")
        return 0

    after_live["pulled_at"] = _stamp(now)
    LIVE_PATH.write_text(json.dumps(after_live, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    build_hub.main([])
    _git("add", "--", LIVE_REL, HUB_REL)
    label = build_hub.refreshed_label(_stamp(now))
    _git(
        "commit",
        "-m",
        f"Advance the wire stamp to {label}.\n\nA booking or a forecast move changed.",
    )
    print("Committed the wire update.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
