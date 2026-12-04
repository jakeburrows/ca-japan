#!/usr/bin/env python3
"""Build the sales-intelligence snapshot bots and the monitor both read.

Reads ../data/summary.json (the integrated Salesforce, Gong, activity and
director-review extract) and writes data/hub.json. Pass --snapshot to
overlay the same CSV directory the pipeline refresh uses. It does not call
Gong, Snowflake or Meltwater, and it does not open a browser. Those
connectors are reported as snapshot or not_connected so a later refresh
can fill them without changing the contract.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

SCHEMA = "ca-japan.sales-intelligence.v1"
ROOT = Path(__file__).resolve().parent
SUMMARY_PATH = ROOT.parent / "data" / "summary.json"
OUT_PATH = ROOT / "data" / "hub.json"
SLACK_PATH = ROOT / "data" / "slack.json"
FINDINGS_PATH = ROOT / "data" / "findings.json"
CAJP_PATH = ROOT / "data" / "cajp.json"
SOP_PATH = ROOT / "data" / "sop_pace.json"
CALENDAR_PATH = ROOT / "data" / "calendar.json"
LIVE_PATH = ROOT / "data" / "live.json"

SHORT = {
    "Norihide Kaseda": "Norihide",
    "Younkyung Jeon": "Younkyung",
    "Yuji Sasaki": "Yuji",
    "Ayumi Mantoku": "Ayumi",
    "Gabriel Pradipta David Galvano": "Gabriel",
    "Jake Burrows": "Jake",
}

CALL_ORDER = ("Commit", "Most likely", "Upside")
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
WIRE_DAYS = 14
WIRE_KINDS = ("book", "won", "pipe", "move")
TRIAL_RE = re.compile(r"trial|トライアル", re.IGNORECASE)
TIER_RE = re.compile(r"^【[^】]*】\s*")
BRACKET_RE = re.compile(r"^\[[^\]]*\]\s*")


def short_rep(name: str | None) -> str:
    if not name:
        return ""
    if name in SHORT:
        return SHORT[name]
    return name.split()[0]


def parse_iso(value: str | None) -> date | None:
    if not value or len(value) < 10:
        return None
    try:
        return date.fromisoformat(value[:10])
    except ValueError:
        return None


def week_bounds(as_of: date) -> tuple[date, date]:
    monday = as_of - timedelta(days=as_of.weekday())
    return monday, monday + timedelta(days=6)


def month_bounds(as_of: date) -> tuple[date, date]:
    start = as_of.replace(day=1)
    if start.month == 12:
        end = date(start.year, 12, 31)
    else:
        end = date(start.year, start.month + 1, 1) - timedelta(days=1)
    return start, end


def yen(value) -> int:
    if value is None:
        return 0
    return int(round(float(value)))


def director_yen(deal: dict) -> int:
    if deal.get("director_amount_jpy") is not None:
        return yen(deal["director_amount_jpy"])
    return yen(deal.get("amount_jpy"))


def plain_account(name: str | None) -> str:
    text = TIER_RE.sub("", name or "")
    return BRACKET_RE.sub("", text).strip()


def yen_m_label(amount: int) -> str:
    shown = int(abs(amount) / 1e5 + 0.5) / 10
    sign = "−" if amount < 0 else ""
    return f"{sign}¥{shown:.1f}M"


def join_names(names: list[str]) -> str:
    if not names:
        return ""
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return f"{names[0]} and {names[1]}"
    return ", ".join(names[:-1]) + " and " + names[-1]


def quarter_end(period: str | None, as_of: date) -> date:
    if period and len(period) >= 7 and period[4:6] == "-Q":
        year = int(period[:4])
        quarter = int(period[6])
        month = quarter * 3
        if month == 12:
            return date(year, 12, 31)
        return date(year, month + 1, 1) - timedelta(days=1)
    return date(as_of.year, 12, 31)


def load_optional(path: Path, fallback: dict) -> dict:
    if not path.exists():
        return fallback
    return json.loads(path.read_text(encoding="utf-8"))


def bare_account(name: str | None) -> str:
    text = TIER_RE.sub("", name or "")
    text = BRACKET_RE.sub("", text)
    return text.casefold().strip()


def pairs(rows) -> list[dict]:
    out = []
    for row in rows or []:
        if isinstance(row, dict):
            out.append({
                "date": row.get("date"),
                "note": row.get("subject") or row.get("note") or "",
            })
        elif isinstance(row, (list, tuple)) and row:
            out.append({
                "date": row[0],
                "note": row[1] if len(row) > 1 else "",
            })
    return out


def trial_sentence(deal: dict) -> str:
    """One sentence already written on the deal. Nothing is paraphrased."""
    for field in ("next_step", "evidence", "action"):
        text = (deal.get(field) or "").strip()
        if not text or not TRIAL_RE.search(text):
            continue
        parts = re.split(r"(?<=[.。])\s+", text)
        for part in parts:
            if TRIAL_RE.search(part):
                return part.strip()
        return text
    return (deal.get("next_step") or deal.get("action") or "").strip()


def is_trial(deal: dict) -> bool:
    if "trial" in (deal.get("risks") or []):
        return True
    blob = " ".join(
        deal.get(field) or "" for field in ("next_step", "evidence", "action")
    )
    return bool(TRIAL_RE.search(blob))


def slim_deal(deal: dict) -> dict:
    return {
        "opp_name": deal.get("opp_name") or "",
        "account": deal.get("account") or "",
        "rep": deal.get("rep") or "",
        "rep_short": short_rep(deal.get("rep")),
        "amount_jpy": yen(deal.get("amount_jpy")),
        "director_amount_jpy": (
            None if deal.get("director_amount_jpy") is None
            else yen(deal["director_amount_jpy"])
        ),
        "amount_note": deal.get("amount_note") or "",
        "stage": deal.get("stage") or "",
        "close_date": deal.get("close_date"),
        "quarter": deal.get("quarter"),
        "director_call": deal.get("director_call"),
        "sf_forecast_strength": deal.get("sf_forecast_strength"),
        "next_step": deal.get("next_step") or "",
        "action": deal.get("action") or "",
        "evidence": deal.get("evidence") or "",
        "risks": list(deal.get("risks") or []),
        "flags": list(deal.get("flags") or []),
        "competitor": deal.get("competitor") or "",
        "gong_last_activity": deal.get("gong_last_activity"),
        "sf_last_activity": deal.get("sf_last_activity"),
        "gong": pairs(deal.get("gong"))[:8],
        "email": pairs(deal.get("email"))[:5],
        "unassessed": bool(deal.get("unassessed")),
        "expired": bool(deal.get("expired")),
    }


def match_deal(account: str, deals: list[dict]) -> str | None:
    needle = bare_account(account)
    if len(needle) < 4:
        return None
    hits = []
    for deal in deals:
        hay = bare_account(deal.get("account"))
        if not hay:
            continue
        if needle == hay or needle in hay or hay in needle:
            hits.append(deal["opp_name"])
    if len(hits) == 1:
        return hits[0]
    return None


def build_meetings(summary: dict, as_of: date, deals: list[dict]) -> dict:
    week_start, week_end = week_bounds(as_of)
    month_start, month_end = month_bounds(as_of)
    columns = summary["activity"]["booking_columns"]
    index = {name: pos for pos, name in enumerate(columns)}
    week, month = [], []
    for row in summary["activity"]["bookings"]:
        meeting = {
            "rep": row[index["rep"]],
            "rep_short": short_rep(row[index["rep"]]),
            "booked_date": row[index["booked_date"]],
            "meeting_date": row[index["meeting_date"]],
            "account": row[index["account"]],
            "source": row[index["source"]],
            "id": row[index["id"]],
            "deal_key": match_deal(row[index["account"]], deals),
        }
        when = parse_iso(meeting["meeting_date"])
        if when is None:
            continue
        meeting["versus_extract"] = (
            "ahead" if when > as_of else "on_extract" if when == as_of else "before_extract"
        )
        if week_start <= when <= week_end:
            week.append(meeting)
        if month_start <= when <= month_end:
            month.append(meeting)
    for meeting in week + month:
        meeting["follow_up"] = False
        meeting["prep"] = None
    week.sort(key=lambda item: (item["meeting_date"], item["rep"], item["account"]))
    month.sort(key=lambda item: (item["meeting_date"], item["rep"], item["account"]))

    def by_rep(rows: list[dict]) -> list[dict]:
        counts: dict[str, int] = {}
        for item in rows:
            counts[item["rep"]] = counts.get(item["rep"], 0) + 1
        return [
            {"rep": rep, "rep_short": short_rep(rep), "count": count}
            for rep, count in sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))
        ]

    return {
        "definition": summary["activity"]["definitions"]["meetings"],
        "week": {
            "start": week_start.isoformat(),
            "end": week_end.isoformat(),
            "count": len(week),
            "by_rep": by_rep(week),
            "meetings": week,
        },
        "month": {
            "start": month_start.isoformat(),
            "end": month_end.isoformat(),
            "count": len(month),
            "by_rep": by_rep(month),
            "meetings": month,
        },
    }


def build_director_calls(summary: dict, q4: list[dict]) -> dict:
    cross = summary["director_call_crosscheck"]
    groups = {call: [] for call in CALL_ORDER}
    for deal in q4:
        call = deal.get("director_call")
        if call not in groups:
            continue
        carried = director_yen(deal)
        groups[call].append({
            "opp_name": deal["opp_name"],
            "account": deal["account"],
            "rep": deal["rep"],
            "rep_short": short_rep(deal["rep"]),
            "amount_jpy": carried,
            "salesforce_amount_jpy": yen(deal.get("amount_jpy")),
            "stage": deal.get("stage") or "",
            "close_date": deal.get("close_date"),
            "director_call": call,
            "next_step": deal.get("next_step") or "",
            "action": deal.get("action") or "",
            "gong_last_activity": deal.get("gong_last_activity"),
            "has_gong": bool(deal.get("gong") or deal.get("gong_last_activity")),
            "risks": list(deal.get("risks") or []),
        })
    for call in groups:
        groups[call].sort(key=lambda row: (-row["amount_jpy"], row["close_date"] or "", row["account"]))

    option = yen(cross.get("gigo_option_jpy"))
    option_row = None
    if option:
        option_row = {
            "opp_name": "GENDA GiGO Entertainment Inc -",
            "account": "GENDA GiGO Entertainment Inc",
            "rep": "Younkyung Jeon",
            "rep_short": "Younkyung",
            "amount_jpy": option,
            "salesforce_amount_jpy": 0,
            "stage": "",
            "close_date": None,
            "director_call": "Upside",
            "next_step": "",
            "action": "",
            "gong_last_activity": None,
            "has_gong": False,
            "risks": [],
            "synthetic": True,
            "note": "Chinese-SNS option. Not a Salesforce record. Counted only in the director upside total.",
        }
        groups["Upside"].append(option_row)

    return {
        "basis": (
            "Director-call ladder. Commit, Most likely and Upside use the "
            "director amount where one was carried, otherwise the Salesforce amount. "
            "Expired close dates stay in their call, matching the 30 Nov ladder."
        ),
        "commit_jpy": cross["commit_jpy"],
        "expected_jpy": cross["expected_jpy"],
        "upside_jpy": cross["upside_jpy"],
        "booked_jpy": cross["booked_jpy"],
        "target_jpy": cross["target_jpy"],
        "groups": [
            {"call": "Commit", "amount_jpy": cross["commit_incremental_jpy"], "deals": groups["Commit"]},
            {"call": "Most likely", "amount_jpy": cross["likely_incremental_jpy"], "deals": groups["Most likely"]},
            {
                "call": "Upside",
                "amount_jpy": cross["upside_incremental_jpy"],
                "deals": groups["Upside"],
                "option_jpy": option,
            },
        ],
    }


def _clip(text: str, limit: int = 72) -> str:
    clean = re.sub(r"\s+", " ", text or "").strip()
    if len(clean) <= limit:
        return clean
    return clean[: limit - 1].rstrip() + "…"


def _iso_day(year: int, month: int, day: int) -> str | None:
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None


def _span(start: str | None, end: str | None) -> dict | None:
    if not start or not end:
        return None
    days = (date.fromisoformat(end) - date.fromisoformat(start)).days + 1
    if days <= 0:
        return None
    return {"start": start, "end": end, "days": days}


def _clock(text: str, day: int, month_name: str) -> str:
    found = re.search(rf"\b{day}\s+{month_name}\b.{{0,20}}?(\d{{1,2}}:\d{{2}})", text, re.IGNORECASE)
    if not found:
        return ""
    hour, minute = found.group(1).split(":")
    return f"{int(hour):02d}:{minute}"


MARK_KIND = {
    "Start": "start",
    "Kickoff": "start",
    "Offered start": "start",
    "Finish": "finish",
    "Offered finish": "finish",
    "Review": "interim",
    "Mid-trial review": "interim",
    "Final review": "final",
    "CEO approval": "decision",
}


def trial_schedule(deal: dict, year: int = 2026) -> tuple[dict | None, list[dict], int | None]:
    """Dates that are written on the deal. No start or finish is guessed."""
    text = " ".join(deal.get(field) or "" for field in ("next_step", "evidence", "action"))
    marks: list[dict] = []
    span = None
    agreed = None
    ranged = re.search(r"(\d{1,2})\s*[-–]\s*(\d{1,2})\s+Nov", text, re.IGNORECASE)
    if ranged:
        span = _span(_iso_day(year, 11, int(ranged.group(1))), _iso_day(year, 11, int(ranged.group(2))))
    slashed = re.search(r"\((\d{1,2})/(\d{1,2})\s*[-–]\s*(\d{1,2})/(\d{1,2})\)", text)
    if slashed and span is None:
        span = _span(
            _iso_day(year, int(slashed.group(1)), int(slashed.group(2))),
            _iso_day(year, int(slashed.group(3)), int(slashed.group(4))),
        )
    kick = re.search(
        r"kickoff is (\d{1,2}) Dec, with reviews on (\d{1,2}) and (\d{1,2}) Dec",
        text,
        re.IGNORECASE,
    )
    if kick:
        start = _iso_day(year, 12, int(kick.group(1)))
        review = _iso_day(year, 12, int(kick.group(2)))
        final = _iso_day(year, 12, int(kick.group(3)))
        marks.extend([
            {"date": start, "label": "Kickoff"},
            {"date": review, "label": "Review"},
            {"date": final, "label": "Final review"},
        ])
        span = span or _span(start, final)
    if span:
        if not any(mark.get("date") == span["start"] for mark in marks):
            marks.append({"date": span["start"], "label": "Start"})
        if not any(mark.get("date") == span["end"] for mark in marks):
            marks.append({"date": span["end"], "label": "Finish"})
    review = re.search(r"mid-trial review is (\d{1,2}) Nov", text, re.IGNORECASE)
    if review:
        marks.append({"date": _iso_day(year, 11, int(review.group(1))), "label": "Mid-trial review"})
    finish = re.search(r"ran to (\d{1,2}) Nov", text, re.IGNORECASE)
    if finish and span is None:
        marks.append({"date": _iso_day(year, 11, int(finish.group(1))), "label": "Finish"})
    begin = re.search(r"trial from (\d{1,2}) Nov", text, re.IGNORECASE)
    if begin:
        marks.append({"date": _iso_day(year, 11, int(begin.group(1))), "label": "Start"})
    approval = re.search(r"approval is (\d{1,2}) Dec", text, re.IGNORECASE)
    if approval:
        marks.append({"date": _iso_day(year, 12, int(approval.group(1))), "label": "CEO approval"})
    begin_dec = re.search(r"\bstart (\d{1,2}) Dec", text, re.IGNORECASE)
    if begin_dec:
        marks.append({"date": _iso_day(year, 12, int(begin_dec.group(1))), "label": "Start"})
    offered = re.search(r"(\d{1,2}) to (\d{1,2}) Dec", text, re.IGNORECASE)
    if offered:
        marks.append({"date": _iso_day(year, 12, int(offered.group(1))), "label": "Offered start"})
        marks.append({"date": _iso_day(year, 12, int(offered.group(2))), "label": "Offered finish"})
    if re.search(r"two-week trial", text, re.IGNORECASE):
        agreed = 14
    elif re.search(r"one-week trial", text, re.IGNORECASE):
        agreed = 7
    seen = set()
    clean = []
    for mark in marks:
        if not mark.get("date") or (mark["date"], mark["label"]) in seen:
            continue
        seen.add((mark["date"], mark["label"]))
        clean.append(mark)
    month_name = {9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec", 1: "Jan"}
    for mark in clean:
        mark["kind"] = MARK_KIND.get(mark["label"], "interim")
        parts = (mark.get("date") or "").split("-")
        mark["time"] = ""
        if len(parts) == 3:
            name = month_name.get(int(parts[1]), "")
            if name:
                mark["time"] = _clock(text, int(parts[2]), name)
    return span, clean, agreed


def build_trials(q4: list[dict]) -> list[dict]:
    rank = {"Commit": 0, "Most likely": 1, "Upside": 2, "Feeling lucky": 3}
    rows = []
    for deal in q4:
        if not is_trial(deal):
            continue
        span, marks, agreed_days = trial_schedule(deal)
        rows.append({
            "opp_name": deal["opp_name"],
            "account": deal["account"],
            "rep": deal["rep"],
            "rep_short": short_rep(deal["rep"]),
            "amount_jpy": director_yen(deal),
            "salesforce_amount_jpy": yen(deal.get("amount_jpy")),
            "stage": deal.get("stage") or "",
            "close_date": deal.get("close_date"),
            "director_call": deal.get("director_call"),
            "next_step": deal.get("next_step") or "",
            "note": trial_sentence(deal),
            "from_risk_tag": "trial" in (deal.get("risks") or []),
            "span": span,
            "marks": marks,
            "agreed_days": agreed_days,
        })
    rows.sort(key=lambda row: (
        rank.get(row["director_call"], 9),
        row["close_date"] or "9999",
        -row["amount_jpy"],
        row["account"],
    ))
    return rows


def build_trial_summary(q4: list[dict], trials: list[dict]) -> dict:
    known = [
        {
            "account": row["account"],
            "rep_short": row["rep_short"],
            "start": row["span"]["start"],
            "end": row["span"]["end"],
            "days": row["span"]["days"],
        }
        for row in trials if row.get("span")
    ]
    average = round(sum(row["days"] for row in known) / len(known)) if known else None
    seen = []
    for deal in q4:
        if not is_trial(deal):
            continue
        for activity in deal.get("activities") or []:
            subject = activity.get("subject") or ""
            kind = activity.get("type") or ""
            if kind not in {"Meeting", "Demo"} or not TRIAL_RE.search(subject):
                continue
            seen.append({
                "date": activity.get("date"),
                "rep_short": short_rep(deal.get("rep")),
                "account": deal.get("account") or "",
                "subject": subject,
            })
    return {
        "target_days": 5,
        "known": known,
        "average_days": average,
        "meetings_seen": seen,
        "hours": None,
        "hours_note": (
            "No trial meeting length is written on the Salesforce or Gong notes in this extract, "
            "so hours and prep time are not a number yet."
        ),
    }


def build_progression(summary: dict, q4: list[dict]) -> dict:
    order = ("Qualified", "Evaluate", "Commit")
    buckets = {
        stage: {"stage": stage, "count": 0, "amount_jpy": 0}
        for stage in order
    }
    other = {"stage": "Other open", "count": 0, "amount_jpy": 0}
    for deal in q4:
        slot = buckets.get(deal.get("stage") or "", other)
        slot["count"] += 1
        slot["amount_jpy"] += yen(deal.get("amount_jpy"))
    booked = summary["booked"]
    booked_bucket = {
        "stage": "Booked",
        "count": len(booked),
        "amount_jpy": sum(yen(line.get("amount_jpy")) for line in booked),
    }
    stages = [buckets[name] for name in order if buckets[name]["count"]]
    if other["count"]:
        stages.append(other)
    stages.append(booked_bucket)
    return {
        "definition": (
            "Open Q4 deals by Salesforce stage, plus Closed Won quota credit. "
            "Yen on open stages is the Salesforce amount. Booked is approved quota credit."
        ),
        "stages": stages,
    }


def build_reps(summary: dict, q4: list[dict]) -> list[dict]:
    by_rep: dict[str, dict] = {}
    for deal in q4:
        slot = by_rep.setdefault(deal["rep"], {"commit": 0, "likely": 0, "upside": 0})
        amount = director_yen(deal)
        call = deal.get("director_call")
        if call == "Commit":
            slot["commit"] += amount
        elif call == "Most likely":
            slot["likely"] += amount
        elif call == "Upside":
            slot["upside"] += amount
    rows = []
    for rep in summary["reps"]:
        extra = by_rep.get(rep["rep"], {"commit": 0, "likely": 0, "upside": 0})
        likely_jpy = rep["booked_jpy"] + extra["commit"] + extra["likely"]
        quota = rep["quota_jpy"] or 0
        rows.append({
            "rep": rep["rep"],
            "rep_short": short_rep(rep["rep"]),
            "quota_jpy": quota,
            "booked_jpy": rep["booked_jpy"],
            "booked_attainment": rep["booked_attainment"],
            "commit_jpy": extra["commit"],
            "most_likely_jpy": extra["likely"],
            "upside_jpy": extra["upside"],
            "likely_jpy": likely_jpy,
            "likely_attainment": (likely_jpy / quota) if quota else None,
            "open_pipeline_jpy": rep["open_pipeline_jpy"],
            "open_count": rep["open_count"],
        })
    return rows


def build_alerts(summary: dict, q4: list[dict]) -> list[dict]:
    alerts = []

    def add(severity, kind, title, detail, deal=None, amount=None):
        alerts.append({
            "severity": severity,
            "kind": kind,
            "title": title,
            "detail": detail,
            "amount_jpy": amount,
            "deal_key": None if deal is None else deal.get("opp_name"),
            "account": None if deal is None else deal.get("account"),
            "rep_short": None if deal is None else short_rep(deal.get("rep")),
        })

    for deal in q4:
        if not deal.get("expired"):
            continue
        add(
            "high",
            "expired_close",
            f"{deal['account']} close date has passed",
            f"Salesforce still closes {deal.get('close_date')}. Re-date it before the month view is used.",
            deal,
            yen(deal.get("amount_jpy")),
        )

    for deal in q4:
        director = deal.get("director_amount_jpy")
        if director is None:
            continue
        salesforce = yen(deal.get("amount_jpy"))
        carried = yen(director)
        if salesforce == carried:
            continue
        add(
            "high",
            "amount_gap",
            f"{deal['account']} amount differs",
            f"Director call carries ¥{carried:,} and Salesforce shows ¥{salesforce:,}.",
            deal,
            abs(salesforce - carried),
        )

    ladder_deals = [
        deal for deal in q4 if deal.get("director_call") in CALL_ORDER
    ]
    silent = [deal for deal in ladder_deals if not (deal.get("gong") or deal.get("gong_last_activity"))]
    if silent:
        names = ", ".join(deal["account"] for deal in silent)
        add(
            "watch",
            "no_gong",
            f"No Gong on {len(silent)} director calls",
            names,
        )

    for deal in ladder_deals:
        if "inactivity" not in (deal.get("risks") or []):
            continue
        add(
            "high",
            "inactivity",
            f"{deal['account']} has no live trail",
            deal.get("action") or "No emails, calls or contacts behind this director call.",
            deal,
            director_yen(deal),
        )

    pushed = summary.get("changes", {}).get("pushed_since_monday") or []
    for row in pushed:
        add(
            "watch",
            "pushed",
            f"{row['account']} left Q4",
            f"{short_rep(row['rep'])} moved the close from {row.get('from')} to {row.get('to')}.",
            amount=yen(row.get("amount_jpy")),
        )

    quiet = [rep for rep in summary["reps"] if not rep["booked_jpy"]]
    if quiet:
        add(
            "watch",
            "no_bookings",
            "Two sellers have no booked credit" if len(quiet) == 2 else f"{len(quiet)} sellers have no booked credit",
            "; ".join(
                f"{short_rep(rep['rep'])} ¥{yen(rep['open_pipeline_jpy']) / 1e6:.1f}M open"
                for rep in quiet
            ),
        )

    fresh = [deal for deal in q4 if deal.get("unassessed")]
    if fresh:
        total = sum(yen(deal.get("amount_jpy")) for deal in fresh)
        add(
            "watch",
            "unassessed",
            f"{len(fresh)} new Q4 deals are unassessed",
            ", ".join(deal["account"] for deal in fresh),
            amount=total,
        )

    headline = summary["headline"]
    if headline.get("in_forecast_deal_count") == 0:
        add(
            "watch",
            "spec_gate",
            "The 3-of-4 spec passes no open deal",
            (
                f"{headline.get('unknown_3of4_count')} open deals are still 3-of-4 unknown, "
                "so the spec forecast equals booked. The ladder on this board is the director call."
            ),
        )

    strength = [
        deal for deal in ladder_deals
        if "mismatch" in (deal.get("flags") or [])
    ]
    if strength:
        add(
            "watch",
            "strength_mismatch",
            f"{len(strength)} director calls disagree with Salesforce strength",
            ", ".join(
                f"{deal['account']} ({deal.get('director_call')} vs {deal.get('sf_forecast_strength')})"
                for deal in strength
            ),
        )

    rank = {"high": 0, "watch": 1}
    alerts.sort(key=lambda row: (rank.get(row["severity"], 9), -(row["amount_jpy"] or 0), row["title"]))
    # The no-Gong alert has no amount; keep the authored order stable within a severity
    # by using title as the last key. Amount-desc puts the largest money first.
    return alerts


def wire_bounds(as_of: date) -> tuple[date, date]:
    """The wire is the last 14 days of the extract, ending on as_of."""
    return as_of - timedelta(days=WIRE_DAYS - 1), as_of


def _day_label(when: date) -> str:
    return f"{when.day} {MONTHS[when.month - 1]}"


def _wire_name(account: str | None) -> str:
    plain = plain_account(account) or (account or "Account")
    inner = re.search(r"\(([^)]+)\)", plain)
    if inner and len(plain) > 22:
        plain = inner.group(1).strip() or plain
    if len(plain) > 22:
        plain = plain[:21].rstrip() + "…"
    return plain


def _ticker(when: date, kind: str, account: str | None, tail: str | None) -> str:
    label = {"book": "Book", "won": "Won", "pipe": "Pipe", "move": "Move"}[kind]
    line = f"{_day_label(when)} · {label} · {_wire_name(account)}"
    if tail:
        line = f"{line} · {tail}"
    return line


def _facts(*pairs: tuple[str, str | None]) -> list[dict]:
    return [{"label": label, "value": value} for label, value in pairs if value]


def _deal_for(account: str | None, deals: list[dict]) -> tuple[str | None, dict | None]:
    key = match_deal(account or "", deals)
    if not key:
        return None, None
    deal = next((row for row in deals if row.get("opp_name") == key), None)
    return key, deal


def build_feed(summary: dict, as_of: date, deals: list[dict]) -> list[dict]:
    """Breaking items only: a new booking, a win, new pipeline yen, or a Salesforce move.

    A meeting date is not news. A Gong note is not news. Both stay off the wire.
    """
    start, end = wire_bounds(as_of)
    items: list[dict] = []
    flagged, firsts = follow_up_index(summary)
    act = summary.get("activity") or {}
    booking_ix = _index(act.get("booking_columns") or [])
    opp_ix = _index(act.get("opp_columns") or [])

    def push(when, kind, account, detail, facts, deal_key=None, amount=None, tail=None, rep=None):
        if when is None or not (start <= when <= end):
            return
        items.append({
            "date": when.isoformat(),
            "kind": kind,
            "source": "salesforce",
            "title": account or "",
            "ticker": _ticker(when, kind, account, tail),
            "detail": _clip(detail, 220),
            "facts": facts,
            "deal_key": deal_key,
            "amount_jpy": None if amount is None else yen(amount),
            "rep": rep or "",
        })

    seen_books = set()
    for row in act.get("bookings") or []:
        booked = parse_iso(row[booking_ix["booked_date"]])
        account = row[booking_ix["account"]]
        meeting = row[booking_ix["meeting_date"]]
        key = (row[booking_ix["id"]], row[booking_ix["booked_date"]])
        if key in seen_books:
            continue
        seen_books.add(key)
        account_key = plain_account(account).lower()
        follow = (account_key, meeting or "") in flagged
        first = firsts.get(account_key)
        deal_key, deal = _deal_for(account, deals)
        source = row[booking_ix["source"]] or ""
        who = short_rep(row[booking_ix["rep"]])
        meeting_date = parse_iso(meeting)
        meeting_day = _day_label(meeting_date) if meeting_date else None
        first_date = parse_iso(first)
        if follow and first_date:
            sentence = f"{who} booked a follow-up. First meeting was {_day_label(first_date)}."
            if meeting_day:
                sentence += f" This one is {meeting_day}."
        elif meeting_day:
            sentence = f"{who} booked a first demo for {meeting_day}."
        else:
            sentence = f"{who} booked a first demo."
        if source:
            sentence += f" Source: {source}."
        facts = _facts(
            ("Rep", who),
            ("Booked", _day_label(booked) if booked else None),
            ("Meeting", meeting_day),
            ("Source", source or None),
            ("Kind", "Follow-up" if follow else "First demo"),
        )
        if deal and deal.get("next_step"):
            facts.append({"label": "Next step", "value": _clip(deal["next_step"], 140)})
        push(
            booked,
            "book",
            account,
            sentence,
            facts,
            deal_key=deal_key,
            rep=row[booking_ix["rep"]],
        )

    for line in summary.get("booked") or []:
        when = parse_iso(line.get("close_date"))
        account = line.get("account") or line.get("opp_name") or "Closed won"
        amount = yen(line.get("amount_jpy"))
        who = short_rep(line.get("rep"))
        note = (line.get("note") or "").strip()
        sentence = f"{who} closed won {yen_m_label(amount)}."
        if note:
            sentence += " " + note
        push(
            when,
            "won",
            account,
            sentence,
            _facts(
                ("Rep", who),
                ("Close", _day_label(when) if when else None),
                ("Amount", yen_m_label(amount)),
                ("Note", note or None),
            ),
            amount=amount,
            tail=yen_m_label(amount),
            rep=line.get("rep"),
        )

    seen_pipe = set()
    for row in act.get("opps") or []:
        amount = yen(row[opp_ix["jpy"]])
        if amount <= 0:
            continue
        qualified = parse_iso(row[opp_ix["qualified"]])
        created = parse_iso(row[opp_ix["created"]])
        when = qualified if qualified and start <= qualified <= end else None
        how = "qualified"
        if when is None and created and start <= created <= end:
            when = created
            how = "created"
        if when is None:
            continue
        name = row[opp_ix["name"]]
        if name in seen_pipe:
            continue
        seen_pipe.add(name)
        account = row[opp_ix["account"]]
        deal_key, deal = _deal_for(account, deals)
        who = short_rep(row[opp_ix["owner"]])
        stage = row[opp_ix["stage"]] or ""
        close = row[opp_ix["close"]] or ""
        category = row[opp_ix["category"]] or ""
        close_day = _day_label(date.fromisoformat(close)) if parse_iso(close) else ""
        sentence = (
            f"{who} {how} {plain_account(account)} at {yen_m_label(amount)}."
        )
        bits = [part for part in (stage, close_day and f"close {close_day}", category) if part]
        if bits:
            sentence += " " + ", ".join(bits) + "."
        facts = _facts(
            ("Rep", who),
            ("Amount", yen_m_label(amount)),
            ("When", _day_label(when)),
            ("Stage", stage or None),
            ("Close", close_day or None),
            ("Salesforce", category or None),
        )
        if deal and deal.get("next_step"):
            facts.append({"label": "Next step", "value": _clip(deal["next_step"], 140)})
        push(
            when,
            "pipe",
            account,
            sentence,
            facts,
            deal_key=deal_key,
            amount=amount,
            tail=yen_m_label(amount),
            rep=row[opp_ix["owner"]],
        )

    changes = summary.get("changes") or {}
    stamp = parse_iso(changes.get("since")) or as_of
    for row in changes.get("category_changes") or []:
        account = row["account"]
        deal_key, deal = _deal_for(account, deals)
        left, right = row.get("from") or "—", row.get("to") or "—"
        amount = yen(deal.get("amount_jpy")) if deal else None
        push(
            stamp,
            "move",
            account,
            f"Salesforce strength moved from {left} to {right}.",
            _facts(
                ("Rep", short_rep(row.get("rep"))),
                ("From", left),
                ("To", right),
                ("Amount", yen_m_label(amount) if amount else None),
                ("Close", _day_label(date.fromisoformat(deal["close_date"])) if deal and parse_iso(deal.get("close_date")) else None),
            ),
            deal_key=deal_key,
            amount=amount,
            tail=f"{left} → {right}",
            rep=row.get("rep"),
        )
    for row in changes.get("director_call_changes") or []:
        account = row["account"]
        deal_key, deal = _deal_for(account, deals)
        left, right = row.get("from") or "—", row.get("to") or "—"
        amount = yen(deal.get("amount_jpy")) if deal else None
        push(
            stamp,
            "move",
            account,
            f"Director call moved from {left} to {right}.",
            _facts(
                ("Rep", short_rep(row.get("rep"))),
                ("From", left),
                ("To", right),
                ("Amount", yen_m_label(amount) if amount else None),
            ),
            deal_key=deal_key,
            amount=amount,
            tail=f"{left} → {right}",
            rep=row.get("rep"),
        )
    for row in changes.get("resized") or []:
        account = row["account"]
        deal_key, _deal = _deal_for(account, deals)
        left, right = yen(row.get("from_jpy")), yen(row.get("to_jpy"))
        push(
            stamp,
            "move",
            account,
            f"Amount moved from {yen_m_label(left)} to {yen_m_label(right)}.",
            _facts(
                ("Rep", short_rep(row.get("rep"))),
                ("From", yen_m_label(left)),
                ("To", yen_m_label(right)),
            ),
            deal_key=deal_key,
            amount=right,
            tail=f"{yen_m_label(left)} → {yen_m_label(right)}",
            rep=row.get("rep"),
        )
    for row in changes.get("pushed_since_monday") or []:
        account = row["account"]
        deal_key, _deal = _deal_for(account, deals)
        left, right = row.get("from") or "", row.get("to") or ""
        amount = yen(row.get("amount_jpy"))
        push(
            stamp,
            "move",
            account,
            (
                f"Close date moved from {left} to {right}. "
                f"{yen_m_label(amount)} left the quarter it was in."
            ),
            _facts(
                ("Rep", short_rep(row.get("rep"))),
                ("From", left or None),
                ("To", right or None),
                ("Amount", yen_m_label(amount)),
            ),
            deal_key=deal_key,
            amount=amount,
            tail="Pushed",
            rep=row.get("rep"),
        )

    rank = {"won": 0, "pipe": 1, "move": 2, "book": 3}
    deduped = []
    seen = set()
    ordered = sorted(
        items,
        key=lambda row: (
            row["date"],
            -rank.get(row["kind"], 9),
            row.get("amount_jpy") or 0,
            row["title"],
        ),
        reverse=True,
    )
    for row in ordered:
        key = (row["date"], row["kind"], bare_account(row["title"]), row["ticker"])
        if key in seen:
            continue
        seen.add(key)
        deduped.append(row)
    return deduped[:36]


def refreshed_label(stamp: str | None) -> str:
    if not stamp or len(stamp) < 10:
        return ""
    when = parse_iso(stamp)
    if when is None:
        return ""
    label = f"{when.day} {MONTHS[when.month - 1]}"
    if len(stamp) >= 16 and stamp[10] == "T":
        label += f" {stamp[11:16]} JST"
    return label


def apply_live(feed: list[dict], deals: list[dict]) -> tuple[list[dict], dict]:
    """Booking alerts and forecast moves pulled on the hourly pass.

    A row already on the Salesforce wire is left as it is. Nothing is invented:
    an empty live file adds nothing.
    """
    live = load_optional(LIVE_PATH, {})
    known_books = {bare_account(row["title"]) for row in feed if row["kind"] == "book"}
    extra = []
    for row in live.get("bookings") or []:
        account = row.get("account") or ""
        if not account or bare_account(account) in known_books:
            continue
        when = parse_iso(row.get("date"))
        if when is None:
            continue
        meeting = parse_iso(row.get("meeting_date"))
        meeting_day = _day_label(meeting) if meeting else None
        who = short_rep(row.get("rep"))
        deal_key, deal = _deal_for(account, deals)
        source = row.get("source") or "#ca-jp"
        sentence = f"{who} booked a first demo"
        if meeting_day:
            sentence += f" for {meeting_day}"
        sentence += f". Posted in {source}."
        facts = _facts(
            ("Rep", who),
            ("Booked", _day_label(when)),
            ("Meeting", meeting_day),
            ("Source", source),
            ("Contact", row.get("contact")),
        )
        if deal and deal.get("next_step"):
            facts.append({"label": "Next step", "value": _clip(deal["next_step"], 140)})
        extra.append({
            "date": when.isoformat(),
            "kind": "book",
            "source": "slack",
            "title": account,
            "ticker": _ticker(when, "book", account, None),
            "detail": _clip(sentence, 220),
            "facts": facts,
            "deal_key": deal_key,
            "amount_jpy": None,
            "rep": row.get("rep") or "",
        })
        known_books.add(bare_account(account))
    for row in live.get("moves") or []:
        account = row.get("account") or ""
        when = parse_iso(row.get("date"))
        if not account or when is None:
            continue
        deal_key, _deal = _deal_for(account, deals)
        shift = row.get("shift") or "Move"
        extra.append({
            "date": when.isoformat(),
            "kind": "move",
            "source": "slack",
            "title": account,
            "ticker": _ticker(when, "move", account, shift),
            "detail": _clip(row.get("detail") or shift, 220),
            "facts": row.get("facts") or _facts(("Rep", short_rep(row.get("rep"))), ("Change", shift)),
            "deal_key": deal_key,
            "amount_jpy": None if row.get("amount_jpy") is None else yen(row.get("amount_jpy")),
            "rep": row.get("rep") or "",
        })
    if not extra:
        return feed, live
    rank = {"won": 0, "pipe": 1, "move": 2, "book": 3}
    ordered = sorted(
        extra + feed,
        key=lambda row: (
            row["date"],
            -rank.get(row["kind"], 9),
            row.get("amount_jpy") or 0,
            row["title"],
        ),
        reverse=True,
    )
    return ordered[:36], live


def build_connectors(summary: dict, meetings: dict, gong_deals: int, silent_key_calls: int) -> list[dict]:
    return [
        {
            "id": "salesforce",
            "label": "Salesforce",
            "state": "snapshot",
            "detail": f"{summary['headline']['open_pipeline_count']} open Q4 deals",
        },
        {
            "id": "gong",
            "label": "Gong",
            "state": "snapshot",
            "detail": f"{gong_deals} notes · {silent_key_calls} calls with none",
        },
        {
            "id": "first_demos",
            "label": "First demos",
            "state": "snapshot",
            "detail": (
                f"{meetings['week']['count']} this week · "
                f"{meetings['month']['count']} this month"
            ),
        },
        {
            "id": "director_review",
            "label": "Director review",
            "state": "snapshot",
            "detail": "Commit, most likely and upside",
        },
        {
            "id": "meltwater_listening",
            "label": "Meltwater listening",
            "state": "not_connected",
            "detail": "Not connected. When it lands, listen only on the director-call accounts.",
        },
    ]


def _index(columns: list) -> dict:
    return {name: pos for pos, name in enumerate(columns)}


def _in_window(iso: str | None, start: date, end: date) -> bool:
    when = parse_iso(iso)
    return when is not None and start <= when <= end


def _week_start(iso: str) -> date | None:
    when = parse_iso(iso)
    if when is None:
        return None
    return when - timedelta(days=when.weekday())


def build_activity(summary: dict, as_of: date) -> dict:
    """Week and month activity from the same Snowflake models as the activity board.

    Meetings booked are counted on the day the meeting was booked, inbound excluded.
    SQLs are opportunities with a qualified date in the period.
    Pipeline is Salesforce ACV in yen for opportunities created in the period.
    """
    act = summary.get("activity") or {}
    booking_ix = _index(act.get("booking_columns") or [])
    opp_ix = _index(act.get("opp_columns") or [])
    meetings = []
    for row in act.get("bookings") or []:
        meetings.append({
            "rep": row[booking_ix["rep"]],
            "rep_short": short_rep(row[booking_ix["rep"]]),
            "booked_date": row[booking_ix["booked_date"]],
            "meeting_date": row[booking_ix["meeting_date"]],
            "account": row[booking_ix["account"]],
            "source": row[booking_ix["source"]],
            "inbound": row[booking_ix["source"]] == "Inbound",
            "follow_up": False,
        })
    first_seen: dict[str, str] = {}
    for meeting in meetings:
        key = plain_account(meeting["account"]).lower()
        when = meeting["meeting_date"] or ""
        if when and (key not in first_seen or when < first_seen[key]):
            first_seen[key] = when
    for meeting in meetings:
        key = plain_account(meeting["account"]).lower()
        when = meeting["meeting_date"] or ""
        meeting["follow_up"] = bool(when and first_seen.get(key) and when > first_seen[key])
    opportunities = []
    for row in act.get("opps") or []:
        opportunities.append({
            "name": row[opp_ix["name"]],
            "account": row[opp_ix["account"]],
            "rep": row[opp_ix["owner"]],
            "rep_short": short_rep(row[opp_ix["owner"]]),
            "created": row[opp_ix["created"]],
            "qualified": row[opp_ix["qualified"]] or None,
            "stage": row[opp_ix["stage"]] or "",
            "pipeline_jpy": yen(row[opp_ix["jpy"]]),
        })

    def tally(start: date, end: date) -> dict:
        by_rep: dict[str, dict] = {}

        def slot(rep: str) -> dict:
            return by_rep.setdefault(rep, {
                "rep": rep,
                "rep_short": short_rep(rep),
                "meetings_booked": 0,
                "sqls": 0,
                "pipeline_jpy": 0,
            })

        booked = sqls = pipe = 0
        for meeting in meetings:
            if meeting["inbound"] or not _in_window(meeting["booked_date"], start, end):
                continue
            booked += 1
            slot(meeting["rep"])["meetings_booked"] += 1
        for opp in opportunities:
            if _in_window(opp["qualified"], start, end):
                sqls += 1
                slot(opp["rep"])["sqls"] += 1
            if _in_window(opp["created"], start, end):
                pipe += opp["pipeline_jpy"]
                slot(opp["rep"])["pipeline_jpy"] += opp["pipeline_jpy"]
        order = [rep["rep"] for rep in summary.get("reps") or []]
        rows = [by_rep[name] for name in order if name in by_rep]
        rows.extend(row for name, row in sorted(by_rep.items()) if name not in order)
        return {
            "start": start.isoformat(),
            "end": end.isoformat(),
            "meetings_booked": booked,
            "sqls": sqls,
            "pipeline_jpy": pipe,
            "by_rep": rows,
        }

    week_start, week_end = week_bounds(as_of)
    month_start, month_end = month_bounds(as_of)
    weeks = []
    cursor = week_start
    for _ in range(8):
        item = tally(cursor, cursor + timedelta(days=6))
        item["current"] = cursor == week_start
        weeks.append(item)
        cursor -= timedelta(days=7)
    months = []
    cursor_month = month_start
    window_start = parse_iso((act.get("window") or [None])[0]) or date(as_of.year, as_of.month, 1)
    while cursor_month >= date(window_start.year, window_start.month, 1):
        item = tally(*month_bounds(cursor_month))
        item["current"] = cursor_month == month_start
        months.append(item)
        cursor_month = (cursor_month.replace(day=1) - timedelta(days=1)).replace(day=1)

    return {
        "basis": {
            "meetings_booked": "First demos counted on the day they were booked. Inbound is excluded.",
            "sqls": "Opportunities with a qualified date in the period.",
            "pipeline": "Salesforce ACV in yen for opportunities created in the period, any stage.",
        },
        "week": tally(week_start, week_end) | {"current": True},
        "month": tally(month_start, month_end) | {"current": True},
        "window": {
            "from": (act.get("window") or [None, None])[0],
            "to": (act.get("window") or [None, None])[1] if len(act.get("window") or []) > 1 else None,
        },
        "weeks": weeks,
        "months": months,
        "meetings": meetings,
        "opportunities": opportunities,
    }


def build_silence(summary: dict, q4: list[dict]) -> list[dict]:
    """One row per quiet deal, ranked by yen. Hygiene stays out of this list."""
    rows: dict[str, dict] = {}
    rank = {"expired_close": 0, "inactivity": 1, "no_gong": 2}

    def consider(key, kind, title, detail, amount, deal, severity):
        current = rows.get(key)
        if current is not None and rank.get(current["kind"], 9) <= rank.get(kind, 9):
            return
        rows[key] = {
            "severity": severity,
            "kind": kind,
            "title": title,
            "detail": detail,
            "amount_jpy": amount,
            "deal_key": None if deal is None else deal.get("opp_name"),
            "account": None if deal is None else deal.get("account"),
            "rep_short": None if deal is None else short_rep(deal.get("rep")),
        }

    for deal in q4:
        if not deal.get("expired"):
            continue
        consider(
            deal["opp_name"],
            "expired_close",
            f"{plain_account(deal['account'])} close date has passed",
            f"Salesforce still closes {deal.get('close_date')}. Re-date it before the month view is used.",
            yen(deal.get("amount_jpy")),
            deal,
            "high",
        )

    ladder = [deal for deal in q4 if deal.get("director_call") in CALL_ORDER]
    for deal in ladder:
        amount = director_yen(deal)
        if "inactivity" in (deal.get("risks") or []):
            consider(
                deal["opp_name"],
                "inactivity",
                f"{plain_account(deal['account'])} has no live trail",
                deal.get("action") or "No emails, calls or contacts behind this director call.",
                amount,
                deal,
                "high",
            )
        elif not (deal.get("gong") or deal.get("gong_last_activity")):
            consider(
                deal["opp_name"],
                "no_gong",
                f"No Gong on {plain_account(deal['account'])}",
                f"{short_rep(deal.get('rep'))} · {deal.get('director_call')} · no call note on a director call.",
                amount,
                deal,
                "high" if amount >= 5_000_000 else "watch",
            )

    for row in summary.get("changes", {}).get("pushed_since_monday") or []:
        amount = yen(row.get("amount_jpy"))
        consider(
            f"pushed:{row.get('account')}",
            "pushed",
            f"{plain_account(row.get('account'))} left Q4",
            f"{short_rep(row.get('rep'))} moved the close from {row.get('from')} to {row.get('to')}.",
            amount,
            None,
            "watch",
        )

    fresh = [deal for deal in q4 if deal.get("unassessed")]
    if fresh:
        total = sum(yen(deal.get("amount_jpy")) for deal in fresh)
        consider(
            "unassessed",
            "unassessed",
            f"{len(fresh)} new Q4 deals are unassessed",
            ", ".join(plain_account(deal["account"]) for deal in fresh),
            total,
            None,
            "high" if total >= 5_000_000 else "watch",
        )

    ordered = list(rows.values())
    ordered.sort(key=lambda row: (-(row["amount_jpy"] or 0), row["title"]))
    return ordered


def build_hygiene(alerts: list[dict]) -> list[dict]:
    keep = {"amount_gap", "spec_gate", "strength_mismatch", "no_bookings"}
    return [row for row in alerts if row["kind"] in keep]


def build_pace(summary: dict, activity: dict) -> dict:
    """Pace over the last four complete weeks. The current week is still open."""
    trailing = [row for row in activity["weeks"] if not row["current"]][:4]
    meetings = sum(row["meetings_booked"] for row in trailing)
    sqls = sum(row["sqls"] for row in trailing)
    pipeline = sum(row["pipeline_jpy"] for row in trailing)
    weeks = len(trailing) or 1
    booked_by_rep: dict[str, int] = {}
    for row in trailing:
        for rep in row["by_rep"]:
            booked_by_rep[rep["rep"]] = booked_by_rep.get(rep["rep"], 0) + rep["meetings_booked"]
    quiet = [
        {"rep": rep["rep"], "rep_short": short_rep(rep["rep"])}
        for rep in summary["reps"]
        if booked_by_rep.get(rep["rep"], 0) == 0
    ]
    pushed_rows = summary.get("changes", {}).get("pushed_since_monday") or []
    pushed = sum(yen(row.get("amount_jpy")) for row in pushed_rows)
    per_meet = meetings / weeks
    per_sql = sqls / weeks
    per_pipe = pipeline / weeks
    if quiet:
        quiet_text = "No meeting booked in those weeks: " + join_names(
            [row["rep_short"] for row in quiet]
        ) + "."
    else:
        quiet_text = "Every seller booked at least one meeting in those four weeks."
    replacing = "Creation is covering what slipped." if per_pipe >= pushed else (
        "Creation is not covering what slipped."
    )
    sentence = (
        f"The last four full weeks averaged {per_meet:.1f} meetings booked, "
        f"{per_sql:.1f} SQLs and {yen_m_label(round(per_pipe))} created a week. "
        f"{yen_m_label(pushed)} left the quarter since Monday. {replacing} "
        f"{quiet_text} This week in the extract only runs through Monday, so do not read it as a stop."
    )
    return {
        "definition": (
            "Trailing four complete weeks, ending the Sunday before the extract week. "
            "Meetings booked exclude inbound. The open week is not in the average."
        ),
        "weeks": [
            {
                "start": row["start"],
                "end": row["end"],
                "meetings_booked": row["meetings_booked"],
                "sqls": row["sqls"],
                "pipeline_jpy": row["pipeline_jpy"],
            }
            for row in trailing
        ],
        "meetings_booked": meetings,
        "sqls": sqls,
        "pipeline_jpy": pipeline,
        "pushed_jpy": pushed,
        "pushed_count": len(pushed_rows),
        "quiet_reps": quiet,
        "sentence": sentence,
    }


def attach_slack(meetings: dict, payload: dict) -> None:
    notes = payload.get("notes") or []

    def matched(account: str) -> list[dict]:
        hay = (account or "").lower()
        hits = []
        for note in notes:
            if not any(token.lower() in hay for token in note.get("match") or []):
                continue
            hits.append({
                "tag": note.get("tag") or "",
                "related": bool(note.get("related")),
                "board": note.get("board") or "",
                "headline": note.get("headline") or "",
                "ask": note.get("ask") or "",
                "items": [
                    {
                        "date": item.get("date"),
                        "channel": item.get("channel") or "",
                        "text": item.get("text") or "",
                        "url": item.get("url") or None,
                    }
                    for item in note.get("items") or []
                ],
            })
        return hits

    for bucket in ("week", "month"):
        for meeting in meetings[bucket]["meetings"]:
            meeting["slack"] = matched(meeting["account"])


def build_moves(q4: list[dict]) -> list[dict]:
    """The actions that change expected, taken from the deal record."""
    specs = [
        (
            "MSD K.K.",
            "add",
            "Norihide confirms the trial start and the lecture meeting this week. "
            "Without that evidence this stays upside, and expected does not move.",
        ),
        (
            "CARTA ZERO",
            "add",
            "Ayumi gets a written December decision and re-dates the close, or this comes out. "
            "Salesforce still closes 30 Nov, so the yen is not in the quarter until she says it is.",
        ),
        (
            "プロゴルフ",
            "add",
            "Norihide qualifies it and puts a director call on it. "
            "It closes 25 Dec and is still unassessed, so it cannot be used against the gap.",
        ),
        (
            "Hoshino",
            "hold",
            "CEO approval is 8 Dec and the close is 11 Dec. "
            "If that approval does not happen, this most-likely yen leaves expected.",
        ),
        (
            "BYD",
            "hold",
            "There is no Gong, and the next step says CEO and procurement approval may slip into next year. "
            "Get a decision date this week, or take it out of most likely.",
        ),
    ]
    moves = []
    for needle, kind, step in specs:
        deal = next(
            (row for row in q4 if needle.lower() in (row.get("account") or "").lower()),
            None,
        )
        if deal is None:
            continue
        amount = yen(deal.get("amount_jpy")) if kind == "add" and deal.get("expired") else director_yen(deal)
        if needle == "プロゴルフ":
            amount = yen(deal.get("amount_jpy"))
        moves.append({
            "kind": kind,
            "account": deal["account"],
            "deal_key": deal["opp_name"],
            "amount_jpy": amount,
            "rep_short": short_rep(deal.get("rep")),
            "close_date": deal.get("close_date"),
            "step": step,
        })
    return moves


def build_sop(summary: dict) -> dict:
    payload = load_optional(SOP_PATH, {"reps": [], "metrics": []})
    rows = []
    for rep in payload.get("reps") or []:
        metrics = {}
        for metric in payload.get("metrics") or []:
            done = int(rep.get(metric["id"]) or 0)
            pace = metric.get("pace") or 0
            metrics[metric["id"]] = {
                "done": done,
                "pace": pace,
                "goal": metric.get("goal"),
                "pct": (done / pace) if pace else None,
            }
        rows.append({
            "rep": rep["rep"],
            "rep_short": short_rep(rep["rep"]),
            "metrics": metrics,
        })
    known = {row["rep"] for row in rows}
    return {
        "as_of": payload.get("as_of"),
        "source": payload.get("source") or "",
        "elapsed_workdays": payload.get("elapsed_workdays"),
        "workdays": payload.get("workdays"),
        "metrics": payload.get("metrics") or [],
        "reps": rows,
        "not_on_sheet": [
            short_rep(rep["rep"]) for rep in summary.get("reps") or [] if rep["rep"] not in known
        ],
    }


def _cajp_public(note: dict) -> dict:
    return {
        "account": note.get("account") or "",
        "rep": note.get("rep") or "",
        "rep_short": short_rep(note.get("rep")),
        "meeting_date": note.get("meeting_date"),
        "industry": note.get("industry") or "",
        "origin": note.get("origin") or "",
        "contact": note.get("contact") or "",
        "use_cases": list(note.get("use_cases") or []),
        "note": note.get("note") or "",
        "demo_url": note.get("demo_url") or None,
        "demo_label": note.get("demo_label") or "",
        "demo": list(note.get("demo") or []),
        "questions": list(note.get("questions") or []),
    }


def _match_cajp(account: str, notes: list[dict]) -> dict | None:
    hay = (account or "").lower()
    for note in notes:
        if any(token.lower() in hay for token in note.get("match") or []):
            return _cajp_public(note)
    return None


def attach_cajp(meetings: dict, as_of: date) -> None:
    payload = load_optional(CAJP_PATH, {"briefs": []})
    notes = payload.get("briefs") or []
    week_start, week_end = week_bounds(as_of)
    month_start, month_end = month_bounds(as_of)
    seen = set()
    for bucket in ("week", "month"):
        for meeting in meetings[bucket]["meetings"]:
            meeting["cajp"] = _match_cajp(meeting["account"], notes)
            seen.add(meeting["account"].lower())

    def blank(note: dict, when: date) -> dict:
        return {
            "rep": note.get("rep") or "",
            "rep_short": short_rep(note.get("rep")),
            "booked_date": None,
            "meeting_date": when.isoformat(),
            "account": note.get("account") or "",
            "source": note.get("origin") or "ca-jp",
            "id": None,
            "deal_key": None,
            "versus_extract": (
                "ahead" if when > as_of else "on_extract" if when == as_of else "before_extract"
            ),
            "slack": [],
            "cajp": _cajp_public(note),
            "from_cajp": True,
        }

    for note in notes:
        account = (note.get("account") or "")
        if account.lower() in seen:
            continue
        when = parse_iso(note.get("meeting_date"))
        if when is None:
            continue
        if week_start <= when <= week_end:
            meetings["week"]["meetings"].append(blank(note, when))
        if month_start <= when <= month_end:
            meetings["month"]["meetings"].append(blank(note, when))
        seen.add(account.lower())
    for bucket in ("week", "month"):
        meetings[bucket]["meetings"].sort(
            key=lambda item: (item["meeting_date"] or "", item["rep"], item["account"])
        )
        meetings[bucket]["count"] = len(meetings[bucket]["meetings"])


def build_brief(summary: dict, as_of: date, calls: dict, meetings: dict, silence: list[dict]) -> dict:
    cross = summary["director_call_crosscheck"]
    end = quarter_end(summary.get("period"), as_of)
    days_left = max(0, (end - as_of).days)
    expected = cross["expected_jpy"]
    target = cross["target_jpy"]
    gap = target - expected
    upside_incremental = cross["upside_jpy"] - expected
    holds = []
    for group in calls["groups"]:
        if group["call"] not in ("Commit", "Most likely"):
            continue
        for deal in group["deals"]:
            if deal.get("synthetic"):
                continue
            holds.append(deal)
    holds.sort(key=lambda row: -row["amount_jpy"])
    sentence = (
        f"Closing the {yen_m_label(gap)} gap needs yen that is not on the ladder. "
        f"Upside in total is only {yen_m_label(upside_incremental)}."
    )
    unknown = summary["headline"].get("unknown_3of4_count")
    aside = (
        f"{days_left} days left. "
        f"The 3-of-4 spec is still {yen_m_label(summary['headline']['booked_jpy'])} "
        f"because {unknown} open deals are blank."
    )
    return {
        "as_of": as_of.isoformat(),
        "quarter_end": end.isoformat(),
        "days_left": days_left,
        "expected_jpy": expected,
        "target_jpy": target,
        "gap_jpy": gap,
        "upside_incremental_jpy": upside_incremental,
        "holds": [
            {
                "account": row["account"],
                "amount_jpy": row["amount_jpy"],
                "director_call": row["director_call"],
                "deal_key": row["opp_name"],
            }
            for row in holds[:3]
        ],
        "sentence": sentence,
        "aside": aside,
        "moves": build_moves(summary["q4_deals"]),
    }


def load_findings() -> list[dict]:
    payload = load_optional(FINDINGS_PATH, {"findings": []})
    rows = []
    for row in payload.get("findings") or []:
        if not row.get("text") or not row.get("at"):
            continue
        rows.append({
            "at": row.get("at"),
            "source": row.get("source") or "bot",
            "account": row.get("account") or "",
            "deal_key": row.get("deal_key") or None,
            "text": row["text"],
            "url": row.get("url") or None,
        })
    rows.sort(key=lambda item: item["at"], reverse=True)
    return rows


def follow_up_index(summary: dict) -> tuple[set[tuple[str, str]], dict[str, str]]:
    columns = summary["activity"]["booking_columns"]
    index = {name: pos for pos, name in enumerate(columns)}
    dates: dict[str, list[str]] = {}
    for row in summary["activity"]["bookings"]:
        key = plain_account(row[index["account"]]).lower()
        when = row[index["meeting_date"]] or ""
        if when:
            dates.setdefault(key, []).append(when)
    flagged: set[tuple[str, str]] = set()
    firsts: dict[str, str] = {}
    for key, values in dates.items():
        ordered = sorted(set(values))
        firsts[key] = ordered[0]
        for extra in ordered[1:]:
            flagged.add((key, extra))
    return flagged, firsts


def prep_from(deal: dict | None, meeting: dict, first_date: str | None) -> dict:
    emails = [row for row in (deal.get("email") if deal else []) or [] if row.get("note")]
    gongs = [row for row in (deal.get("gong") if deal else []) or [] if row.get("note")]
    lines = [
        f"Second meeting. First was {first_date}." if first_date else "Second meeting for this account."
    ]
    if emails:
        latest = emails[-1]
        lines.append(f"{latest.get('date') or ''}: {latest['note']}".strip())
    if gongs:
        latest = gongs[-1]
        lines.append(f"Gong {latest.get('date') or ''}: {latest['note']}".strip())
    for note in meeting.get("slack") or []:
        if note.get("headline"):
            lines.append(note["headline"])
    discuss = []
    if deal and deal.get("next_step"):
        discuss.append(deal["next_step"])
    questions = []
    for note in meeting.get("slack") or []:
        if note.get("ask"):
            questions.append(note["ask"])
    if not emails and not gongs:
        questions.append("No email thread is on this record. What was agreed on the first meeting?")
    return {
        "source": "Notes already on the deal and the Slack snapshot. The live Gong inbox was not opened.",
        "brief": " ".join(part for part in lines if part),
        "discuss": discuss,
        "questions": questions,
    }


def attach_prep(summary: dict, meetings: dict, deals: dict) -> None:
    flagged, firsts = follow_up_index(summary)
    for bucket in ("week", "month"):
        for meeting in meetings[bucket]["meetings"]:
            if meeting.get("from_cajp"):
                meeting["follow_up"] = False
                meeting["prep"] = None
                continue
            key = plain_account(meeting["account"]).lower()
            meeting["follow_up"] = (key, meeting.get("meeting_date") or "") in flagged
            if not meeting["follow_up"]:
                meeting["prep"] = None
                continue
            deal = deals.get(meeting.get("deal_key") or "")
            meeting["prep"] = prep_from(deal, meeting, firsts.get(key))


def build_changes(summary: dict, deals: list[dict]) -> dict:
    payload = summary.get("changes") or {}
    rows = []
    for row in payload.get("category_changes") or []:
        rows.append({
            "kind": "strength",
            "account": row.get("account") or "",
            "rep_short": short_rep(row.get("rep")),
            "amount_jpy": None,
            "text": f"{row.get('from') or ''} → {row.get('to') or ''}",
            "deal_key": match_deal(row.get("account") or "", deals),
        })
    for row in payload.get("pushed_since_monday") or []:
        rows.append({
            "kind": "pushed",
            "account": row.get("account") or "",
            "rep_short": short_rep(row.get("rep")),
            "amount_jpy": yen(row.get("amount_jpy")),
            "text": f"{row.get('from') or ''} → {row.get('to') or ''}",
            "deal_key": match_deal(row.get("account") or "", deals),
        })
    return {"since": payload.get("since"), "rows": rows}


def build_calendar() -> dict:
    payload = load_optional(CALENDAR_PATH, {"events": []})
    events = []
    for row in payload.get("events") or []:
        if not row.get("date") or not row.get("title"):
            continue
        events.append({
            "date": row["date"],
            "start": row.get("start") or "",
            "end": row.get("end") or "",
            "title": row["title"],
            "rep": row.get("rep") or "",
            "rep_short": short_rep(row.get("rep")),
            "match": row.get("match") or "",
            "kind": row.get("kind") or "meeting",
            "on_jake": bool(row.get("on_jake")),
        })
    return {"source": payload.get("source") or "", "events": events}


def build_register(q4: list[dict]) -> list[dict]:
    rows = []
    for deal in q4:
        close = deal.get("close_date") or ""
        rows.append({
            "opp_name": deal.get("opp_name") or "",
            "account": deal.get("account") or "",
            "rep": deal.get("rep") or "",
            "rep_short": short_rep(deal.get("rep")),
            "amount_jpy": yen(deal.get("amount_jpy")),
            "close_date": close or None,
            "month": close[:7],
            "director_call": deal.get("director_call") or "",
            "category": deal.get("sf_forecast_strength") or "",
            "stage": deal.get("stage") or "",
            "score": deal.get("score"),
            "probability": deal.get("director_p"),
            "risks": list(deal.get("risks") or []),
            "last_activity": deal.get("sf_last_activity") or deal.get("gong_last_activity"),
            "changed": bool(deal.get("changed_since_monday")),
            "unassessed": bool(deal.get("unassessed")),
            "expired": bool(deal.get("expired")),
        })
    rows.sort(key=lambda row: (-row["amount_jpy"], row["account"]))
    return rows


def build_q1_outlook(summary: dict) -> dict:
    payload = summary.get("q1") or {}
    deals = list(payload.get("deals") or [])
    strong = [deal for deal in deals if deal.get("sf_forecast_strength") in {"Strong", "Commit"}]
    strong_by_rep: dict[str, int] = {}
    for deal in strong:
        name = deal.get("rep") or ""
        strong_by_rep[name] = strong_by_rep.get(name, 0) + yen(deal.get("amount_jpy"))
    target = summary["director_call_crosscheck"]["target_jpy"]
    pushed_rows = (summary.get("changes") or {}).get("pushed_since_monday") or []
    reps = []
    for row in payload.get("by_rep") or []:
        quota = yen(row.get("quota_jpy"))
        pipe = yen(row.get("pipeline_jpy"))
        reps.append({
            "rep": row.get("rep") or "",
            "rep_short": short_rep(row.get("rep")),
            "quota_jpy": quota,
            "pipeline_jpy": pipe,
            "deal_count": row.get("deal_count") or 0,
            "strong_jpy": strong_by_rep.get(row.get("rep") or "", 0),
            "pushed_jpy": yen(row.get("pushed_from_q4_jpy")),
            "coverage": (pipe / quota) if quota else None,
        })
    listed = []
    for deal in sorted(deals, key=lambda item: -yen(item.get("amount_jpy"))):
        listed.append({
            "opp_name": deal.get("opp_name") or "",
            "account": deal.get("account") or "",
            "rep_short": short_rep(deal.get("rep")),
            "amount_jpy": yen(deal.get("amount_jpy")),
            "close_date": deal.get("close_date"),
            "category": deal.get("sf_forecast_strength") or "",
            "stage": deal.get("stage") or "",
            "next_step": deal.get("next_step") or "",
            "pushed_from_q4": bool(deal.get("pushed_from_q4")),
        })
    return {
        "pipeline_jpy": yen(payload.get("pipeline_jpy")),
        "deal_count": payload.get("deal_count") if payload.get("deal_count") is not None else len(deals),
        "coverage": payload.get("coverage_vs_q4_target"),
        "coverage_note": payload.get("coverage_note") or "",
        "target_jpy": target,
        "strong_jpy": sum(yen(deal.get("amount_jpy")) for deal in strong),
        "strong_count": len(strong),
        "pushed_jpy": yen(payload.get("pushed_from_q4_jpy")),
        "pushed_count": payload.get("pushed_from_q4_count") or 0,
        "since_monday_jpy": sum(yen(row.get("amount_jpy")) for row in pushed_rows),
        "by_rep": reps,
        "by_month": list(payload.get("by_month") or []),
        "deals": listed,
    }


def build_pace_log(summary: dict, deals: list[dict]) -> dict:
    """Dated activity the extract actually has. An empty list means that log is absent."""
    act = summary.get("activity") or {}
    index = _index(act.get("booking_columns") or [])
    bookings = []
    for row in act.get("bookings") or []:
        bookings.append({
            "date": row[index["booked_date"]],
            "rep": row[index["rep"]],
            "rep_short": short_rep(row[index["rep"]]),
            "account": row[index["account"]],
        })
    emails: list[dict] = []
    calls: list[dict] = []
    for deal in deals:
        for activity in deal.get("activities") or []:
            when = (activity.get("date") or "")[:10]
            if len(when) < 10:
                continue
            item = {
                "date": when,
                "rep": deal.get("rep") or "",
                "rep_short": short_rep(deal.get("rep")),
                "account": deal.get("account") or "",
            }
            if activity.get("type") == "Email":
                emails.append(item)
            elif activity.get("type") == "Call":
                calls.append(item)
    sop = load_optional(SOP_PATH, {"metrics": [], "elapsed_workdays": 0})
    elapsed = sop.get("elapsed_workdays") or 0
    daily = {}
    for metric in sop.get("metrics") or []:
        pace = metric.get("pace") or 0
        key = "bookings" if metric.get("id") == "meetings" else metric.get("id")
        if key == "prospecting":
            key = "prospects"
        daily[key] = (pace / elapsed) if elapsed else None
    return {
        "prospects": [],
        "calls": calls,
        "emails": emails,
        "bookings": bookings,
        "daily_per_rep": daily,
        "logged": {
            "prospects": False,
            "calls": bool(calls),
            "emails": True,
            "bookings": True,
        },
    }


def build(summary: dict) -> dict:
    as_of = parse_iso(summary["as_of"])
    if as_of is None:
        raise SystemExit("summary.json has no as_of date")
    q4 = list(summary["q4_deals"])
    q1 = list(summary.get("q1", {}).get("deals") or [])
    by_name = {}
    for deal in q4 + q1:
        name = deal.get("opp_name") or ""
        if name in by_name:
            raise SystemExit(f"Duplicate opportunity name: {name}")
        by_name[name] = slim_deal(deal)

    meetings = build_meetings(summary, as_of, q4 + q1)
    calls = build_director_calls(summary, q4)
    cross = summary["director_call_crosscheck"]
    headline = summary["headline"]
    target = cross["target_jpy"]
    gong_deals = sum(1 for deal in q4 if deal.get("gong"))
    silent = 0
    for group in calls["groups"]:
        silent += sum(1 for row in group["deals"] if not row.get("synthetic") and not row["has_gong"])

    activity = build_activity(summary, as_of)
    alerts = build_alerts(summary, q4)
    silence = build_silence(summary, q4)
    attach_slack(meetings, load_optional(SLACK_PATH, {"notes": []}))
    attach_cajp(meetings, as_of)
    attach_prep(summary, meetings, by_name)
    findings = load_findings()
    wire_from, wire_to = wire_bounds(as_of)
    feed, live = apply_live(build_feed(summary, as_of, q4 + q1), q4 + q1)
    pulled_at = live.get("pulled_at") or summary.get("calculated_at") or ""
    connectors = build_connectors(summary, meetings, gong_deals, silent)
    ladder_accounts = []
    for group in calls["groups"]:
        for deal in group["deals"]:
            if deal.get("synthetic"):
                continue
            ladder_accounts.append(plain_account(deal["account"]))
    for connector in connectors:
        if connector["id"] == "meltwater_listening":
            connector["accounts"] = ladder_accounts
    return {
        "schema": SCHEMA,
        "as_of": summary["as_of"],
        "calculated_at": summary.get("calculated_at"),
        "built_for": "CA Japan sales intelligence hub",
        "period": summary.get("period"),
        "fx_jpy_per_usd": summary.get("fx_jpy_per_usd"),
        "bot": {
            "read": "Read this file. Do not scrape the HTML.",
            "write": (
                "Append a finding to data/findings.json and rebuild. "
                "A finding needs at, source, account and text. Do not invent one."
            ),
            "schema": SCHEMA,
            "panels": [
                "brief",
                "sop",
                "silence",
                "pace",
                "activity.week",
                "activity.month",
                "activity.weeks",
                "meetings.week",
                "meetings.month",
                "director_calls",
                "trials",
                "trial_summary",
                "changes",
                "calendar",
                "register",
                "q1",
                "pace_log",
                "progression",
                "alerts",
                "findings",
                "feed",
                "wire",
            ],
            "money": (
                "Amounts are integer yen. director_calls and headline.director "
                "are the operating ladder. headline.spec is the 3-of-4 forecast "
                "and is a different number."
            ),
            "time": (
                "as_of is the extract date. A clock on the page is Tokyo wall time "
                "and is not a data timestamp."
            ),
        },
        "headline": {
            "target_jpy": target,
            "director": {
                "target_jpy": target,
                "booked_jpy": cross["booked_jpy"],
                "commit_jpy": cross["commit_jpy"],
                "expected_jpy": cross["expected_jpy"],
                "upside_jpy": cross["upside_jpy"],
                "booked_pct_of_target": cross["booked_jpy"] / target,
                "commit_pct_of_target": cross["commit_jpy"] / target,
                "expected_pct_of_target": cross["expected_jpy"] / target,
                "upside_pct_of_target": cross["upside_jpy"] / target,
                "gap_expected_jpy": target - cross["expected_jpy"],
            },
            "spec": {
                "booked_jpy": headline["booked_jpy"],
                "commit_case_jpy": headline["commit_case_jpy"],
                "expected_jpy": headline["expected_jpy"],
                "in_forecast_deal_count": headline["in_forecast_deal_count"],
                "unknown_3of4_count": headline["unknown_3of4_count"],
                "expired_count": headline["expired_count"],
                "expired_jpy": headline["expired_jpy"],
            },
            "open_pipeline_jpy": headline["open_pipeline_jpy"],
            "open_pipeline_count": headline["open_pipeline_count"],
        },
        "connectors": connectors,
        "reps": build_reps(summary, q4),
        "brief": build_brief(summary, as_of, calls, meetings, silence),
        "sop": build_sop(summary),
        "pace": build_pace(summary, activity),
        "activity": activity,
        "meetings": meetings,
        "director_calls": calls,
        "changes": build_changes(summary, q4 + q1),
        "calendar": build_calendar(),
        "register": build_register(q4),
        "q1": build_q1_outlook(summary),
        "pace_log": build_pace_log(summary, q4 + q1),
        "trials": (trials := build_trials(q4)),
        "trial_summary": build_trial_summary(q4, trials),
        "progression": build_progression(summary, q4),
        "silence": silence,
        "hygiene": build_hygiene(alerts),
        "alerts": alerts,
        "findings": findings,
        "wire": {
            "from": wire_from.isoformat(),
            "through": wire_to.isoformat(),
            "refreshed": pulled_at,
            "refreshed_label": refreshed_label(pulled_at),
            "cadence": live.get("cadence") or "hourly",
            "timezone": "Asia/Tokyo",
            "kinds": list(WIRE_KINDS),
            "note": (
                "New bookings, closed won, new pipeline yen, and Salesforce moves. "
                "#ca-jp booking alerts and forecast-channel moves are pulled on weekdays "
                "from 08:00 to 19:00 JST and added when they are not already in the extract. "
                "A quiet hour does not commit. The page reloads this file every minute."
            ),
        },
        "feed": feed,
        "deals": by_name,
    }


def publish_explorer() -> None:
    """The live app is only this folder, so the explorer has to travel with it."""
    source = ROOT.parent / "index.html"
    if not source.exists():
        return
    text = source.read_text(encoding="utf-8")
    text = text.replace('href="hub/"', 'href="./"', 1)
    (ROOT / "forecast.html").write_text(text, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build hub.json from the forecast summary.")
    parser.add_argument(
        "--snapshot",
        type=Path,
        help="Box snapshot directory: manifest.json, sf_opps.csv, optional sf_bookings.csv and sf_activity.csv.",
    )
    parser.add_argument("--now", help="ISO time for the snapshot 12-hour check. Default: now.")
    args = parser.parse_args(argv)
    publish_explorer()
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    if args.snapshot:
        sys.path.insert(0, str(ROOT.parent))
        import refresh_from_snapshot as snap

        now = snap.parse_time(args.now) if args.now else None
        if args.now and now is None:
            raise SystemExit("Salesforce snapshot is not usable: --now is not an ISO timestamp")
        summary = snap.overlay_summary(summary, args.snapshot, now)
    hub = build(summary)
    pulled = summary.get("snapshot_pulled_at")
    if pulled:
        hub["salesforce_pulled_at"] = pulled
        for connector in hub["connectors"]:
            if connector.get("id") == "salesforce":
                connector["detail"] = (
                    f"{summary['headline']['open_pipeline_count']} open Q4 deals · snapshot {pulled}"
                )
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(hub, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    director = hub["headline"]["director"]
    print(f"Wrote {OUT_PATH}")
    print(
        f"Week {hub['meetings']['week']['start']}–{hub['meetings']['week']['end']} "
        f"{hub['meetings']['week']['count']} meetings · "
        f"month {hub['meetings']['month']['count']} · "
        f"trials {len(hub['trials'])} · alerts {len(hub['alerts'])} · "
        f"feed {len(hub['feed'])}"
    )
    print(
        "Director expected "
        f"{director['expected_jpy']} ({director['expected_pct_of_target']:.1%} of target)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
