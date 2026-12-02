#!/usr/bin/env python3
"""Contract tests for the sales-intelligence snapshot."""

import json
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_hub  # noqa: E402

SUMMARY = json.loads(
    (Path(__file__).resolve().parent.parent / "data" / "summary.json").read_text(encoding="utf-8")
)


class HubTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hub = build_hub.build(SUMMARY)

    def test_schema_and_windows(self):
        hub = self.hub
        self.assertEqual(hub["schema"], "ca-japan.sales-intelligence.v1")
        self.assertEqual(hub["as_of"], "2026-12-01")
        self.assertEqual(hub["meetings"]["week"]["start"], "2026-11-30")
        self.assertEqual(hub["meetings"]["week"]["end"], "2026-12-06")
        self.assertEqual(hub["meetings"]["month"]["start"], "2026-12-01")
        self.assertEqual(hub["meetings"]["month"]["end"], "2026-12-31")

    def test_week_and_month_membership(self):
        week = {row["account"] for row in self.hub["meetings"]["week"]["meetings"]}
        month = {row["account"] for row in self.hub["meetings"]["month"]["meetings"]}
        self.assertIn("NOVARCA Inc.", week)
        self.assertIn("NOVARCA Inc.", month)
        self.assertTrue(any("Milbon" in name for name in week))
        self.assertFalse(any("Milbon" in name for name in month))
        self.assertTrue(any("Fujikyuko" in name for name in month))
        self.assertFalse(any("Fujikyuko" in name for name in week))
        self.assertEqual(
            self.hub["meetings"]["week"]["count"],
            len(self.hub["meetings"]["week"]["meetings"]),
        )

    def test_director_ladder_matches_crosscheck(self):
        cross = SUMMARY["director_call_crosscheck"]
        director = self.hub["headline"]["director"]
        self.assertEqual(director["expected_jpy"], cross["expected_jpy"])
        self.assertEqual(director["commit_jpy"], cross["commit_jpy"])
        self.assertEqual(director["upside_jpy"], cross["upside_jpy"])
        self.assertEqual(director["target_jpy"], cross["target_jpy"])
        self.assertEqual(director["gap_expected_jpy"], cross["target_jpy"] - cross["expected_jpy"])
        grouped = {group["call"]: group for group in self.hub["director_calls"]["groups"]}
        commit_names = {row["account"] for row in grouped["Commit"]["deals"]}
        self.assertEqual(commit_names, {"inglewood Co., Ltd.", "Shiba Park Hotel"})
        self.assertEqual(sum(row["amount_jpy"] for row in grouped["Commit"]["deals"]), 10_000_000)
        self.assertEqual(sum(row["amount_jpy"] for row in grouped["Most likely"]["deals"]), 16_600_000)
        upside = grouped["Upside"]["deals"]
        self.assertEqual(sum(row["amount_jpy"] for row in upside), 14_000_000)
        self.assertTrue(any(row.get("synthetic") for row in upside))

    def test_spec_is_separate_from_the_ladder(self):
        spec = self.hub["headline"]["spec"]
        self.assertEqual(spec["in_forecast_deal_count"], 0)
        self.assertEqual(spec["expected_jpy"], spec["booked_jpy"])
        self.assertNotEqual(spec["expected_jpy"], self.hub["headline"]["director"]["expected_jpy"])

    def test_trials_quote_the_record(self):
        by_account = {}
        for row in self.hub["trials"]:
            by_account.setdefault(row["account"], row)
        self.assertIn("JGC HOLDINGS CORPORATION", by_account)
        self.assertIn("Shiba Park Hotel", by_account)
        self.assertIn("inglewood Co., Ltd.", by_account)
        deals = {deal["opp_name"]: deal for deal in SUMMARY["q4_deals"]}
        for row in self.hub["trials"]:
            deal = deals[row["opp_name"]]
            blob = " ".join(deal.get(field) or "" for field in ("evidence", "next_step", "action"))
            self.assertIn(row["note"], blob)
            self.assertTrue(row["note"])

    def test_alerts_cover_expired_and_amount_gaps(self):
        titles = [row["title"] for row in self.hub["alerts"]]
        self.assertTrue(any("CARTA ZERO" in title for title in titles))
        self.assertTrue(any("Asahi Broadcasting" in title for title in titles))
        self.assertTrue(any(title.startswith("inglewood") and "amount differs" in title for title in titles))
        self.assertTrue(any(title.startswith("【Tier 2 - Manufacturing】BYD") or "BYD Auto" in title for title in titles))
        highs = [row for row in self.hub["alerts"] if row["severity"] == "high"]
        self.assertEqual(highs, sorted(highs, key=lambda row: -(row["amount_jpy"] or 0)))
        kinds = {row["kind"] for row in self.hub["alerts"]}
        self.assertIn("no_gong", kinds)
        self.assertIn("spec_gate", kinds)
        self.assertNotIn("3-of-4 unknown", " ".join(titles))

    def test_feed_is_dated_and_sourced(self):
        dates = [row["date"] for row in self.hub["feed"]]
        self.assertEqual(dates, sorted(dates, reverse=True))
        self.assertTrue(any(row["kind"] == "gong" and row["source"] == "gong" for row in self.hub["feed"]))
        self.assertTrue(any(row["kind"] == "meeting" and "NOVARCA" in row["title"] for row in self.hub["feed"]))
        self.assertTrue(any(row["kind"] == "booked" and "PlatinumGames" in row["title"] for row in self.hub["feed"]))
        for row in self.hub["feed"]:
            date.fromisoformat(row["date"])
            if row["deal_key"]:
                self.assertIn(row["deal_key"], self.hub["deals"])

    def test_younkyung_likely_attainment(self):
        youn = next(row for row in self.hub["reps"] if row["rep_short"] == "Younkyung")
        self.assertEqual(youn["likely_jpy"], 24_400_000)
        self.assertAlmostEqual(youn["likely_attainment"], 24_400_000 / 6_750_000)

    def test_listening_is_not_pretended(self):
        listening = next(row for row in self.hub["connectors"] if row["id"] == "meltwater_listening")
        self.assertEqual(listening["state"], "not_connected")

    def test_activity_week_and_month(self):
        activity = self.hub["activity"]
        current = next(row for row in activity["weeks"] if row["current"])
        self.assertEqual(current["start"], "2026-11-30")
        self.assertEqual(current["meetings_booked"], 1)
        self.assertEqual(current["sqls"], 0)
        prior = next(row for row in activity["weeks"] if row["start"] == "2026-11-23")
        self.assertEqual(prior["meetings_booked"], 9)
        self.assertEqual(prior["sqls"], 7)
        self.assertGreater(prior["pipeline_jpy"], 0)
        november = next(row for row in activity["months"] if row["start"] == "2026-11-01")
        self.assertGreater(november["meetings_booked"], 0)
        self.assertGreater(november["sqls"], 0)
        counted = [
            row for row in activity["meetings"]
            if not row["inbound"] and "2026-11-30" <= row["booked_date"] <= "2026-12-06"
        ]
        self.assertEqual(activity["week"]["meetings_booked"], len(counted))
        self.assertTrue(any(row["inbound"] for row in activity["meetings"]))

    def test_week_bounds_helper(self):
        self.assertEqual(build_hub.week_bounds(date(2026, 12, 1)), (date(2026, 11, 30), date(2026, 12, 6)))


if __name__ == "__main__":
    unittest.main()
