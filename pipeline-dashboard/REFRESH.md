# Refresh the Japan MM/SMB forecast explorer

The box already pulls Salesforce and drops a CSV snapshot. This refresh reads that directory. Browser sign-in is not part of it. Do not start a Salesforce, Microsoft, or Meltwater session, and do not clear cookies, for this refresh.

## Command

From the repository root:

```bash
python3 pipeline-dashboard/refresh_from_snapshot.py /path/to/snapshot
```

`/path/to/snapshot` is the directory the box supplied. The script exits non-zero, and writes nothing, when `manifest.json` has `sf_ok` false or when `pulled_at` is more than 12 hours old.

The directory contains:

- `manifest.json` — `pulled_at` (ISO-8601 timestamp) and `sf_ok` (true or false).
- `sf_opps.csv` — `opp_id`, `account`, `owner`, `stage`, `acv_jpy`, `close_date`, `forecast_category`, `last_activity_date`, `next_step`, `opp_url`. Optional `opp_name` and `type`.
- `sf_bookings.csv` — optional first-demo bookings. The SOPs header is `rep,booked_date,meeting_date,account,opp_url`. The booking id is taken from `opp_url`, or from rep, account, and booked date when that URL is blank. `contact_title`, `source`, and `meeting_type` are optional.
- `sf_activity.csv` — optional. The SOPs header is one row per rep: `rep,as_of,mtd_calls,mtd_emails,mtd_prospects,mtd_meetings_booked,today_calls,today_emails,today_prospects,today_meetings_booked`. `as_of` is the read time. Each row becomes an `mtd` range and a `today` range, and `meetings_booked` is bookings. `successful_calls` is optional. Created-opportunity rows are still accepted.

Header labels are matched after case and punctuation are removed, so `Successful Calls` and `successful_calls` are the same column. If a required column is still missing, the script exits non-zero and prints the headers it found. It does not skip the file.

The script maps those files onto `data/deals.json` and `data/booked.json` the way `sf_to_rows.py` and `refresh.py` do, then runs `calc.py` and `build_standalone.py`. It does not commit the snapshot. The site is public.

When the sales intelligence hub is on this branch, rebuild it from the same directory:

```bash
python3 pipeline-dashboard/hub/build_hub.py --snapshot /path/to/snapshot
```

## What is included

Team owners: Yuji Sasaki, Younkyung Jeon, Norihide Kaseda, Gabriel Pradipta David Galvano, Ayumi Mantoku, Jake Burrows. Exclude renewal opportunities. An open opportunity owned by Jake Burrows is stored under Yuji Sasaki. Jake's director calls already stored on a deal stay as they are.

- Open Q4 2026: close date 1 Oct–31 Dec 2026, stages Qualified, Evaluate, and Commit. Value is `acv_jpy` (`ACV__c`). Category is Forecast Category.
- Open Q1 2027: close date 1 Jan–31 Mar 2027, same stages. A deal that moves from Q4 to Q1 is marked pushed.
- Closed Won in Q4: append a booked row only when that win is not already in `data/booked.json`. Existing quota-credit rows stay.
- First demos and created opportunities, when those optional files are present, replace the matching lists in `data/activity.json`. Inbound stays in the file. The page hides it until the toggle is on.

Do not hand-edit `data/summary.json`. `calc.py` rewrites it.
