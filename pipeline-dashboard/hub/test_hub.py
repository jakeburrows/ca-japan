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
        wire = self.hub["wire"]
        self.assertEqual(wire["from"], "2026-11-18")
        self.assertEqual(wire["through"], "2026-12-01")
        self.assertEqual(wire["cadence"], "hourly")
        live = json.loads((Path(__file__).resolve().parent / "data" / "live.json").read_text(encoding="utf-8"))
        self.assertEqual(wire["refreshed_label"], build_hub.refreshed_label(live["pulled_at"]))
        self.assertTrue(any(row["kind"] == "book" and row["source"] == "slack" and "TKP" in row["title"] for row in self.hub["feed"]))
        self.assertTrue(any(row["kind"] == "book" and "Kitamura" in row["title"] for row in self.hub["feed"]))
        dates = [row["date"] for row in self.hub["feed"]]
        self.assertEqual(dates, sorted(dates, reverse=True))
        self.assertGreaterEqual(dates[-1], wire["from"])
        self.assertLessEqual(dates[0], wire["through"])
        kinds = {row["kind"] for row in self.hub["feed"]}
        self.assertTrue(kinds <= {"book", "won", "pipe", "move"})
        self.assertIn("book", kinds)
        self.assertIn("won", kinds)
        self.assertIn("pipe", kinds)
        self.assertIn("move", kinds)
        self.assertTrue(any(row["kind"] == "book" and "NOVARCA" in row["title"] for row in self.hub["feed"]))
        self.assertTrue(any(row["kind"] == "won" and "PlatinumGames" in row["title"] for row in self.hub["feed"]))
        inglewood = next(row for row in self.hub["feed"] if row["kind"] == "move" and "inglewood" in row["title"])
        self.assertIn("Strong", inglewood["detail"])
        self.assertTrue(inglewood["facts"])
        self.assertTrue(any(row["kind"] == "book" and "Fujikyuko" in row["title"] and row["date"] == "2026-11-30" for row in self.hub["feed"]))
        for row in self.hub["feed"]:
            date.fromisoformat(row["date"])
            self.assertIn(row["source"], {"salesforce", "slack"})
            self.assertTrue(row["ticker"])
            self.assertTrue(row["detail"])
            self.assertTrue(row["facts"])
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

    def test_brief_names_the_gap_and_the_holds(self):
        brief = self.hub["brief"]
        director = self.hub["headline"]["director"]
        self.assertEqual(brief["days_left"], 30)
        self.assertEqual(brief["quarter_end"], "2026-12-31")
        self.assertEqual(brief["gap_jpy"], director["gap_expected_jpy"])
        self.assertLess(brief["upside_incremental_jpy"], brief["gap_jpy"])
        self.assertIn("not on the ladder", brief["sentence"])
        self.assertIn("blank", brief["aside"])
        by_account = {row["account"]: row for row in brief["moves"]}
        msd = next(row for name, row in by_account.items() if "MSD" in name)
        carta = next(row for name, row in by_account.items() if "CARTA" in name)
        hoshino = next(row for name, row in by_account.items() if "Hoshino" in name)
        byd = next(row for name, row in by_account.items() if "BYD" in name)
        self.assertEqual(msd["kind"], "add")
        self.assertEqual(msd["amount_jpy"], 6_300_000)
        self.assertEqual(carta["kind"], "add")
        self.assertEqual(carta["amount_jpy"], 10_000_000)
        self.assertEqual(hoshino["kind"], "hold")
        self.assertEqual(byd["kind"], "hold")
        self.assertEqual(byd["amount_jpy"], 10_000_000)

    def test_silence_is_ranked_by_yen(self):
        silence = self.hub["silence"]
        amounts = [row["amount_jpy"] for row in silence]
        self.assertEqual(amounts, sorted(amounts, reverse=True))
        self.assertEqual(silence[0]["kind"], "unassessed")
        self.assertEqual(silence[0]["amount_jpy"], 30_200_000)
        self.assertTrue(any(row["kind"] == "expired_close" and "CARTA ZERO" in row["title"] for row in silence))
        self.assertTrue(any(row["kind"] == "no_gong" and "BYD" in row["title"] for row in silence))
        self.assertTrue(any(row["kind"] == "inactivity" and row["account"] == "MSD K.K." for row in silence))
        hygiene_kinds = {row["kind"] for row in self.hub["hygiene"]}
        self.assertIn("amount_gap", hygiene_kinds)
        self.assertNotIn("expired_close", hygiene_kinds)

    def test_pace_uses_complete_weeks_only(self):
        pace = self.hub["pace"]
        starts = [row["start"] for row in pace["weeks"]]
        self.assertEqual(starts[0], "2026-11-23")
        self.assertEqual(len(starts), 4)
        self.assertNotIn("2026-11-30", starts)
        self.assertEqual(pace["meetings_booked"], 31)
        self.assertEqual(pace["sqls"], 16)
        self.assertEqual(pace["pushed_jpy"], 4_200_000)
        self.assertEqual([row["rep_short"] for row in pace["quiet_reps"]], ["Ayumi"])
        self.assertIn("Monday", pace["sentence"])
        self.assertIn("Ayumi", pace["sentence"])

    def test_meeting_click_carries_slack(self):
        week = {row["account"]: row for row in self.hub["meetings"]["week"]["meetings"]}
        milbon = next(row for name, row in week.items() if "Milbon" in name)
        self.assertEqual(milbon["slack"][0]["tag"], "Former Customer")
        self.assertNotIn("churn", milbon["slack"][0]["tag"].lower())
        self.assertIn("negative", milbon["slack"][0]["headline"])
        novarca = week["NOVARCA Inc."]
        self.assertEqual(novarca["slack"][0]["tag"], "Content")
        self.assertIn("Kepios", novarca["slack"][0]["ask"])
        yonex = next(row for name, row in week.items() if "YONEX" in name)
        self.assertTrue(yonex["slack"][0]["related"])
        self.assertIn("not the Japan meeting", yonex["slack"][0]["headline"])
        pia = next(row for name, row in week.items() if "Pia" in name)
        self.assertEqual(pia["slack"], [])
        self.assertEqual(self.hub["findings"], [])
        listening = next(row for row in self.hub["connectors"] if row["id"] == "meltwater_listening")
        self.assertIn("BYD Auto Japan", listening["accounts"])
        self.assertEqual(listening["state"], "not_connected")

    def test_sop_pace_by_rep(self):
        sop = self.hub["sop"]
        self.assertEqual(sop["elapsed_workdays"], 42)
        self.assertEqual([row["id"] for row in sop["metrics"]], ["prospecting", "calls", "emails", "meetings"])
        self.assertEqual(sop["metrics"][0]["pace"], 200)
        ayumi = next(row for row in sop["reps"] if row["rep"] == "Ayumi Mantoku")
        yuji = next(row for row in sop["reps"] if row["rep"] == "Yuji Sasaki")
        self.assertEqual(ayumi["metrics"]["meetings"]["done"], 0)
        self.assertEqual(ayumi["metrics"]["prospecting"]["pct"], 0)
        self.assertEqual(yuji["metrics"]["calls"]["done"], 26)
        self.assertEqual(yuji["metrics"]["emails"]["done"], 689)
        self.assertIn("Gabriel", sop["not_on_sheet"])

    def test_cajp_brief_on_the_meeting(self):
        week = self.hub["meetings"]["week"]["meetings"]
        tkp = next(row for row in week if "TKP" in row["account"])
        self.assertTrue(tkp["from_cajp"])
        self.assertIn("demo-tkp", tkp["cajp"]["demo_url"])
        self.assertIn("河内", tkp["cajp"]["contact"])
        self.assertTrue(any("ISHINOYA" in line for line in tkp["cajp"]["demo"]))
        self.assertEqual(len(tkp["cajp"]["questions"]), 4)
        month = self.hub["meetings"]["month"]["meetings"]
        fuji = next(row for row in month if "Fujikyuko" in row["account"])
        self.assertIn("中島", fuji["cajp"]["contact"])
        self.assertTrue(any("GenAI" in line for line in fuji["cajp"]["use_cases"]))
        korea = next(row for row in week if "KOREAZINC" in row["account"])
        self.assertEqual(korea["cajp"]["demo"], [])
        self.assertIsNone(korea["cajp"]["demo_url"])
        novarca = next(row for row in week if row["account"] == "NOVARCA Inc.")
        self.assertIsNone(novarca["cajp"])
        self.assertEqual(novarca["slack"][0]["tag"], "Content")
        counted = [
            row for row in self.hub["activity"]["meetings"]
            if "TKP" in row["account"]
        ]
        self.assertEqual(counted, [])

    def test_follow_ups_are_second_meetings(self):
        week = self.hub["meetings"]["week"]["meetings"]
        milbon = next(row for row in week if "Milbon" in row["account"])
        self.assertTrue(milbon["follow_up"])
        self.assertIn("First was", milbon["prep"]["brief"])
        self.assertIn("live Gong inbox was not opened", milbon["prep"]["source"])
        self.assertTrue(milbon["prep"]["questions"])
        tkp = next(row for row in week if "TKP" in row["account"])
        self.assertFalse(tkp["follow_up"])
        self.assertIsNone(tkp["prep"])
        bookings = self.hub["activity"]["meetings"]
        self.assertTrue(any(row["follow_up"] and "Milbon" in row["account"] for row in bookings))
        self.assertFalse(any(row["follow_up"] and row["meeting_date"] == min(
            item["meeting_date"] for item in bookings if "Milbon" in item["account"]
        ) and "Milbon" in row["account"] for row in bookings))

    def test_changes_since_monday_are_not_the_unassessed_list(self):
        change = self.hub["changes"]
        self.assertEqual(change["since"], "2026-11-30")
        kinds = {(row["account"], row["kind"], row["text"]) for row in change["rows"]}
        self.assertIn(("inglewood Co., Ltd.", "strength", "Strong → Commit"), kinds)
        self.assertIn(("Shiba Park Hotel", "strength", "Strong → Commit"), kinds)
        pushed = {row["account"]: row for row in change["rows"] if row["kind"] == "pushed"}
        self.assertEqual(pushed["Meiji Gakuin University"]["amount_jpy"], 2_400_000)
        self.assertEqual(pushed["Ohta's Isan Co., Ltd"]["amount_jpy"], 1_800_000)
        self.assertEqual(pushed["Meiji Gakuin University"]["text"], "2026-12-31 → 2027-03-31")
        self.assertTrue(all("プロゴルフ" not in row["account"] for row in change["rows"]))

    def test_trial_dates_come_from_the_record(self):
        by_account = {row["account"]: row for row in self.hub["trials"]}
        byd = next(row for row in self.hub["trials"] if "BYD" in row["account"])
        self.assertEqual(byd["span"]["days"], 14)
        self.assertEqual(byd["span"]["start"], "2026-11-04")
        self.assertEqual(byd["span"]["end"], "2026-11-17")
        jgc = by_account["JGC HOLDINGS CORPORATION"]
        self.assertTrue(any(mark["date"] == "2026-12-03" and mark["label"] == "Kickoff" for mark in jgc["marks"]))
        summary = self.hub["trial_summary"]
        self.assertEqual(summary["target_days"], 5)
        self.assertIsNone(summary["hours"])
        self.assertIn("not a number", summary["hours_note"])
        self.assertGreaterEqual(len(summary["known"]), 2)

    def test_feed_lines_stay_short(self):
        self.assertGreaterEqual(len(self.hub["feed"]), 8)
        self.assertLessEqual(len(self.hub["feed"]), 36)
        for row in self.hub["feed"]:
            self.assertLessEqual(len(row["ticker"]), 64)
            self.assertNotIn("Gong", row["ticker"])
            self.assertLessEqual(len(row["detail"]), 220)
        titles = " ".join(row["title"] for row in self.hub["feed"])
        self.assertNotIn("meeting", {row["kind"] for row in self.hub["feed"]})
        self.assertIn("PlatinumGames", titles)

    def test_calendar_times_come_from_each_rep(self):
        events = self.hub["calendar"]["events"]
        by_title = {row["title"]: row for row in events}
        self.assertEqual(by_title["TKP"]["start"], "15:00")
        self.assertEqual(by_title["TKP"]["rep_short"], "Norihide")
        self.assertEqual(by_title["Muninova demo"]["start"], "13:00")
        self.assertEqual(by_title["JGC kickoff"]["start"], "09:00")
        self.assertEqual(by_title["Fujikyuko demo"]["start"], "11:00")
        self.assertEqual(by_title["Fujikyuko demo"]["rep_short"], "Yuji")
        self.assertEqual(by_title["KOREAZINC"]["start"], "17:00")
        self.assertEqual(by_title["bucks"]["start"], "11:00")
        self.assertEqual(by_title["FM NACK5 review"]["start"], "16:00")
        self.assertFalse(any(row["rep_short"] == "Ayumi" for row in events))
        blob = json.dumps(self.hub["calendar"])
        self.assertNotIn("pwd", blob)
        self.assertNotIn("zoom.us", blob)
        self.assertEqual(self.hub["activity"]["window"]["from"], "2026-09-01")
        self.assertEqual(sum(1 for row in self.hub["pace_log"]["bookings"] if row["date"] == "2026-12-03"), 0)
        self.assertFalse(self.hub["pace_log"]["logged"]["prospects"])
        self.assertFalse(self.hub["pace_log"]["logged"]["calls"])
        self.assertTrue(self.hub["pace_log"]["logged"]["emails"])

    def test_register_and_q1_match_the_extract(self):
        self.assertEqual(len(self.hub["register"]), len(SUMMARY["q4_deals"]))
        inglewood = next(row for row in self.hub["register"] if row["account"] == "inglewood Co., Ltd.")
        self.assertEqual(inglewood["director_call"], "Commit")
        outlook = self.hub["q1"]
        self.assertEqual(outlook["pipeline_jpy"], 69_400_000)
        self.assertEqual(outlook["deal_count"], 16)
        self.assertEqual(outlook["strong_jpy"], 7_800_000)
        self.assertEqual(outlook["strong_count"], 4)
        self.assertEqual(outlook["pushed_jpy"], 13_200_000)
        self.assertEqual(outlook["since_monday_jpy"], 4_200_000)
        jgc = next(row for row in self.hub["trials"] if "JGC" in row["account"])
        kick = next(mark for mark in jgc["marks"] if mark["label"] == "Kickoff")
        self.assertEqual(kick["kind"], "start")
        shiba = next(row for row in self.hub["trials"] if row["account"] == "Shiba Park Hotel")
        review = next(mark for mark in shiba["marks"] if "review" in mark["label"].lower())
        self.assertEqual(review["time"], "12:00")
        self.assertEqual(review["kind"], "interim")

    def test_week_bounds_helper(self):
        self.assertEqual(build_hub.week_bounds(date(2026, 12, 1)), (date(2026, 11, 30), date(2026, 12, 6)))


