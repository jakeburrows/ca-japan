#!/usr/bin/env python3
"""Seed validation and the 2 Dec 2026 forecast rules."""

import json
import unittest
from pathlib import Path

import calc

ROOT = Path(__file__).resolve().parent


class SeedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = calc.load_inputs(ROOT / "data")
        cls.summary = calc.build_summary(cls.inputs)

    def test_director_ladder_matches_30_nov(self):
        cross = self.summary["director_call_crosscheck"]
        self.assertEqual(cross["booked_jpy"], 25_836_364)
        self.assertEqual(cross["commit_jpy"], 35_836_364)
        self.assertEqual(cross["expected_jpy"], 52_436_364)
        self.assertEqual(cross["upside_jpy"], 66_436_364)
        self.assertEqual(cross["target_jpy"], 71_235_275)
        self.assertEqual(cross["gigo_option_jpy"], 800_000)
        self.assertEqual(cross["commit_incremental_jpy"], 10_000_000)
        self.assertEqual(cross["likely_incremental_jpy"], 16_600_000)
        self.assertEqual(cross["upside_incremental_jpy"], 14_000_000)
        self.assertEqual(round(cross["booked_jpy"] / 1e6, 1), 25.8)
        self.assertEqual(round(cross["commit_jpy"] / 1e6, 1), 35.8)
        self.assertEqual(round(cross["expected_jpy"] / 1e6, 1), 52.4)
        self.assertEqual(round(cross["upside_jpy"] / 1e6, 1), 66.4)
        self.assertEqual(round(cross["target_jpy"] / 1e6, 1), 71.2)

    def test_new_spec_headline_on_seed(self):
        headline = self.summary["headline"]
        self.assertEqual(headline["target_jpy"], 71_235_275)
        self.assertEqual(headline["booked_jpy"], 25_836_364)
        # Every open deal is 3-of-4 unknown, so nothing is weighted in.
        self.assertEqual(headline["commit_case_jpy"], 25_836_364)
        self.assertEqual(headline["expected_jpy"], 25_836_364)
        self.assertEqual(headline["in_forecast_deal_count"], 0)
        self.assertEqual(headline["unknown_3of4_count"], 35)
        self.assertEqual(headline["expired_count"], 2)
        self.assertEqual(headline["expired_jpy"], 19_600_000)
        self.assertEqual(self.summary["not_forecast"]["label"], "not forecast")
        self.assertEqual(self.summary["not_forecast"]["upside_jpy"], 13_200_000)
        self.assertEqual(self.summary["not_forecast"]["ambition_jpy"], 0)
        self.assertEqual(len(self.summary["not_forecast"]["upside_deals"]), 3)

    def test_salesforce_amounts_not_director_overrides(self):
        by_name = {deal["opp_name"]: deal for deal in self.summary["q4_deals"]}
        byd = by_name["【Tier 2 - Manufacturing】BYD Auto Japan - PR"]
        inglewood = by_name["inglewood Co., Ltd. -"]
        gigo = by_name["GENDA GiGO Entertainment Inc -"]
        self.assertEqual(byd["amount_jpy"], 10_800_000)
        self.assertEqual(byd["director_amount_jpy"], 10_000_000)
        self.assertEqual(inglewood["amount_jpy"], 6_800_000)
        self.assertEqual(inglewood["director_amount_jpy"], 6_000_000)
        self.assertEqual(gigo["amount_jpy"], 1_200_000)
        self.assertEqual(self.summary["open_pipeline_jpy"], 146_840_000)
        self.assertEqual(self.summary["open_pipeline_count"], 35)

    def test_unknown_booleans_are_not_guessed(self):
        for deal in self.inputs["deals"]:
            self.assertIsNone(deal["champion"])
            self.assertIsNone(deal["economic_buyer"])
            self.assertIsNone(deal["process"])
            self.assertIsNone(deal["pricing"])
        for deal in self.summary["q4_deals"]:
            self.assertEqual(deal["forecast_label"], "Unknown")
            self.assertIn("3-of-4 unknown", deal["flags"])
            self.assertFalse(deal["in_forecast"])
            self.assertEqual(deal["weighted_jpy"], 0)

    def test_expired_close_dates(self):
        expired = [deal for deal in self.summary["q4_deals"] if deal["expired"]]
        names = sorted(deal["account"] for deal in expired)
        self.assertEqual(names, ["Asahi Broadcasting Corporation", "CARTA ZERO INC."])
        for deal in expired:
            self.assertIn("expired close date", deal["flags"])
            self.assertEqual(deal["close_date"], "2026-11-30")
            self.assertFalse(deal["in_forecast"])
            self.assertEqual(deal["forecast_display"], "Expired close date")

    def test_attainment_bases(self):
        attainment = self.summary["attainment"]
        self.assertEqual(attainment["rep_quota_jpy"], 43_609_500)
        self.assertEqual(attainment["rep_booked_jpy"], 24_436_364)
        self.assertEqual(attainment["team_target_jpy"], 71_235_275)
        self.assertEqual(attainment["team_booked_jpy"], 25_836_364)
        self.assertEqual(attainment["carried_quota_jpy"], 27_625_775)
        self.assertEqual(attainment["carried_booked_jpy"], 1_400_000)
        self.assertAlmostEqual(attainment["rep_attainment"], 24_436_364 / 43_609_500)
        self.assertAlmostEqual(attainment["team_attainment"], 25_836_364 / 71_235_275)

    def test_platinum_is_booked(self):
        platinum = [line for line in self.summary["booked"] if "PlatinumGames" in line["opp_name"]]
        self.assertEqual(len(platinum), 1)
        self.assertEqual(platinum[0]["amount_jpy"], 3_600_000)
        self.assertEqual(platinum[0]["stage"], "Closed Won")
        self.assertEqual(sum(line["amount_jpy"] for line in self.summary["booked"]), 25_836_364)
        self.assertEqual(len(self.summary["booked"]), 11)
        open_names = [deal["opp_name"] for deal in self.summary["q4_deals"]]
        self.assertNotIn(platinum[0]["opp_name"], open_names)

    def test_q1_pipeline(self):
        q1 = self.summary["q1"]
        self.assertEqual(q1["pipeline_jpy"], 69_400_000)
        self.assertEqual(q1["deal_count"], 16)
        self.assertEqual(q1["pushed_from_q4_jpy"], 13_200_000)
        self.assertEqual(q1["pushed_from_q4_count"], 6)
        self.assertAlmostEqual(q1["coverage_vs_q4_target"], 69_400_000 / 71_235_275)

    def test_fx_is_150(self):
        self.assertEqual(self.summary["fx_jpy_per_usd"], 150)
        self.assertEqual(self.summary["headline"]["target_usd"], 474_902)
        self.assertEqual(self.summary["headline"]["booked_usd"], 172_242)

    def test_mismatch_examples(self):
        by_name = {deal["opp_name"]: deal for deal in self.summary["q4_deals"]}
        self.assertTrue(by_name["Shiga Bank -"]["mismatch"])
        self.assertTrue(by_name["GENDA GiGO Entertainment Inc -"]["mismatch"])
        self.assertFalse(by_name["inglewood Co., Ltd. -"]["mismatch"])
        self.assertFalse(by_name["Shiba Park Hotel -"]["mismatch"])
        self.assertTrue(by_name["MSD K.K. -"]["mismatch"])
        self.assertIn("not forecast", by_name["MSD K.K. -"]["flags"])

    def test_standalone_file_inlines_every_json(self):
        import tempfile

        import build_standalone

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "pipeline-dashboard-standalone.html"
            build_standalone.build(ROOT, out)
            text = out.read_text(encoding="utf-8")
        self.assertNotIn('src="app.js"', text)
        self.assertNotIn('href="styles.css"', text)
        self.assertNotIn("export csv", text.lower())
        if "forecast explorer" in text:
            self.assertIn("2026-12-03", text)
            return
        self.assertNotIn("http://", text)
        self.assertNotIn("https://", text)
        for element_id in ("data-deals", "data-booked", "data-quotas", "data-summary"):
            self.assertIn(f'id="{element_id}"', text)
        start = text.index('<script type="application/json" id="data-summary">')
        start = text.index(">", start) + 1
        end = text.index("</script>", start)
        summary = json.loads(text[start:end])
        self.assertEqual(summary["headline"]["booked_jpy"], 25_836_364)
        self.assertEqual(summary["headline"]["target_jpy"], 71_235_275)
        self.assertIn("function render", text)

    def test_weekly_changes_and_activity_are_present(self):
        changes = self.summary["changes"]
        moved = {(row["account"], row["from"], row["to"]) for row in changes["category_changes"]}
        self.assertIn(("inglewood Co., Ltd.", "Strong", "Commit"), moved)
        self.assertIn(("Shiba Park Hotel", "Strong", "Commit"), moved)
        self.assertEqual(changes["director_call_changes"], [])
        self.assertEqual(len(changes["pushed_since_monday"]), 2)
        self.assertEqual(len(changes["new_unassessed"]), 9)
        self.assertEqual(len(self.summary["activity"]["bookings"]), 112)
        self.assertEqual(len(self.summary["activity"]["closed_lost"]), 34)
        self.assertTrue(self.summary["q4_deals"][0]["evidence"])

    def test_page_has_no_export(self):
        text = (ROOT / "index.html").read_text(encoding="utf-8")
        text += (ROOT / "app.js").read_text(encoding="utf-8")
        lowered = text.lower()
        self.assertNotIn("export csv", lowered)
        self.assertNotIn("text/csv", lowered)
        self.assertNotIn("id=csv", lowered)


