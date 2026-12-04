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


class SnapshotMapTests(unittest.TestCase):
    """Synthetic rows only. The mapping matches sf_to_rows.py / refresh.py."""

    NOW = "2026-12-04T12:00:00+09:00"

    def setUp(self):
        import tempfile

        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.snapshot = self.tmp / "snapshot"
        self.data = self.tmp / "data"
        self.snapshot.mkdir()
        self.data.mkdir()
        quotas = json.loads((ROOT / "data" / "quotas.json").read_text(encoding="utf-8"))
        (self.data / "quotas.json").write_text(json.dumps(quotas), encoding="utf-8")
        (self.data / "deals.json").write_text(json.dumps({
            "as_of": "2026-12-01",
            "deals": [{
                "opp_name": "Example Kept",
                "account": "Example Kept",
                "rep": "Ayumi Mantoku",
                "amount_jpy": 1000000,
                "stage": "Evaluate",
                "close_date": "2026-12-01",
                "sf_forecast_strength": "Commit",
                "director_call": "Commit",
                "director_amount_jpy": 900000,
                "champion": True,
                "economic_buyer": True,
                "process": True,
                "pricing": None,
                "evidence": "Director note stays",
                "next_step": "old next step",
            }],
        }), encoding="utf-8")
        (self.data / "booked.json").write_text(json.dumps({
            "as_of": "2026-12-01",
            "lines": [{
                "opp_name": "Example Already Booked",
                "account": "Example Already Booked",
                "rep": "Norihide Kaseda",
                "amount_jpy": 500000,
                "stage": "Closed Won",
                "close_date": "2026-10-02",
                "impact_date": "2026-10-02",
                "quota_line": "rep",
                "as_of": "2026-12-01",
            }],
        }), encoding="utf-8")
        (self.data / "activity.json").write_text('{"as_of":"2026-12-01","bookings":[["keep"]]}\n', encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def manifest(self, pulled_at=None, sf_ok=True):
        payload = {"pulled_at": pulled_at or self.NOW, "sf_ok": sf_ok}
        (self.snapshot / "manifest.json").write_text(json.dumps(payload), encoding="utf-8")

    def write_opps(self, rows):
        import csv

        header = [
            "opp_id", "opp_name", "account", "owner", "stage", "acv_jpy", "close_date",
            "forecast_category", "last_activity_date", "next_step", "opp_url", "type",
        ]
        with (self.snapshot / "sf_opps.csv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=header)
            writer.writeheader()
            for row in rows:
                writer.writerow(row)

    def row(self, **overrides):
        base = {
            "opp_id": "006EXAMPLE",
            "opp_name": "Example Kept",
            "account": "Example Kept",
            "owner": "Ayumi Mantoku",
            "stage": "Evaluate",
            "acv_jpy": "2500000",
            "close_date": "2026-12-15",
            "forecast_category": "Commit",
            "last_activity_date": "2026-12-02",
            "next_step": "new next step",
            "opp_url": "https://example.invalid/kept",
            "type": "New Business",
        }
        base.update(overrides)
        return base

    def mapped(self):
        import refresh_from_snapshot

        refresh_from_snapshot.apply_snapshot(self.snapshot, self.data, refresh_from_snapshot.parse_time(self.NOW))
        deals = json.loads((self.data / "deals.json").read_text(encoding="utf-8"))
        booked = json.loads((self.data / "booked.json").read_text(encoding="utf-8"))
        return deals, booked

    def test_q4_and_q1_windows(self):
        self.manifest()
        self.write_opps([
            self.row(),
            self.row(opp_id="006Q1NEW", opp_name="Example Q1", account="Example Q1", close_date="2027-02-01", stage="Commit"),
            self.row(opp_id="006Q1PUSH", opp_name="Example Pushed", account="Example Pushed", close_date="2027-01-20", stage="Qualified", owner="Yuji Sasaki"),
            self.row(opp_id="006EARLY", opp_name="Example September", account="Example September", close_date="2026-09-30"),
            self.row(opp_id="006LATE", opp_name="Example April", account="Example April", close_date="2027-04-01"),
            self.row(opp_id="006DISC", opp_name="Example Discovery", account="Example Discovery", stage="Discovery"),
        ])
        # The pushed deal was Q4 on the file before this pull.
        deals_path = self.data / "deals.json"
        existing = json.loads(deals_path.read_text(encoding="utf-8"))
        existing["deals"].append({
            "opp_name": "Example Pushed",
            "account": "Example Pushed",
            "rep": "Yuji Sasaki",
            "amount_jpy": 1000,
            "stage": "Qualified",
            "close_date": "2026-11-01",
            "director_call": "Upside",
        })
        deals_path.write_text(json.dumps(existing), encoding="utf-8")
        deals, _booked = self.mapped()
        by_account = {deal["account"]: deal for deal in deals["deals"]}
        self.assertEqual(deals["as_of"], "2026-12-04")
        self.assertIn("Example Kept", by_account)
        self.assertEqual(by_account["Example Kept"]["close_date"], "2026-12-15")
        self.assertIn("Example Q1", by_account)
        self.assertEqual(by_account["Example Q1"]["close_date"], "2027-02-01")
        self.assertFalse(by_account["Example Q1"]["pushed_from_q4"])
        self.assertTrue(by_account["Example Pushed"]["pushed_from_q4"])
        self.assertEqual(by_account["Example Pushed"]["director_call"], "Upside")
        self.assertEqual(by_account["Example Pushed"]["prev_close_date"], "2026-11-01")
        self.assertNotIn("Example September", by_account)
        self.assertNotIn("Example April", by_account)
        self.assertNotIn("Example Discovery", by_account)

    def test_renewals_are_excluded_and_new_wins_append_once(self):
        self.manifest()
        self.write_opps([
            self.row(),
            self.row(
                opp_id="006REN", opp_name="Example Renewal", account="Example Renewal",
                type="Renewal", stage="Evaluate", close_date="2026-11-01",
            ),
            self.row(
                opp_id="006WON", opp_name="Example New Win", account="Example New Win",
                stage="Closed Won", close_date="2026-10-20", acv_jpy="800000", owner="Norihide Kaseda",
            ),
            self.row(
                opp_id="006WONREN", opp_name="Example Won Renewal", account="Example Won Renewal",
                stage="Closed Won", type="Renewal", close_date="2026-10-21",
            ),
            self.row(
                opp_id="006DUP", opp_name="Example Already Booked", account="Example Already Booked",
                stage="Closed Won", close_date="2026-10-02", acv_jpy="500000", owner="Norihide Kaseda",
            ),
        ])
        _deals, booked = self.mapped()
        names = [line["opp_name"] for line in booked["lines"]]
        self.assertEqual(names.count("Example Already Booked"), 1)
        self.assertIn("Example New Win", names)
        self.assertNotIn("Example Won Renewal", names)
        self.assertNotIn("Example Renewal", [deal["opp_name"] for deal in _deals["deals"]])
        win = next(line for line in booked["lines"] if line["opp_name"] == "Example New Win")
        self.assertEqual(win["quota_line"], "rep")
        self.assertEqual(win["amount_jpy"], 800000)
        again, booked_again = self.mapped()
        self.assertEqual(
            [line["opp_name"] for line in booked_again["lines"]],
            [line["opp_name"] for line in booked["lines"]],
        )
        self.assertEqual(len(again["deals"]), len(_deals["deals"]))

    def test_owners_match_refresh_md_and_jake_maps_to_yuji(self):
        import re

        import refresh_from_snapshot

        text = (ROOT / "REFRESH.md").read_text(encoding="utf-8")
        match = re.search(r"Team owners: ([^.]+)\.", text)
        self.assertIsNotNone(match)
        listed = tuple(part.strip() for part in match.group(1).split(","))
        self.assertEqual(listed, refresh_from_snapshot.OWNERS)
        self.manifest()
        rows = [self.row()]
        for index, owner in enumerate(refresh_from_snapshot.OWNERS):
            rows.append(self.row(
                opp_id=f"006OWN{index}",
                opp_name=f"Example {owner}",
                account=f"Example {owner}",
                owner=owner,
                stage="Qualified",
                close_date="2026-12-20",
            ))
        rows.append(self.row(
            opp_id="006OUT", opp_name="Example Outsider", account="Example Outsider",
            owner="Pat Example", stage="Commit", close_date="2026-12-20",
        ))
        self.write_opps(rows)
        deals, _booked = self.mapped()
        by_account = {deal["account"]: deal for deal in deals["deals"]}
        self.assertNotIn("Example Outsider", by_account)
        for owner in refresh_from_snapshot.OWNERS:
            self.assertIn(f"Example {owner}", by_account)
        self.assertEqual(by_account["Example Jake Burrows"]["rep"], "Yuji Sasaki")
        self.assertEqual(by_account["Example Ayumi Mantoku"]["rep"], "Ayumi Mantoku")

    def test_director_call_stays_and_amount_updates(self):
        self.manifest()
        self.write_opps([self.row()])
        deals, _booked = self.mapped()
        kept = deals["deals"][0]
        self.assertEqual(kept["director_call"], "Commit")
        self.assertEqual(kept["director_amount_jpy"], 900000)
        self.assertEqual(kept["evidence"], "Director note stays")
        self.assertTrue(kept["champion"])
        self.assertIsNone(kept["pricing"])
        self.assertEqual(kept["amount_jpy"], 2500000)
        self.assertEqual(kept["next_step"], "new next step")
        self.assertEqual(kept["sf_last_activity"], "2026-12-02")
        self.assertFalse(kept["unassessed"])

    def test_stale_or_failed_pull_writes_nothing(self):
        import refresh_from_snapshot

        self.write_opps([self.row()])
        self.manifest(pulled_at="2026-12-03T23:59:59+09:00", sf_ok=True)
        with self.assertRaises(SystemExit) as stale:
            refresh_from_snapshot.main([
                str(self.snapshot), "--data-dir", str(self.data),
                "--now", self.NOW, "--skip-build",
            ])
        self.assertIn("more than 12 hours old", str(stale.exception))
        self.assertIn("Example Kept", (self.data / "deals.json").read_text(encoding="utf-8"))
        self.assertNotIn("2500000", (self.data / "deals.json").read_text(encoding="utf-8"))

        self.manifest(sf_ok=False)
        with self.assertRaises(SystemExit) as failed:
            refresh_from_snapshot.apply_snapshot(
                self.snapshot, self.data, refresh_from_snapshot.parse_time(self.NOW)
            )
        self.assertIn("sf_ok is false", str(failed.exception))

        # Exactly 12 hours old is still usable.
        self.manifest(pulled_at="2026-12-04T00:00:00+09:00", sf_ok=True)
        stats = refresh_from_snapshot.apply_snapshot(
            self.snapshot, self.data, refresh_from_snapshot.parse_time(self.NOW)
        )
        self.assertEqual(stats["as_of"], "2026-12-04")

    def test_optional_activity_files_and_calc(self):
        import csv

        import refresh_from_snapshot

        self.manifest()
        self.write_opps([self.row()])
        with (self.snapshot / "sf_bookings.csv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=["rep", "booked_date", "meeting_date", "account", "source", "id"])
            writer.writeheader()
            writer.writerow({
                "rep": "Younkyung Jeon",
                "booked_date": "2026-11-20",
                "meeting_date": "2026-11-25",
                "account": "Example Booking",
                "source": "Email",
                "id": "006BOOK",
            })
        with (self.snapshot / "sf_activity.csv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=[
                "opp_name", "account", "owner", "stage", "acv_jpy", "close_date",
                "forecast_category", "created", "qualified", "type",
            ])
            writer.writeheader()
            writer.writerow({
                "opp_name": "Example Created",
                "account": "Example Created",
                "owner": "Jake Burrows",
                "stage": "Qualified",
                "acv_jpy": "1500000",
                "close_date": "2026-12-18",
                "forecast_category": "Feeling Lucky",
                "created": "2026-09-15",
                "qualified": "2026-09-16",
                "type": "New Business",
            })
            writer.writerow({
                "opp_name": "Example Activity Renewal",
                "account": "Example Activity Renewal",
                "owner": "Ayumi Mantoku",
                "stage": "Evaluate",
                "acv_jpy": "900000",
                "close_date": "2026-12-18",
                "forecast_category": "Commit",
                "created": "2026-09-20",
                "qualified": "2026-09-21",
                "type": "Renewal",
            })
        refresh_from_snapshot.apply_snapshot(
            self.snapshot, self.data, refresh_from_snapshot.parse_time(self.NOW)
        )
        activity = json.loads((self.data / "activity.json").read_text(encoding="utf-8"))
        self.assertEqual(activity["bookings"], [[
            "Younkyung Jeon", "2026-11-20", "2026-11-25", "Example Booking", "Email", "006BOOK",
        ]])
        self.assertEqual(activity["opps"][0][0], "Example Created")
        self.assertEqual(activity["opps"][0][2], "Yuji Sasaki")
        self.assertEqual(len(activity["opps"]), 1)
        self.assertEqual(activity["sql_week"][0][0], "Yuji Sasaki")
        self.assertEqual(activity["sql_week"][0][2], 1)

        summary = calc.build_summary(calc.load_inputs(self.data))
        by_name = {deal["opp_name"]: deal for deal in summary["q4_deals"]}
        self.assertEqual(by_name["Example Kept"]["director_call"], "Commit")
        self.assertEqual(by_name["Example Kept"]["amount_jpy"], 2500000)
        self.assertEqual(by_name["Example Kept"]["opp_url"], "https://example.invalid/kept")

    def test_display_headers_map_and_a_missing_column_fails(self):
        """SOPs labels are not snake_case. A required column still fails with the headers found."""
        import refresh_from_snapshot

        self.manifest()
        (self.snapshot / "sf_opps.csv").write_text(
            "Opp Id,Account Name,Owner Name,Stage,ACV JPY,Close Date,Forecast Category,"
            "Last Activity Date,Next Step,Opp URL,Type\n"
            "006KEEP,Example Kept,Ayumi Mantoku,Evaluate,2500000,2026-12-15,Commit,"
            "2026-12-02,new next step,https://example.invalid/kept,New Business\n",
            encoding="utf-8",
        )
        (self.snapshot / "sf_bookings.csv").write_text(
            "Booking ID,Rep,Booked Date,Account Name,Contact Title,Source,Meeting Type\n"
            "006BOOK,Younkyung Jeon,2026-11-20,Example Booking,Director,Email,First demo\n",
            encoding="utf-8",
        )
        (self.snapshot / "sf_activity.csv").write_text(
            "Read At,Rep,Range,Prospects,Calls,Emails,Successful Calls,Bookings\n"
            "2026-12-04T12:13:00+09:00,Ayumi Mantoku,daily,3,4,5,1,1\n",
            encoding="utf-8",
        )
        deals, _booked = self.mapped()
        self.assertEqual(deals["deals"][0]["amount_jpy"], 2500000)
        self.assertEqual(deals["deals"][0]["rep"], "Ayumi Mantoku")
        activity = json.loads((self.data / "activity.json").read_text(encoding="utf-8"))
        self.assertEqual(activity["bookings"], [[
            "Younkyung Jeon", "2026-11-20", "", "Example Booking", "Email", "006BOOK",
        ]])
        self.assertEqual(activity["rep_activity_header"][0], "Read At")
        self.assertEqual(activity["rep_activity"][0]["rep"], "Ayumi Mantoku")
        self.assertEqual(activity["rep_activity"][0]["successful_calls"], "1")
        self.assertEqual(activity["rep_activity"][0]["bookings"], "1")
        # Opportunity rows already on the file are not replaced by a per-rep activity pull.
        self.assertEqual(activity["bookings"][0][3], "Example Booking")

        (self.snapshot / "sf_activity.csv").write_text("Foo,Bar\n1,2\n", encoding="utf-8")
        before = (self.data / "deals.json").read_text(encoding="utf-8")
        with self.assertRaises(SystemExit) as missing:
            refresh_from_snapshot.apply_snapshot(
                self.snapshot, self.data, refresh_from_snapshot.parse_time(self.NOW)
            )
        message = str(missing.exception)
        self.assertIn("sf_activity.csv is missing columns", message)
        self.assertIn("Headers found: Foo, Bar", message)
        self.assertEqual((self.data / "deals.json").read_text(encoding="utf-8"), before)

    def test_sops_wide_activity_and_booking_url(self):
        """Headers copied from the 12:13 JST snapshot. No other columns are required."""
        import shutil

        fixture = ROOT / "testdata" / "sops-headers"
        activity_header = (fixture / "sf_activity.csv").read_text(encoding="utf-8").splitlines()[0]
        booking_header = (fixture / "sf_bookings.csv").read_text(encoding="utf-8").splitlines()[0]
        self.assertEqual(
            activity_header,
            "rep,as_of,mtd_calls,mtd_emails,mtd_prospects,mtd_meetings_booked,"
            "today_calls,today_emails,today_prospects,today_meetings_booked",
        )
        self.assertEqual(booking_header, "rep,booked_date,meeting_date,account,opp_url")
        self.manifest()
        self.write_opps([self.row()])
        shutil.copy(fixture / "sf_activity.csv", self.snapshot / "sf_activity.csv")
        shutil.copy(fixture / "sf_bookings.csv", self.snapshot / "sf_bookings.csv")
        _deals, _booked = self.mapped()
        activity = json.loads((self.data / "activity.json").read_text(encoding="utf-8"))
        by_range = {row["range"]: row for row in activity["rep_activity"]}
        self.assertEqual(set(by_range), {"mtd", "today"})
        mtd = by_range["mtd"]
        today = by_range["today"]
        self.assertEqual(mtd["read_at"], "2026-12-04T12:13:00+09:00")
        self.assertEqual(today["read_at"], "2026-12-04T12:13:00+09:00")
        self.assertEqual(mtd["rep"], "Ayumi Mantoku")
        self.assertEqual(mtd["calls"], "10")
        self.assertEqual(mtd["emails"], "8")
        self.assertEqual(mtd["prospects"], "4")
        self.assertEqual(mtd["bookings"], "2")
        self.assertEqual(today["calls"], "1")
        self.assertEqual(today["emails"], "0")
        self.assertEqual(today["prospects"], "1")
        self.assertEqual(today["bookings"], "1")
        self.assertNotIn("successful_calls", mtd)
        self.assertNotIn("successful_calls", today)
        by_account = {row[3]: row for row in activity["bookings"]}
        self.assertEqual(by_account["Example Booking"][2], "2026-11-25")
        self.assertEqual(by_account["Example Booking"][4], "")
        self.assertEqual(by_account["Example Booking"][5], "006EXAMPLEBOOK1")
        self.assertEqual(by_account["Example Blank"][2], "2026-11-26")
        self.assertEqual(by_account["Example Blank"][5], "Yuji Sasaki|Example Blank|2026-11-21")


if __name__ == "__main__":
    unittest.main()
