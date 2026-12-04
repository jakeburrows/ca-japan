#!/usr/bin/env python3
"""Build data/summary.json for the Japan MM/SMB pipeline dashboard.

Reads data/deals.json, data/booked.json and data/quotas.json.
The page renders summary.json. It does not recalculate.

Spec: Jake, 2 Dec 2026. Director-call mode is a cross-check that
reproduces the 30 Nov ladder. It is not the forecast.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

WEIGHT_PCT = {
    "Commit": 85,
    "Strong": 65,
    "Feeling Lucky": 20,
}
EARLY_STAGES = {"Qualified", "Discovery", "Omitted"}
CLOSED_STAGES = {"Closed Won", "Closed Lost", "Dead Duplicate", "Closed Consolidated"}
NOT_FORECAST_CALLS = {"Upside", "Ambition"}
CHECKS = ("champion", "economic_buyer", "process", "pricing")
DIRECTOR_TO_SF = {
    "Commit": "Commit",
    "Most likely": "Strong",
    "Feeling lucky": "Feeling Lucky",
}


def yen(value) -> int:
    if value is None or value == "":
        return 0
    return int(round(float(value)))


def canon_strength(value) -> str:
    if value is None:
        return ""
    key = str(value).strip().lower()
    return {
        "commit": "Commit",
        "strong": "Strong",
        "feeling lucky": "Feeling Lucky",
    }.get(key, str(value).strip())


def canon_call(value):
    if value is None or str(value).strip() == "":
        return None
    key = str(value).strip().lower()
    return {
        "commit": "Commit",
        "likely": "Most likely",
        "most likely": "Most likely",
        "upside": "Upside",
        "lucky": "Feeling lucky",
        "feeling lucky": "Feeling lucky",
        "ambition": "Ambition",
    }.get(key, str(value).strip())


def canon_bool(value):
    if value is None or value == "":
        return None
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        key = value.strip().lower()
        if key in {"true", "yes", "y"}:
            return True
        if key in {"false", "no", "n"}:
            return False
        if key in {"unknown", "null", "none"}:
            return None
    return None


def usd_from_jpy(amount_jpy: int, fx: int) -> int:
    if fx <= 0:
        return 0
    # Nearest dollar. ¥150 = $1.
    return int((amount_jpy + fx // 2) // fx)


def quarter_of(close_date: str) -> str:
    if "2026-10-01" <= close_date <= "2026-12-31":
        return "2026-Q4"
    if "2027-01-01" <= close_date <= "2027-03-31":
        return "2027-Q1"
    return "other"


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise SystemExit(f"{path.name} must be a JSON object")
    return data


def load_inputs(data_dir: Path) -> dict:
    data_dir = Path(data_dir)
    deals_doc = load_json(data_dir / "deals.json")
    booked_doc = load_json(data_dir / "booked.json")
    quotas_doc = load_json(data_dir / "quotas.json")

    as_of = deals_doc.get("as_of") or quotas_doc.get("as_of") or booked_doc.get("as_of")
    if not as_of:
        raise SystemExit("as_of is missing from the input JSON")

    warnings = []
    for label, doc in (("booked", booked_doc), ("quotas", quotas_doc)):
        if doc.get("as_of") and doc.get("as_of") != as_of:
            warnings.append(f"{label}.json as_of {doc.get('as_of')} differs from {as_of}")

    fx = int(quotas_doc.get("fx_jpy_per_usd") or 150)
    reps = []
    for row in quotas_doc.get("reps") or []:
        if not row.get("rep"):
            raise SystemExit("quotas.json rep row is missing rep")
        reps.append({
            "rep": row["rep"],
            "quota_jpy": yen(row.get("quota_jpy")),
            "note": row.get("note") or "",
        })
    carried_raw = quotas_doc.get("carried") or {}
    carried = {
        "name": carried_raw.get("name") or "Carried quota",
        "quota_jpy": yen(carried_raw.get("quota_jpy")),
        "credit_rep": carried_raw.get("credit_rep") or "Jake Burrows",
        "note": carried_raw.get("note") or "",
    }
    team_target = yen(quotas_doc.get("team_target_jpy"))
    rep_quota = sum(row["quota_jpy"] for row in reps)
    if rep_quota + carried["quota_jpy"] != team_target:
        raise SystemExit(
            "quotas do not add up: reps "
            f"{rep_quota} + carried {carried['quota_jpy']} != team target {team_target}"
        )

    rep_names = {row["rep"] for row in reps}
    deals = []
    for raw in deals_doc.get("deals") or []:
        if not raw.get("opp_name"):
            raise SystemExit("a deal is missing opp_name")
        if raw.get("amount_jpy") is None:
            raise SystemExit(f"{raw.get('opp_name')} is missing amount_jpy")
        close_date = raw.get("close_date") or ""
        deals.append({
            "opp_name": raw["opp_name"],
            "opp_id": raw.get("opp_id") or "",
            "opp_url": raw.get("opp_url") or "",
            "account": raw.get("account") or raw["opp_name"],
            "rep": raw.get("rep") or "",
            "amount_jpy": yen(raw.get("amount_jpy")),
            "director_amount_jpy": (
                yen(raw["director_amount_jpy"]) if raw.get("director_amount_jpy") is not None else None
            ),
            "director_upside_option_jpy": (
                yen(raw["director_upside_option_jpy"])
                if raw.get("director_upside_option_jpy") is not None else None
            ),
            "amount_note": raw.get("amount_note") or "",
            "stage": raw.get("stage") or "",
            "close_date": close_date,
            "quarter": quarter_of(close_date),
            "sf_forecast_strength": canon_strength(raw.get("sf_forecast_strength")),
            "director_call": canon_call(raw.get("director_call")),
            "champion": canon_bool(raw.get("champion")),
            "economic_buyer": canon_bool(raw.get("economic_buyer")),
            "process": canon_bool(raw.get("process")),
            "pricing": canon_bool(raw.get("pricing")),
            "next_step": raw.get("next_step") or "",
            "next_step_date": raw.get("next_step_date") or None,
            "gong_last_activity": raw.get("gong_last_activity") or None,
            "as_of": raw.get("as_of") or as_of,
            "unassessed": bool(raw.get("unassessed")),
            "pushed_from_q4": bool(raw.get("pushed_from_q4")),
            "created": raw.get("created") or None,
            "sf_last_activity": raw.get("sf_last_activity") or None,
            "score": raw.get("score"),
            "competitor": raw.get("competitor") or "",
            "risks": raw.get("risks") or [],
            "evidence": raw.get("evidence") or "",
            "action": raw.get("action") or "",
            "activities": raw.get("activities") or [],
            "gong": raw.get("gong") or [],
            "email": raw.get("email") or [],
            "director_p": raw.get("director_p"),
            "prev": _normalize_prev(raw.get("prev")),
            "prev_close_date": raw.get("prev_close_date") or None,
        })

    booked = []
    for raw in booked_doc.get("lines") or []:
        if raw.get("amount_jpy") is None:
            raise SystemExit(f"booked line {raw.get('opp_name')} is missing amount_jpy")
        rep = raw.get("rep") or ""
        quota_line = raw.get("quota_line")
        if quota_line not in {"rep", "carried"}:
            quota_line = "rep" if rep in rep_names else "carried"
        booked.append({
            "opp_name": raw.get("opp_name") or raw.get("account") or "",
            "account": raw.get("account") or raw.get("opp_name") or "",
            "rep": rep,
            "amount_jpy": yen(raw.get("amount_jpy")),
            "stage": raw.get("stage") or "Closed Won",
            "close_date": raw.get("close_date") or "",
            "impact_date": raw.get("impact_date") or "",
            "quota_line": quota_line,
            "as_of": raw.get("as_of") or booked_doc.get("as_of") or as_of,
            "note": raw.get("note") or "",
        })

    return {
        "as_of": as_of,
        "fx": fx,
        "period": quotas_doc.get("period") or "",
        "reps": reps,
        "carried": carried,
        "team_target_jpy": team_target,
        "rep_quota_jpy": rep_quota,
        "deals": deals,
        "booked": booked,
        "warnings": warnings,
        "activity": _load_activity(data_dir),
    }


def _normalize_prev(raw):
    if not isinstance(raw, dict):
        return None
    amount = raw.get("amount_jpy")
    return {
        "amount_jpy": yen(amount) if amount is not None else None,
        "director_call": canon_call(raw.get("director_call")),
        "close_date": raw.get("close_date") or "",
        "sf_forecast_strength": canon_strength(raw.get("sf_forecast_strength")),
    }


def _load_activity(data_dir: Path):
    path = Path(data_dir) / "activity.json"
    if not path.exists():
        return None
    return load_json(path)


def assess_deal(deal: dict, as_of: str) -> dict:
    """Apply the 3-of-4 gate. Unknown booleans are not treated as true or false."""
    values = [canon_bool(deal.get(key)) for key in CHECKS]
    n_true = sum(value is True for value in values)
    n_unknown = sum(value is None for value in values)
    known_pass = n_true >= 3
    known_fail = n_true + n_unknown < 3
    unknown_gate = not known_pass and not known_fail

    close_date = deal.get("close_date") or ""
    expired = bool(close_date) and close_date < as_of
    stage = deal.get("stage") or ""
    strength = canon_strength(deal.get("sf_forecast_strength"))
    call = canon_call(deal.get("director_call"))
    early = stage in EARLY_STAGES
    closed = stage in CLOSED_STAGES

    flags = []
    if expired:
        flags.append("expired close date")
    if unknown_gate:
        flags.append("3-of-4 unknown")
    if call in NOT_FORECAST_CALLS:
        flags.append("not forecast")
    if closed:
        flags.append("closed")
    if deal.get("unassessed"):
        flags.append("unassessed")

    mismatch = False
    if call:
        expected_sf = DIRECTOR_TO_SF.get(call)
        if expected_sf is None or expected_sf != strength:
            mismatch = True
            flags.append("mismatch")

    exclusion = None
    label = "Out"
    weight_pct = 0
    in_forecast = False

    if closed:
        label = "Out"
        weight_pct = 0
        exclusion = "closed"
    elif unknown_gate:
        label = "Unknown"
        weight_pct = None
        exclusion = "3-of-4 unknown"
    elif early:
        label = "Out"
        weight_pct = 0
        exclusion = "qualified or earlier stage"
    elif known_fail:
        label = "Out"
        weight_pct = 0
        exclusion = "under 3-of-4"
    elif strength not in WEIGHT_PCT:
        label = "Out"
        weight_pct = 0
        exclusion = "salesforce strength is outside the forecast labels"
    else:
        label = strength
        weight_pct = WEIGHT_PCT[strength]
        in_forecast = True

    if call in NOT_FORECAST_CALLS:
        in_forecast = False
        exclusion = "not forecast"
    if expired:
        in_forecast = False
        if exclusion is None:
            exclusion = "expired close date"

    amount = yen(deal.get("amount_jpy"))
    if in_forecast and weight_pct:
        weighted = amount * weight_pct // 100
        commit_face = amount if label == "Commit" else 0
    else:
        weighted = 0
        commit_face = 0

    if call == "Upside":
        display = "Upside · not forecast"
    elif call == "Ambition":
        display = "Ambition · not forecast"
    elif expired:
        display = "Expired close date"
    elif label == "Unknown":
        display = "Unknown"
    elif in_forecast:
        display = f"{label} {weight_pct}%"
    else:
        display = "Out"

    if n_unknown == 4:
        checks_label = "unknown"
    elif n_unknown:
        checks_label = f"{n_true}/4 · {n_unknown} unknown"
    else:
        checks_label = f"{n_true}/4"

    return {
        "forecast_label": label,
        "forecast_display": display,
        "weight_pct": weight_pct,
        "in_forecast": in_forecast,
        "weighted_jpy": weighted,
        "commit_face_jpy": commit_face,
        "exclusion": exclusion,
        "flags": flags,
        "mismatch": mismatch,
        "checks_true": n_true,
        "checks_unknown": n_unknown,
        "checks_label": checks_label,
        "expired": expired,
    }


def director_amount(deal: dict) -> int:
    if deal.get("director_amount_jpy") is not None:
        return yen(deal["director_amount_jpy"])
    return yen(deal.get("amount_jpy"))


def director_ladder(deals: list, booked: list, target_jpy: int) -> dict:
    """30 Nov director-call ladder.

    Uses director_amount_jpy where the director carried a different figure,
    and adds director_upside_option_jpy (the GiGO Chinese-SNS option).
    Expired close dates stay in their call bucket, matching that ladder.
    """
    booked_jpy = sum(yen(line.get("amount_jpy")) for line in booked)
    commit = likely = upside = option = 0
    for deal in deals:
        quarter = deal.get("quarter") or quarter_of(deal.get("close_date") or "")
        if quarter != "2026-Q4":
            continue
        if (deal.get("stage") or "") in CLOSED_STAGES:
            continue
        call = canon_call(deal.get("director_call"))
        amount = director_amount(deal)
        if call == "Commit":
            commit += amount
        elif call == "Most likely":
            likely += amount
        elif call == "Upside":
            upside += amount
        if deal.get("director_upside_option_jpy"):
            option += yen(deal["director_upside_option_jpy"])
    upside += option
    return {
        "label": "director-call mode, 30 Nov ladder, not the forecast",
        "booked_jpy": booked_jpy,
        "commit_incremental_jpy": commit,
        "likely_incremental_jpy": likely,
        "upside_incremental_jpy": upside,
        "gigo_option_jpy": option,
        "commit_jpy": booked_jpy + commit,
        "expected_jpy": booked_jpy + commit + likely,
        "upside_jpy": booked_jpy + commit + likely + upside,
        "target_jpy": target_jpy,
    }


def _changed_since_monday(deal: dict) -> bool:
    prev = deal.get("prev") or {}
    if deal.get("prev_close_date"):
        return True
    if not prev:
        return bool(deal.get("unassessed"))
    compared = deal.get("director_amount_jpy")
    if compared is None:
        compared = deal.get("amount_jpy")
    amount_moved = prev.get("amount_jpy") is not None and abs(prev["amount_jpy"] - compared) > 1
    return bool(
        amount_moved
        or (prev.get("close_date") or "") != (deal.get("close_date") or "")
        or (prev.get("sf_forecast_strength") or "") != (deal.get("sf_forecast_strength") or "")
        or canon_call(prev.get("director_call")) != canon_call(deal.get("director_call"))
    )


def _movement(deals: list) -> dict:
    close_moves = []
    category_changes = []
    call_changes = []
    resized = []
    for deal in deals:
        prev = deal.get("prev")
        if not prev:
            continue
        if (prev.get("close_date") or "") != (deal.get("close_date") or ""):
            close_moves.append({
                "account": deal["account"],
                "rep": deal["rep"],
                "from": prev.get("close_date"),
                "to": deal.get("close_date"),
            })
        if (prev.get("sf_forecast_strength") or "") != (deal.get("sf_forecast_strength") or ""):
            category_changes.append({
                "account": deal["account"],
                "rep": deal["rep"],
                "from": prev.get("sf_forecast_strength"),
                "to": deal.get("sf_forecast_strength"),
            })
        if canon_call(prev.get("director_call")) != canon_call(deal.get("director_call")):
            call_changes.append({
                "account": deal["account"],
                "rep": deal["rep"],
                "from": prev.get("director_call"),
                "to": deal.get("director_call"),
            })
        compared = deal.get("director_amount_jpy")
        if compared is None:
            compared = deal.get("amount_jpy")
        if prev.get("amount_jpy") is not None and abs(prev["amount_jpy"] - compared) > 1:
            resized.append({
                "account": deal["account"],
                "rep": deal["rep"],
                "from_jpy": prev["amount_jpy"],
                "to_jpy": compared,
            })
    return {
        "since": "2026-11-30",
        "close_date_moves": close_moves,
        "category_changes": category_changes,
        "director_call_changes": call_changes,
        "resized": resized,
    }


def _blank_rep(name: str, quota_jpy: int, note: str = "") -> dict:
    return {
        "rep": name,
        "quota_jpy": quota_jpy,
        "note": note,
        "booked_jpy": 0,
        "commit_case_jpy": 0,
        "expected_jpy": 0,
        "open_pipeline_jpy": 0,
        "open_count": 0,
        "upside_jpy": 0,
        "ambition_jpy": 0,
        "expired_count": 0,
        "in_forecast_count": 0,
    }


def _close_rep(row: dict) -> dict:
    quota = row["quota_jpy"]
    row["commit_case_jpy"] = row["booked_jpy"] + row["commit_case_jpy"]
    row["expected_jpy"] = row["booked_jpy"] + row["expected_jpy"]
    row["gap_jpy"] = quota - row["expected_jpy"]
    row["booked_attainment"] = (row["booked_jpy"] / quota) if quota else None
    row["expected_attainment"] = (row["expected_jpy"] / quota) if quota else None
    return row


def build_summary(inputs: dict) -> dict:
    as_of = inputs["as_of"]
    fx = inputs["fx"]
    booked = inputs["booked"]
    deals = []
    for deal in inputs["deals"]:
        row = dict(deal)
        row["close_date"] = row.get("close_date") or ""
        row["quarter"] = row.get("quarter") or quarter_of(row["close_date"])
        row["amount_jpy"] = yen(row.get("amount_jpy"))
        row["stage"] = row.get("stage") or ""
        row["rep"] = row.get("rep") or ""
        deals.append(row)

    enriched = []
    for deal in deals:
        row = dict(deal)
        row.update(assess_deal(deal, as_of))
        enriched.append(row)

    q4 = [deal for deal in enriched if deal["quarter"] == "2026-Q4" and deal["stage"] not in CLOSED_STAGES]
    q1 = [deal for deal in enriched if deal["quarter"] == "2027-Q1" and deal["stage"] not in CLOSED_STAGES]
    q4.sort(key=lambda deal: (-deal["amount_jpy"], deal["account"]))
    q1.sort(key=lambda deal: (-deal["amount_jpy"], deal["account"]))

    booked_jpy = sum(line["amount_jpy"] for line in booked)
    commit_face = sum(deal["commit_face_jpy"] for deal in q4)
    weighted = sum(deal["weighted_jpy"] for deal in q4)
    commit_case = booked_jpy + commit_face
    expected = booked_jpy + weighted
    target = inputs["team_target_jpy"]

    upside_deals = [deal for deal in q4 if deal["director_call"] == "Upside"]
    ambition_deals = [deal for deal in q4 if deal["director_call"] == "Ambition"]
    upside_jpy = sum(deal["amount_jpy"] for deal in upside_deals)
    ambition_jpy = sum(deal["amount_jpy"] for deal in ambition_deals)

    def public_deal(deal: dict) -> dict:
        keep = (
            "opp_name", "opp_id", "opp_url", "account", "rep", "amount_jpy", "director_amount_jpy",
            "amount_note", "stage", "close_date", "quarter", "sf_forecast_strength",
            "director_call", "champion", "economic_buyer", "process", "pricing",
            "next_step", "next_step_date", "gong_last_activity", "as_of",
            "unassessed", "pushed_from_q4", "forecast_label", "forecast_display",
            "weight_pct", "in_forecast", "weighted_jpy", "commit_face_jpy",
            "exclusion", "flags", "mismatch", "checks_true", "checks_unknown",
            "checks_label", "expired",
            "created", "sf_last_activity", "score", "competitor", "risks",
            "evidence", "action", "activities", "gong", "email", "director_p",
            "prev", "prev_close_date", "changed_since_monday", "amount_usd",
        )
        deal = dict(deal)
        deal["changed_since_monday"] = _changed_since_monday(deal)
        deal["amount_usd"] = usd_from_jpy(deal.get("amount_jpy") or 0, fx)
        return {key: deal.get(key) for key in keep}

    rep_rows = {
        row["rep"]: _blank_rep(row["rep"], row["quota_jpy"], row["note"])
        for row in inputs["reps"]
    }
    carried = _blank_rep(inputs["carried"]["name"], inputs["carried"]["quota_jpy"], inputs["carried"]["note"])
    carried["credit_rep"] = inputs["carried"]["credit_rep"]

    for line in booked:
        bucket = carried if line["quota_line"] == "carried" or line["rep"] not in rep_rows else rep_rows[line["rep"]]
        bucket["booked_jpy"] += line["amount_jpy"]

    for deal in q4:
        bucket = rep_rows.get(deal["rep"])
        if bucket is None:
            continue
        bucket["open_pipeline_jpy"] += deal["amount_jpy"]
        bucket["open_count"] += 1
        bucket["commit_case_jpy"] += deal["commit_face_jpy"]
        bucket["expected_jpy"] += deal["weighted_jpy"]
        if deal["expired"]:
            bucket["expired_count"] += 1
        if deal["in_forecast"]:
            bucket["in_forecast_count"] += 1
        if deal["director_call"] == "Upside":
            bucket["upside_jpy"] += deal["amount_jpy"]
        if deal["director_call"] == "Ambition":
            bucket["ambition_jpy"] += deal["amount_jpy"]

    reps_out = [_close_rep(rep_rows[row["rep"]]) for row in inputs["reps"]]
    carried_out = _close_rep(carried)

    rep_booked = sum(row["booked_jpy"] for row in reps_out)
    q1_total = sum(deal["amount_jpy"] for deal in q1)
    pushed = [deal for deal in q1 if deal.get("pushed_from_q4")]

    def month_key(close_date: str) -> str:
        return close_date[:7] if close_date else ""

    months = {}
    for deal in q1:
        key = month_key(deal["close_date"])
        slot = months.setdefault(key, {"month": key, "deal_count": 0, "pipeline_jpy": 0})
        slot["deal_count"] += 1
        slot["pipeline_jpy"] += deal["amount_jpy"]

    q1_by_rep = []
    for row in inputs["reps"]:
        owned = [deal for deal in q1 if deal["rep"] == row["rep"]]
        q1_by_rep.append({
            "rep": row["rep"],
            "quota_jpy": row["quota_jpy"],
            "pipeline_jpy": sum(deal["amount_jpy"] for deal in owned),
            "deal_count": len(owned),
            "pushed_from_q4_jpy": sum(deal["amount_jpy"] for deal in owned if deal.get("pushed_from_q4")),
            "pushed_from_q4_count": sum(1 for deal in owned if deal.get("pushed_from_q4")),
        })

    booked_out = []
    for line in booked:
        booked_out.append({
            **line,
            "amount_usd": usd_from_jpy(line["amount_jpy"], fx),
        })

    in_forecast_count = sum(1 for deal in q4 if deal["in_forecast"])
    unknown_count = sum(1 for deal in q4 if "3-of-4 unknown" in deal["flags"])
    expired_count = sum(1 for deal in q4 if deal["expired"])
    expired_jpy = sum(deal["amount_jpy"] for deal in q4 if deal["expired"])

    headline = {
        "target_jpy": target,
        "booked_jpy": booked_jpy,
        "commit_case_jpy": commit_case,
        "expected_jpy": expected,
        "target_usd": usd_from_jpy(target, fx),
        "booked_usd": usd_from_jpy(booked_jpy, fx),
        "commit_case_usd": usd_from_jpy(commit_case, fx),
        "expected_usd": usd_from_jpy(expected, fx),
        "booked_pct_of_target": booked_jpy / target if target else None,
        "commit_pct_of_target": commit_case / target if target else None,
        "expected_pct_of_target": expected / target if target else None,
        "gap_commit_jpy": target - commit_case,
        "gap_expected_jpy": target - expected,
        "in_forecast_deal_count": in_forecast_count,
        "unknown_3of4_count": unknown_count,
        "expired_count": expired_count,
        "expired_jpy": expired_jpy,
        "open_pipeline_jpy": sum(deal["amount_jpy"] for deal in q4),
        "open_pipeline_count": len(q4),
    }

    return {
        "as_of": as_of,
        "calculated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "period": inputs["period"],
        "fx_jpy_per_usd": fx,
        "spec": "jake-2026-12-02",
        "warnings": inputs["warnings"],
        "method": {
            "gate": "In the forecast only when the close date is on or after as-of, the stage is later than Qualified, at least 3 of Champion, Economic Buyer, Process and Pricing/T&Cs are true, and Salesforce strength is Commit, Strong or Feeling Lucky.",
            "unknown": "A missing boolean stays unknown. The gate is unknown when the known answers could still go either way. Three trues already pass. Too few trues to reach 3, even if every unknown were true, is out.",
            "weights_pct": WEIGHT_PCT,
            "commit_case": "Booked plus the face value of in-forecast Commit deals.",
            "expected": "Weighted forecast: Booked plus amount times weight for every in-forecast deal.",
            "not_forecast": "Director Upside and Ambition. They are never in the headline.",
            "expired": "Close date before as-of is flagged expired close date and left out of the forecast until re-dated.",
            "amounts": "Salesforce amount_jpy. director_amount_jpy and director_upside_option_jpy are used only by director-call mode.",
            "fx": f"USD at ¥{fx} = $1.",
            "attainment": "Rep attainment is booked against the sum of the five rep quotas. Team attainment is booked against the team target, which includes the carried line.",
        },
        "headline": headline,
        "attainment": {
            "rep_quota_jpy": inputs["rep_quota_jpy"],
            "rep_booked_jpy": rep_booked,
            "rep_attainment": (rep_booked / inputs["rep_quota_jpy"]) if inputs["rep_quota_jpy"] else None,
            "team_target_jpy": target,
            "team_booked_jpy": booked_jpy,
            "team_attainment": (booked_jpy / target) if target else None,
            "carried_quota_jpy": inputs["carried"]["quota_jpy"],
            "carried_booked_jpy": carried_out["booked_jpy"],
        },
        "not_forecast": {
            "label": "not forecast",
            "upside_jpy": upside_jpy,
            "upside_usd": usd_from_jpy(upside_jpy, fx),
            "upside_deals": [public_deal(deal) for deal in upside_deals],
            "ambition_jpy": ambition_jpy,
            "ambition_usd": usd_from_jpy(ambition_jpy, fx),
            "ambition_deals": [public_deal(deal) for deal in ambition_deals],
        },
        "director_call_crosscheck": director_ladder(deals, booked, target),
        "reps": reps_out,
        "carried": carried_out,
        "q4_deals": [public_deal(deal) for deal in q4],
        "q1": {
            "pipeline_jpy": q1_total,
            "pipeline_usd": usd_from_jpy(q1_total, fx),
            "deal_count": len(q1),
            "coverage_vs_q4_target": (q1_total / target) if target else None,
            "coverage_note": "Q1 2027 quotas are not in quotas.json. Coverage divides Q1 pipeline by the Q4 team target as a stand-in.",
            "pushed_from_q4_jpy": sum(deal["amount_jpy"] for deal in pushed),
            "pushed_from_q4_count": len(pushed),
            "by_rep": q1_by_rep,
            "by_month": [months[key] for key in sorted(months)],
            "deals": [public_deal(deal) for deal in q1],
        },
        "booked": booked_out,
        "open_pipeline_jpy": headline["open_pipeline_jpy"],
        "open_pipeline_count": headline["open_pipeline_count"],
        "changes": _changes(q4, enriched),
        "q4_by_month": _q4_months(q4),
        "activity": inputs.get("activity"),
    }


def _q4_months(deals: list) -> list:
    months = {}
    for deal in deals:
        key = (deal.get("close_date") or "")[:7]
        slot = months.setdefault(key, {
            "month": key,
            "deal_count": 0,
            "open_jpy": 0,
            "commit_face_jpy": 0,
            "weighted_jpy": 0,
            "expired": False,
        })
        slot["deal_count"] += 1
        slot["open_jpy"] += deal.get("amount_jpy") or 0
        slot["commit_face_jpy"] += deal.get("commit_face_jpy") or 0
        slot["weighted_jpy"] += deal.get("weighted_jpy") or 0
        if deal.get("expired"):
            slot["expired"] = True
    return [months[key] for key in sorted(months)]


def _changes(q4: list, all_deals: list) -> dict:
    movement = _movement(q4)
    movement["new_unassessed"] = [
        {"account": deal["account"], "rep": deal["rep"], "amount_jpy": deal["amount_jpy"]}
        for deal in q4 if deal.get("unassessed")
    ]
    movement["pushed_since_monday"] = [
        {
            "account": deal["account"],
            "rep": deal["rep"],
            "amount_jpy": deal["amount_jpy"],
            "from": deal.get("prev_close_date"),
            "to": deal.get("close_date"),
        }
        for deal in all_deals if deal.get("prev_close_date")
    ]
    return movement


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Write data/summary.json from the pipeline JSON inputs.")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path(__file__).resolve().parent / "data",
        help="Directory containing deals.json, booked.json and quotas.json",
    )
    args = parser.parse_args(argv)
    summary = build_summary(load_inputs(args.data_dir))
    out = args.data_dir / "summary.json"
    out.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    headline = summary["headline"]
    cross = summary["director_call_crosscheck"]
    print(f"Wrote {out}")
    print(
        "New spec  "
        f"target {headline['target_jpy']}  "
        f"booked {headline['booked_jpy']}  "
        f"commit {headline['commit_case_jpy']}  "
        f"expected {headline['expected_jpy']}"
    )
    print(
        "Director  "
        f"booked {cross['booked_jpy']}  "
        f"commit {cross['commit_jpy']}  "
        f"expected {cross['expected_jpy']}  "
        f"upside {cross['upside_jpy']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