class SnapshotAndStampTests(unittest.TestCase):
    def test_snapshot_overlay_keeps_director_calls_and_rejects_a_bad_pull(self):
        import csv
        import tempfile

        sys.path.insert(0, str(build_hub.ROOT.parent))
        import refresh_from_snapshot as snap

        now = snap.parse_time("2026-12-04T12:00:00+09:00")
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "manifest.json").write_text(json.dumps({
                "pulled_at": "2026-12-04T11:00:00+09:00",
                "sf_ok": True,
            }), encoding="utf-8")
            with (folder / "sf_bookings.csv").open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(
                    handle, fieldnames=["rep", "booked_date", "meeting_date", "account", "source", "id"]
                )
                writer.writeheader()
                writer.writerow({
                    "rep": "Ayumi Mantoku",
                    "booked_date": "2026-11-20",
                    "meeting_date": "2026-11-25",
                    "account": "Example Booking",
                    "source": "Email",
                    "id": "006BOOK",
                })
            summary = snap.overlay_summary(SUMMARY, folder, now)
            hub = build_hub.build(summary)
            self.assertEqual(
                hub["headline"]["director"]["expected_jpy"],
                SUMMARY["director_call_crosscheck"]["expected_jpy"],
            )
            self.assertTrue(any(
                row["kind"] == "book" and row["title"] == "Example Booking" and row["source"] == "salesforce"
                for row in hub["feed"]
            ))
            out = folder / "hub.json"
            previous_out = build_hub.OUT_PATH
            previous_publish = build_hub.publish_explorer
            build_hub.OUT_PATH = out
            build_hub.publish_explorer = lambda: None
            try:
                self.assertEqual(
                    build_hub.main(["--snapshot", str(folder), "--now", "2026-12-04T12:00:00+09:00"]),
                    0,
                )
            finally:
                build_hub.OUT_PATH = previous_out
                build_hub.publish_explorer = previous_publish
            written = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(written["salesforce_pulled_at"], "2026-12-04T11:00:00+09:00")
            (folder / "manifest.json").write_text(json.dumps({
                "pulled_at": "2026-12-03T00:00:00+09:00",
                "sf_ok": False,
            }), encoding="utf-8")
            with self.assertRaises(SystemExit) as failed:
                snap.overlay_summary(SUMMARY, folder, now)
            self.assertIn("sf_ok is false", str(failed.exception))

    def test_stamp_window_and_quiet_hour(self):
        import copy

        sys.path.insert(0, str(build_hub.ROOT))
        import stamp_wire

        tokyo_hours = {
            "2026-12-04T08:00:00+09:00": True,   # Friday 08:00
            "2026-12-04T19:00:00+09:00": True,   # Friday 19:00
            "2026-12-04T07:59:00+09:00": False,
            "2026-12-04T20:00:00+09:00": False,
            "2026-12-05T12:00:00+09:00": False,  # Saturday
            "2026-12-06T12:00:00+09:00": False,  # Sunday
            "2026-12-07T08:00:00+09:00": True,   # Monday
        }
        for stamp, inside in tokyo_hours.items():
            self.assertEqual(stamp_wire.in_stamp_window(stamp_wire_parse(stamp)), inside, stamp)

        live = {"pulled_at": "2026-12-04T11:00:00+09:00", "bookings": [{"account": "Example"}], "moves": []}
        later = copy.deepcopy(live)
        later["pulled_at"] = "2026-12-04T12:00:00+09:00"
        self.assertFalse(stamp_wire.material_live_change(live, later))
        later["moves"] = [{"account": "Example Move"}]
        self.assertTrue(stamp_wire.material_live_change(live, later))

        hub = {"wire": {"refreshed": "a", "refreshed_label": "b", "from": "2026-11-18"}, "feed": []}
        stamped = copy.deepcopy(hub)
        stamped["wire"]["refreshed_label"] = "4 Dec 12:00 JST"
        self.assertFalse(stamp_wire.material_hub_change(hub, stamped))
        stamped["feed"] = [{"title": "Example Booking"}]
        self.assertTrue(stamp_wire.material_hub_change(hub, stamped))

        self.assertEqual(stamp_wire.main(["--now", "2026-12-05T12:00:00+09:00"]), 0)
        job = (build_hub.ROOT.parents[1] / ".github" / "workflows" / "hub-wire-stamp.yml").read_text(encoding="utf-8")
        self.assertIn('cron: "5 23 * * 0-4"', job)
        self.assertIn('cron: "5 0-10 * * 1-5"', job)
        lowered = job.lower() + Path(stamp_wire.__file__).read_text(encoding="utf-8").lower()
        for banned in ("logout", "cookie", "my.salesforce.com", "login.microsoft", "meltwater sso"):
            self.assertNotIn(banned, lowered)


def stamp_wire_parse(value: str):
    from datetime import datetime

    return datetime.fromisoformat(value)


if __name__ == "__main__":
    unittest.main()
