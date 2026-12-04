#!/usr/bin/env python3
"""Build the pipeline JSON from a CSV snapshot the box already pulled.

No Salesforce, Microsoft, or Meltwater sign-in. The box drops a directory
and this script maps it the way sf_to_rows.py and refresh.py map a pull:
open Q4 and Q1 only, renewals out, the REFRESH.md owner list, Jake Burrows
on an open opportunity stored as Yuji Sasaki. Director calls already on a
deal are left as they are. A new Closed Won row is appended; quota-credit
rows already in booked.json stay.

    python3 pipeline-dashboard/refresh_from_snapshot.py /path/to/snapshot
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import calc

ROOT = Path(__file__).resolve().parent
TOKYO = ZoneInfo("Asia/Tokyo")
MAX_AGE = timedelta(hours=12)
Q4_START, Q4_END = "2026-10-01", "2026-12-31"
Q1_START, Q1_END = "2027-01-01", "2027-03-31"
ACTIVITY_START = "2026-09-01"
FX_JPY_PER_USD = 150

# Same spelling and order as REFRESH.md. sf_to_rows.py keeps Jake in the
# filter, then stores his open opportunities under Yuji.
OWNERS = (
    "Yuji Sasaki",
    "Younkyung Jeon",
    "Norihide Kaseda",
    "Gabriel Pradipta David Galvano",
    "Ayumi Mantoku",
    "Jake Burrows",
)
JAKE = "Jake Burrows"
YUJI = "Yuji Sasaki"
OPEN_STAGES = {"Qualified": "Qualified", "Evaluate": "Evaluate", "Commit": "Commit"}
OPP_COLUMNS = (
    "opp_id",
    "account",
    "owner",
    "stage",
    "acv_jpy",
    "close_date",
    "forecast_category",
    "last_activity_date",
    "next_step",
    "opp_url",
)
BOOKING_COLUMNS = ("rep", "booked_date", "meeting_date", "account", "source", "id")
OPP_ACTIVITY_COLUMNS = (
    "name",
    "account",
    "owner",
    "created",
    "qualified",
    "stage",
    "category",
    "acv_usd",
    "acv_native",
    "ccy",
    "bl",
    "close",
    "jpy",
)
SQL_COLUMNS = ("rep", "week", "count", "usd", "jpy", "other")
SQL_MONTH_COLUMNS = ("rep", "month", "count", "usd", "jpy", "other")
# Canonical names after punctuation and case are stripped. Values are the
# field the rest of the loader reads. Small label changes ("Successful Calls",
# "Booking ID", "Account Name") land on the same field.
HEADER_ALIASES = {
    "account_name": "account",
    "account": "account",
    "owner_name": "owner",
    "opportunity_owner": "owner",
    "owner": "owner",
    "rep_name": "rep",
    "rep": "rep",
    "user": "rep",
    "booking_id": "id",
    "activity_id": "id",
    "id": "id",
    "booked_on": "booked_date",
    "date_booked": "booked_date",
    "booked_date": "booked_date",
    "created_date": "created",
    "created": "created",
    "meeting": "meeting_date",
    "meeting_date": "meeting_date",
    "demo_source": "source",
    "lead_source": "source",
    "source": "source",
    "contact": "contact_title",
    "contact_title": "contact_title",
    "meeting_kind": "meeting_type",
    "meeting_type": "meeting_type",
    "readat": "read_at",
    "pulled_at": "read_at",
    "as_of": "read_at",
    "read_at": "read_at",
    "period": "range",
    "window": "range",
    "range": "range",
    "prospecting": "prospects",
    "prospects": "prospects",
    "calls": "calls",
    "emails": "emails",
    "successful_call": "successful_calls",
    "connects": "successful_calls",
    "successful_calls": "successful_calls",
    "meetings_booked": "bookings",
    "booking_count": "bookings",
    "bookings": "bookings",
    "acv": "acv_jpy",
    "acv_c": "acv_jpy",
    "forecast_category_name": "forecast_category",
    "stage_name": "stage",
    "close": "close_date",
    "last_activity": "last_activity_date",
    "nextstep": "next_step",
    "opportunity_name": "opp_name",
    "opportunity_id": "opp_id",
    "qualified_date": "qualified",
    "demo_stage_date": "qualified",
}
# Per-rep activity file written by SOPs. One of these measure columns is required
# along with rep. successful_calls is optional. Opportunity rows are the other shape.
KPI_MEASURES = ("prospects", "calls", "emails", "bookings", "range")
KPI_REQUIRED = ("rep",)
# Wide SOPs activity: one row per rep, split into an mtd range and a today range.
WIDE_ACTIVITY = (
    "mtd_calls",
    "mtd_emails",
    "mtd_prospects",
    "mtd_meetings_booked",
    "today_calls",
    "today_emails",
    "today_prospects",
    "today_meetings_booked",
)
_SF_OPP_ID = re.compile(r"(006[A-Za-z0-9]{12,15})")
OPP_ACTIVITY_REQUIRED = ("account",)
BOOKING_REQUIRED_ONE_OF = (
    ("rep", "owner"),
    ("booked_date", "created", "meeting_date"),
)


def _die(message: str) -> None:
    raise SystemExit(message)


def parse_time(value: str | None) -> datetime | None:
    if not value or not str(value).strip():
        return None
    text = str(value).strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=TOKYO)
    return parsed


def as_of_date(pulled: datetime) -> str:
    return pulled.astimezone(TOKYO).date().isoformat()


def check_manifest(manifest: dict, now: datetime) -> datetime:
    """Exit non-zero when the pull failed or the file is more than 12 hours old."""
    if not isinstance(manifest, dict):
        _die("Salesforce snapshot is not usable: manifest.json must be a JSON object")
    if manifest.get("sf_ok") is not True:
        _die("Salesforce snapshot is not usable: sf_ok is false")
    pulled_at = manifest.get("pulled_at")
    pulled = parse_time(pulled_at if isinstance(pulled_at, str) else None)
    if pulled is None:
        _die("Salesforce snapshot is not usable: manifest pulled_at is missing or not an ISO timestamp")
    if now.tzinfo is None:
        now = now.replace(tzinfo=TOKYO)
    age = now.astimezone(timezone.utc) - pulled.astimezone(timezone.utc)
    if age > MAX_AGE:
        _die(f"Salesforce snapshot is stale: pulled_at {pulled_at} is more than 12 hours old")
    return pulled


def load_manifest(snapshot_dir: Path, now: datetime | None = None) -> tuple[dict, datetime]:
    path = Path(snapshot_dir) / "manifest.json"
    if not path.is_file():
        _die("Salesforce snapshot is not usable: manifest.json is missing")
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        _die("Salesforce snapshot is not usable: manifest.json is not JSON")
    pulled = check_manifest(manifest, now or datetime.now(timezone.utc))
    return manifest, pulled


def canonical_header(name: str) -> str:
    """Fold a CSV label onto the field name the loader reads."""
    text = (name or "").strip().lower().replace("&", " and ")
    text = re.sub(r"[^a-z0-9]+", "_", text).strip("_")
    return HEADER_ALIASES.get(text, text)


def _read_csv(path: Path) -> tuple[list[str], list[dict]]:
    """Return the raw header and rows keyed by canonical field names."""
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        raw_header = [name for name in (reader.fieldnames or []) if name is not None and name.strip()]
        if not raw_header:
            _die(f"Salesforce snapshot is not usable: {path.name} has no header")
        rows = []
        for raw in reader:
            mapped: dict[str, str] = {}
            for key, value in raw.items():
                if key is None:
                    continue
                canon = canonical_header(key)
                text = (value or "").strip()
                if text or canon not in mapped:
                    mapped[canon] = text
            rows.append(mapped)
        return raw_header, rows


def _column_error(filename: str, raw_header: list[str], missing: list[str]) -> None:
    found = ", ".join(raw_header) if raw_header else "(none)"
    _die(
        f"Salesforce snapshot is not usable: {filename} is missing columns: {', '.join(missing)}. "
        f"Headers found: {found}"
    )


def _require_columns(filename: str, raw_header: list[str], rows: list[dict], required: tuple[str, ...]) -> None:
    present = set(rows[0]) if rows else {canonical_header(name) for name in raw_header}
    missing = [name for name in required if name not in present]
    if missing:
        _column_error(filename, raw_header, missing)


def _require_one_of(filename: str, raw_header: list[str], rows: list[dict], groups: tuple[tuple[str, ...], ...]) -> None:
    present = set(rows[0]) if rows else {canonical_header(name) for name in raw_header}
    missing_groups = []
    for group in groups:
        if not any(name in present for name in group):
            missing_groups.append(" or ".join(group))
    if missing_groups:
        _column_error(filename, raw_header, missing_groups)


def _pick(row: dict, *keys: str) -> str:
    for key in keys:
        value = row.get(key)
        if value:
            return value
    return ""


def _iso_day(value: str) -> str:
    text = (value or "").strip()
    if len(text) >= 10 and text[4] == "-" and text[7] == "-":
        return text[:10]
    return ""


def _yen(value: str) -> int:
    text = (value or "").strip().replace(",", "").replace("¥", "").replace("￥", "")
    if not text:
        return 0
    return int(round(float(text)))


def _stage(value: str) -> str:
    text = (value or "").strip()
    return OPEN_STAGES.get(text.casefold(), text)


def _is_renewal(row: dict) -> bool:
    for key in ("type", "opportunity_type", "record_type", "opp_type"):
        if (row.get(key) or "").strip().casefold() == "renewal":
            return True
    return (row.get("stage") or "").strip().casefold() == "renewal"


def _owner_ok(owner: str) -> bool:
    return owner.strip() in OWNERS


def _open_rep(owner: str) -> str:
    """sf_to_rows.py rewrites Jake Burrows to Yuji Sasaki on open rows."""
    owner = owner.strip()
    if owner == JAKE:
        return YUJI
    return owner


def _window(close_date: str) -> str | None:
    if Q4_START <= close_date <= Q4_END:
        return "2026-Q4"
    if Q1_START <= close_date <= Q1_END:
        return "2027-Q1"
    return None


def _norm_name(name: str) -> str:
    return (name or "").strip().rstrip("-").strip().casefold()


def _opp_name(row: dict) -> str:
    named = _pick(row, "opp_name", "name")
    if named:
        return named
    if row.get("account"):
        return row["account"]
    return row.get("opp_id") or ""


def load_opp_rows(snapshot_dir: Path) -> list[dict]:
    path = Path(snapshot_dir) / "sf_opps.csv"
    if not path.is_file():
        _die("Salesforce snapshot is not usable: sf_opps.csv is missing")
    raw_header, rows = _read_csv(path)
    _require_columns(path.name, raw_header, rows, OPP_COLUMNS)
    return rows


def _optional_csv(snapshot_dir: Path, name: str) -> tuple[list[str], list[dict]] | None:
    path = Path(snapshot_dir) / name
    if not path.is_file():
        return None
    return _read_csv(path)


def select_open_deals(rows: list[dict], as_of: str, existing: list[dict]) -> list[dict]:
    by_id = {deal["opp_id"]: deal for deal in existing if deal.get("opp_id")}
    by_name = {deal.get("opp_name") or "": deal for deal in existing}
    by_norm: dict[str, dict] = {}
    by_account: dict[str, list] = {}
    for deal in existing:
        by_norm.setdefault(_norm_name(deal.get("opp_name") or ""), deal)
        by_account.setdefault(deal.get("account") or "", []).append(deal)

    chosen = []
    seen = set()
    used_prior: set[int] = set()

    def take_prior(prior: dict | None) -> dict | None:
        if prior is None:
            return None
        marker = id(prior)
        if marker in used_prior:
            return None
        used_prior.add(marker)
        return prior

    for row in rows:
        if _is_renewal(row):
            continue
        owner = (row.get("owner") or "").strip()
        if not _owner_ok(owner):
            continue
        stage = _stage(row.get("stage") or "")
        if stage not in OPEN_STAGES.values():
            continue
        close_date = _iso_day(row.get("close_date") or "")
        quarter = _window(close_date)
        if quarter is None:
            continue
        name = _opp_name(row)
        if not name:
            continue
        opp_id = row.get("opp_id") or ""
        key = opp_id or _norm_name(name)
        if key in seen:
            continue
        seen.add(key)
        prior = by_id.get(opp_id) if opp_id else None
        if prior is None:
            prior = by_name.get(name)
        if prior is None:
            prior = by_norm.get(_norm_name(name))
        if prior is None:
            account_hits = by_account.get(row.get("account") or "") or []
            if len(account_hits) == 1 and not _pick(row, "opp_name", "name"):
                prior = account_hits[0]
        chosen.append(_merge_deal(take_prior(prior), row, name, stage, close_date, quarter, as_of))
    chosen.sort(key=lambda deal: (deal["close_date"], deal["account"], deal["opp_name"]))
    return chosen


def _merge_deal(prior: dict | None, row: dict, name: str, stage: str, close_date: str, quarter: str, as_of: str) -> dict:
    """Copy the stored deal, then overlay the Salesforce fields refresh.py updates."""
    deal = dict(prior) if prior else {}
    old_close = (prior or {}).get("close_date") or ""
    deal["opp_name"] = (prior or {}).get("opp_name") or name
    deal["opp_id"] = row.get("opp_id") or deal.get("opp_id") or ""
    deal["opp_url"] = row.get("opp_url") or deal.get("opp_url") or ""
    deal["account"] = row.get("account") or deal.get("account") or name
    deal["rep"] = _open_rep(row.get("owner") or "")
    deal["amount_jpy"] = _yen(row.get("acv_jpy") or "")
    deal["stage"] = stage
    deal["close_date"] = close_date
    deal["quarter"] = quarter
    deal["sf_forecast_strength"] = calc.canon_strength(row.get("forecast_category"))
    next_step = row.get("next_step") or ""
    if next_step or not prior:
        deal["next_step"] = next_step
    last_activity = _iso_day(row.get("last_activity_date") or "")
    if last_activity or not prior:
        deal["sf_last_activity"] = last_activity or None
    created = _iso_day(_pick(row, "created", "created_date"))
    if created:
        deal["created"] = created
    elif "created" not in deal:
        deal["created"] = None
    deal["as_of"] = as_of
    if prior is None:
        deal["director_call"] = None
        deal["champion"] = None
        deal["economic_buyer"] = None
        deal["process"] = None
        deal["pricing"] = None
        deal["unassessed"] = True
        deal["pushed_from_q4"] = False
    elif "unassessed" not in deal:
        deal["unassessed"] = False
        deal.setdefault("next_step_date", None)
        deal.setdefault("gong_last_activity", None)
        deal.setdefault("risks", [])
        deal.setdefault("evidence", "")
        deal.setdefault("action", "")
        deal.setdefault("activities", [])
        deal.setdefault("gong", [])
        deal.setdefault("email", [])
        deal.setdefault("director_p", None)
        deal.setdefault("prev", None)
    if old_close and Q4_START <= old_close <= Q4_END and quarter == "2027-Q1":
        deal["pushed_from_q4"] = True
        if not deal.get("prev_close_date"):
            deal["prev_close_date"] = old_close
    return deal


def select_new_wins(rows: list[dict], as_of: str, booked_lines: list[dict]) -> list[dict]:
    """Append a Closed Won row only when that win is not already quota credit."""
    known_names = {_norm_name(line.get("opp_name") or "") for line in booked_lines}
    known_ids = {line.get("opp_id") for line in booked_lines if line.get("opp_id")}
    known_keys = {
        (
            line.get("account") or "",
            int(line.get("amount_jpy") or 0),
            line.get("rep") or "",
        )
        for line in booked_lines
    }
    added = []
    for row in rows:
        if _is_renewal(row):
            continue
        if (row.get("stage") or "").strip().casefold() != "closed won":
            continue
        owner = (row.get("owner") or "").strip()
        if not _owner_ok(owner):
            continue
        close_date = _iso_day(row.get("close_date") or "")
        if not (Q4_START <= close_date <= Q4_END):
            continue
        name = _opp_name(row)
        opp_id = row.get("opp_id") or ""
        amount = _yen(row.get("acv_jpy") or "")
        rep = owner
        quota_line = "carried" if owner == JAKE else "rep"
        if opp_id and opp_id in known_ids:
            continue
        if _norm_name(name) in known_names:
            continue
        if (row.get("account") or "", amount, rep) in known_keys:
            continue
        added.append({
            "opp_name": name,
            "opp_id": opp_id,
            "opp_url": row.get("opp_url") or "",
            "account": row.get("account") or name,
            "rep": rep,
            "amount_jpy": amount,
            "stage": "Closed Won",
            "close_date": close_date,
            "impact_date": close_date,
            "quota_line": quota_line,
            "as_of": as_of,
        })
        known_names.add(_norm_name(name))
        if opp_id:
            known_ids.add(opp_id)
    added.sort(key=lambda line: (line["close_date"], line["account"], line["opp_name"]))
    return added


def booking_id(row: dict) -> str:
    """Id from opp_url. A blank URL falls back to rep, account, and booked date."""
    explicit = _pick(row, "id", "opp_id")
    if explicit:
        return explicit
    url = (row.get("opp_url") or "").strip()
    if url:
        found = _SF_OPP_ID.search(url)
        if found:
            return found.group(1)
        return url
    return "|".join([
        (row.get("rep") or row.get("owner") or "").strip(),
        (row.get("account") or "").strip(),
        _iso_day(row.get("booked_date") or "") or (row.get("booked_date") or "").strip(),
    ])


def booking_rows(snapshot_dir: Path) -> list[list] | None:
    loaded = _optional_csv(snapshot_dir, "sf_bookings.csv")
    if loaded is None:
        return None
    raw_header, rows = loaded
    _require_columns("sf_bookings.csv", raw_header, rows, ("account",))
    _require_one_of("sf_bookings.csv", raw_header, rows, BOOKING_REQUIRED_ONE_OF)
    out = []
    for row in rows:
        account = _pick(row, "account")
        owner = _pick(row, "rep", "owner")
        if not account or not _owner_ok(owner):
            continue
        out.append([
            owner,
            _iso_day(_pick(row, "booked_date", "created")),
            _iso_day(_pick(row, "meeting_date")),
            account,
            _pick(row, "source"),
            booking_id(row),
        ])
    return out


def _present_columns(rows: list[dict], raw_header: list[str]) -> set[str]:
    if rows:
        return set(rows[0])
    return {canonical_header(name) for name in raw_header}


def _is_wide_activity(rows: list[dict], raw_header: list[str]) -> bool:
    present = _present_columns(rows, raw_header)
    return any(name in present for name in WIDE_ACTIVITY)


def _expand_wide_activity(rows: list[dict]) -> list[dict]:
    """One SOPs row becomes an mtd range and a today range. meetings_booked is bookings."""
    expanded = []
    for row in rows:
        read_at = row.get("read_at") or ""
        rep = row.get("rep") or row.get("owner") or ""
        for range_name, prefix in (("mtd", "mtd"), ("today", "today")):
            item = {
                "rep": rep,
                "read_at": read_at,
                "range": range_name,
                "calls": row.get(f"{prefix}_calls") or "0",
                "emails": row.get(f"{prefix}_emails") or "0",
                "prospects": row.get(f"{prefix}_prospects") or "0",
                "bookings": row.get(f"{prefix}_meetings_booked") or "0",
            }
            if row.get("successful_calls"):
                item["successful_calls"] = row["successful_calls"]
            expanded.append(item)
    return expanded


def _is_kpi_activity(rows: list[dict], raw_header: list[str]) -> bool:
    present = _present_columns(rows, raw_header)
    return any(name in present for name in KPI_MEASURES)


def activity_tables(snapshot_dir: Path) -> dict | None:
    path = Path(snapshot_dir) / "sf_activity.csv"
    if not path.is_file():
        return None
    raw_header, rows = _read_csv(path)
    if _is_wide_activity(rows, raw_header):
        _require_columns(path.name, raw_header, rows, KPI_REQUIRED)
        _require_one_of(path.name, raw_header, rows, (WIDE_ACTIVITY,))
        return {"kind": "kpi", "header": raw_header, "rows": _expand_wide_activity(rows)}
    if _is_kpi_activity(rows, raw_header):
        _require_columns(path.name, raw_header, rows, KPI_REQUIRED)
        _require_one_of(path.name, raw_header, rows, (KPI_MEASURES,))
        return {"kind": "kpi", "header": raw_header, "rows": rows}
    _require_columns(path.name, raw_header, rows, OPP_ACTIVITY_REQUIRED)
    _require_one_of(path.name, raw_header, rows, (("owner", "rep"),))
    opps = []
    sql_buckets: dict[tuple[str, str], list] = {}
    month_buckets: dict[tuple[str, str], list] = {}
    for row in rows:
        if _is_renewal(row):
            continue
        owner = _pick(row, "owner", "rep")
        if not _owner_ok(owner):
            continue
        created = _iso_day(_pick(row, "created", "created_date"))
        if created and created < ACTIVITY_START:
            continue
        rep = _open_rep(owner)
        qualified = _iso_day(_pick(row, "qualified", "qualified_date", "demo_stage_date"))
        close_date = _iso_day(_pick(row, "close", "close_date"))
        amount = _yen(_pick(row, "acv_jpy", "acv"))
        stage = row.get("stage") or ""
        category = calc.canon_strength(_pick(row, "category", "forecast_category"))
        name = _opp_name(row)
        kind = _pick(row, "type", "opportunity_type") or "New Business"
        business_line = "NNL" if kind in {"", "New Business"} else kind
        usd = round(amount / FX_JPY_PER_USD, 2)
        opps.append([
            name,
            row.get("account") or name,
            rep,
            created,
            qualified,
            stage,
            category,
            usd,
            amount,
            "JPY",
            business_line,
            close_date,
            amount,
        ])
        credit = _pick(row, "qualified_owner", "owner_at_qualification") or owner
        if qualified and qualified >= ACTIVITY_START and _owner_ok(credit):
            credit_rep = _open_rep(credit)
            week = _monday(qualified)
            month = qualified[:7]
            sql_buckets.setdefault((credit_rep, week), []).append(amount)
            month_buckets.setdefault((credit_rep, month), []).append(amount)
    return {
        "kind": "opps",
        "header": raw_header,
        "opps": opps,
        "sql_week": _sql_rows(sql_buckets),
        "sql_month": _sql_rows(month_buckets),
    }


def _monday(iso: str) -> str:
    day = date.fromisoformat(iso)
    return (day - timedelta(days=day.weekday())).isoformat()


def _sql_rows(buckets: dict[tuple[str, str], list]) -> list[list]:
    rows = []
    for (rep, period), amounts in sorted(buckets.items()):
        jpy = int(sum(amounts))
        rows.append([rep, period, len(amounts), round(jpy / FX_JPY_PER_USD, 2), jpy, 0])
    return rows


def _write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _load_json(path: Path, fallback: dict) -> dict:
    if not path.is_file():
        return fallback
    return json.loads(path.read_text(encoding="utf-8"))


def apply_snapshot(snapshot_dir: Path, data_dir: Path, now: datetime | None = None) -> dict:
    """Map the snapshot onto deals.json, booked.json, and optional activity.json."""
    snapshot_dir = Path(snapshot_dir)
    data_dir = Path(data_dir)
    if not snapshot_dir.is_dir():
        _die(f"Salesforce snapshot is not usable: {snapshot_dir} is not a directory")
    manifest, pulled = load_manifest(snapshot_dir, now)
    as_of = as_of_date(pulled)
    opp_rows = load_opp_rows(snapshot_dir)
    bookings = booking_rows(snapshot_dir)
    tables = activity_tables(snapshot_dir)
    data_dir.mkdir(parents=True, exist_ok=True)

    deals_doc = _load_json(data_dir / "deals.json", {"deals": []})
    booked_doc = _load_json(data_dir / "booked.json", {"lines": []})
    existing_deals = list(deals_doc.get("deals") or [])
    existing_lines = list(booked_doc.get("lines") or [])
    deals = select_open_deals(opp_rows, as_of, existing_deals)
    wins = select_new_wins(opp_rows, as_of, existing_lines)

    deals_doc = {
        "as_of": as_of,
        "source": (
            f"Salesforce snapshot {manifest.get('pulled_at')}. "
            "Director calls already stored on a deal were left as they are. "
            "Open rows are Q4 2026 and Q1 2027, stages Qualified, Evaluate, and Commit, renewals excluded."
        ),
        "deals": deals,
    }
    booked_doc["as_of"] = as_of
    booked_doc["lines"] = existing_lines + wins
    if "source" not in booked_doc:
        booked_doc["source"] = "Quota credit already on file. New Closed Won rows are appended from the snapshot."
    _write_json(data_dir / "deals.json", deals_doc)
    _write_json(data_dir / "booked.json", booked_doc)

    if bookings is not None or tables is not None:
        activity = _load_json(data_dir / "activity.json", {
            "definitions": {
                "meetings": "First demos from sf_bookings.csv.",
                "sql": "Opportunities in sf_activity.csv with a qualified date, credited to the owner.",
                "pipegen": "Non-renewal opportunities in sf_activity.csv created on or after 1 Sep 2026.",
            },
        })
        activity["as_of"] = as_of
        activity["window"] = [ACTIVITY_START, as_of]
        if bookings is not None:
            activity["booking_columns"] = list(BOOKING_COLUMNS)
            activity["bookings"] = bookings
        if tables is not None and tables.get("kind") == "kpi":
            activity["rep_activity_header"] = tables["header"]
            activity["rep_activity"] = tables["rows"]
        elif tables is not None:
            activity["opp_columns"] = list(OPP_ACTIVITY_COLUMNS)
            activity["opps"] = tables["opps"]
            activity["sql_week_columns"] = list(SQL_COLUMNS)
            activity["sql_week"] = tables["sql_week"]
            activity["sql_month_columns"] = list(SQL_MONTH_COLUMNS)
            activity["sql_month"] = tables["sql_month"]
        _write_json(data_dir / "activity.json", activity)

    return {
        "as_of": as_of,
        "pulled_at": manifest.get("pulled_at"),
        "open_deals": len(deals),
        "new_wins": len(wins),
        "q4": sum(1 for deal in deals if deal["quarter"] == "2026-Q4"),
        "q1": sum(1 for deal in deals if deal["quarter"] == "2027-Q1"),
    }


def overlay_summary(summary: dict, snapshot_dir: Path, now: datetime | None = None) -> dict:
    """Validate the same snapshot and overlay bookings and activity onto a summary."""
    import copy

    snapshot_dir = Path(snapshot_dir)
    manifest, _pulled = load_manifest(snapshot_dir, now)
    summary = copy.deepcopy(summary)
    bookings = booking_rows(snapshot_dir)
    tables = activity_tables(snapshot_dir)
    activity = dict(summary.get("activity") or {})
    if bookings is not None:
        activity["booking_columns"] = list(BOOKING_COLUMNS)
        activity["bookings"] = bookings
    if tables is not None and tables.get("kind") == "kpi":
        activity["rep_activity_header"] = tables["header"]
        activity["rep_activity"] = tables["rows"]
    elif tables is not None:
        activity["opp_columns"] = list(OPP_ACTIVITY_COLUMNS)
        activity["opps"] = tables["opps"]
        activity["sql_week_columns"] = list(SQL_COLUMNS)
        activity["sql_week"] = tables["sql_week"]
        activity["sql_month_columns"] = list(SQL_MONTH_COLUMNS)
        activity["sql_month"] = tables["sql_month"]
    if bookings is not None or tables is not None:
        summary["activity"] = activity
    summary["snapshot_pulled_at"] = manifest.get("pulled_at")
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Map a box CSV snapshot onto the pipeline dashboard, then rebuild."
    )
    parser.add_argument("snapshot_dir", type=Path, help="Directory with manifest.json and sf_opps.csv")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=ROOT / "data",
        help="Directory containing deals.json and booked.json",
    )
    parser.add_argument("--now", help="ISO timestamp used for the 12-hour check. Default: now.")
    parser.add_argument("--skip-build", action="store_true", help="Write the JSON only.")
    args = parser.parse_args(argv)
    now = parse_time(args.now) if args.now else datetime.now(timezone.utc)
    if args.now and now is None:
        _die("Salesforce snapshot is not usable: --now is not an ISO timestamp")
    stats = apply_snapshot(args.snapshot_dir, args.data_dir, now)
    print(
        f"Mapped {stats['open_deals']} open deals "
        f"({stats['q4']} in Q4, {stats['q1']} in Q1) and {stats['new_wins']} new wins "
        f"as of {stats['as_of']} from {stats['pulled_at']}"
    )
    if args.skip_build:
        return 0
    # calc and the standalone page read the pipeline directory, not an arbitrary data dir.
    if args.data_dir.resolve() != (ROOT / "data").resolve():
        _die("calc.py reads pipeline-dashboard/data. Omit --data-dir, or pass --skip-build.")
    sys.argv = ["calc.py"]
    calc.main(["--data-dir", str(ROOT / "data")])
    import build_standalone

    build_standalone.main([])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