class RuleTests(unittest.TestCase):
    AS_OF = "2026-12-01"

    def deal(self, **overrides):
        base = {
            "opp_name": "Example",
            "account": "Example",
            "rep": "Norihide Kaseda",
            "amount_jpy": 1_000_000,
            "stage": "Evaluate",
            "close_date": "2026-12-15",
            "sf_forecast_strength": "Commit",
            "director_call": "Commit",
            "champion": True,
            "economic_buyer": True,
            "process": True,
            "pricing": True,
        }
        base.update(overrides)
        return calc.assess_deal(base, self.AS_OF)

    def test_commit_strong_and_feeling_lucky_weights(self):
        commit = self.deal()
        self.assertTrue(commit["in_forecast"])
        self.assertEqual(commit["forecast_label"], "Commit")
        self.assertEqual(commit["weight_pct"], 85)
        self.assertEqual(commit["weighted_jpy"], 850_000)
        self.assertEqual(commit["commit_face_jpy"], 1_000_000)

        strong = self.deal(sf_forecast_strength="Strong", director_call="Most likely")
        self.assertEqual(strong["weight_pct"], 65)
        self.assertEqual(strong["weighted_jpy"], 650_000)
        self.assertEqual(strong["commit_face_jpy"], 0)
        self.assertFalse(strong["mismatch"])

        lucky = self.deal(sf_forecast_strength="Feeling Lucky", director_call="Feeling lucky")
        self.assertEqual(lucky["weight_pct"], 20)
        self.assertEqual(lucky["weighted_jpy"], 200_000)
        self.assertFalse(lucky["mismatch"])

    def test_under_three_and_qualified_are_out(self):
        short = self.deal(champion=True, economic_buyer=False, process=False, pricing=False)
        self.assertFalse(short["in_forecast"])
        self.assertEqual(short["forecast_label"], "Out")
        self.assertEqual(short["exclusion"], "under 3-of-4")
        self.assertEqual(short["weighted_jpy"], 0)

        qualified = self.deal(stage="Qualified")
        self.assertFalse(qualified["in_forecast"])
        self.assertEqual(qualified["exclusion"], "qualified or earlier stage")

    def test_unknown_is_not_a_guess(self):
        ambiguous = self.deal(champion=True, economic_buyer=True, process=None, pricing=None)
        self.assertEqual(ambiguous["forecast_label"], "Unknown")
        self.assertIn("3-of-4 unknown", ambiguous["flags"])
        self.assertFalse(ambiguous["in_forecast"])
        self.assertIsNone(ambiguous["weight_pct"])

        proven = self.deal(pricing=None)
        self.assertTrue(proven["in_forecast"])
        self.assertNotIn("3-of-4 unknown", proven["flags"])
        self.assertEqual(proven["checks_true"], 3)

        impossible = self.deal(champion=True, economic_buyer=None, process=False, pricing=False)
        self.assertEqual(impossible["forecast_label"], "Out")
        self.assertNotIn("3-of-4 unknown", impossible["flags"])

    def test_expired_is_excluded_even_when_the_gate_passes(self):
        expired = self.deal(close_date="2026-11-30")
        self.assertIn("expired close date", expired["flags"])
        self.assertFalse(expired["in_forecast"])
        self.assertEqual(expired["weighted_jpy"], 0)
        self.assertEqual(expired["commit_face_jpy"], 0)
        self.assertEqual(expired["forecast_display"], "Expired close date")

    def test_upside_and_ambition_stay_out_of_forecast(self):
        upside = self.deal(director_call="Upside", sf_forecast_strength="Strong")
        self.assertFalse(upside["in_forecast"])
        self.assertIn("not forecast", upside["flags"])
        self.assertEqual(upside["forecast_display"], "Upside · not forecast")
        self.assertEqual(upside["weighted_jpy"], 0)

        ambition = self.deal(director_call="Ambition")
        self.assertFalse(ambition["in_forecast"])
        self.assertEqual(ambition["forecast_display"], "Ambition · not forecast")

    def test_mismatch_against_salesforce_strength(self):
        self.assertTrue(self.deal(director_call="Most likely", sf_forecast_strength="Commit")["mismatch"])
        self.assertFalse(self.deal(director_call="Commit", sf_forecast_strength="Commit")["mismatch"])
        self.assertTrue(self.deal(director_call="Upside", sf_forecast_strength="Strong")["mismatch"])

    def test_headline_math_keeps_upside_out(self):
        def row(name, amount, strength, call, stage="Evaluate", close="2026-12-20", checks=True):
            value = True if checks is True else checks
            return {
                "opp_name": name,
                "account": name,
                "rep": "Norihide Kaseda",
                "amount_jpy": amount,
                "stage": stage,
                "close_date": close,
                "sf_forecast_strength": strength,
                "director_call": call,
                "champion": value,
                "economic_buyer": value,
                "process": value,
                "pricing": value,
            }

        inputs = {
            "as_of": self.AS_OF,
            "fx": 150,
            "period": "2026-Q4",
            "reps": [{"rep": "Norihide Kaseda", "quota_jpy": 10_000_000, "note": ""}],
            "carried": {"name": "Carried quota", "quota_jpy": 0, "credit_rep": "Jake Burrows", "note": ""},
            "team_target_jpy": 10_000_000,
            "rep_quota_jpy": 10_000_000,
            "warnings": [],
            "booked": [{
                "opp_name": "Won",
                "account": "Won",
                "rep": "Norihide Kaseda",
                "amount_jpy": 2_000_000,
                "stage": "Closed Won",
                "close_date": "2026-10-01",
                "impact_date": "2026-10-01",
                "quota_line": "rep",
                "as_of": self.AS_OF,
                "note": "",
            }],
            "deals": [
                row("Commit deal", 1_000_000, "Commit", "Commit"),
                row("Strong deal", 1_000_000, "Strong", "Most likely"),
                row("Lucky deal", 1_000_000, "Feeling Lucky", "Feeling lucky"),
                row("Upside deal", 5_000_000, "Strong", "Upside"),
                row("Ambition deal", 7_000_000, "Commit", "Ambition"),
                row("Expired", 4_000_000, "Commit", "Commit", close="2026-11-01"),
                row("Qualified", 3_000_000, "Commit", "Commit", stage="Qualified"),
                row("Unknown", 9_000_000, "Commit", "Commit", checks=None),
            ],
        }
        summary = calc.build_summary(inputs)
        headline = summary["headline"]
        self.assertEqual(headline["booked_jpy"], 2_000_000)
        self.assertEqual(headline["commit_case_jpy"], 3_000_000)
        self.assertEqual(headline["expected_jpy"], 3_700_000)
        self.assertEqual(summary["not_forecast"]["upside_jpy"], 5_000_000)
        self.assertEqual(summary["not_forecast"]["ambition_jpy"], 7_000_000)
        self.assertEqual(headline["in_forecast_deal_count"], 3)
        self.assertNotEqual(headline["commit_case_jpy"], summary["not_forecast"]["upside_jpy"])


if __name__ == "__main__":
    unittest.main()
