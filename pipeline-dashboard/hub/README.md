# CA Japan sales intelligence hub

Always-on board for the Japan MM/SMB book. Open `index.html` from a local server (or GitHub Pages at `/hub/`) and leave it on the monitor. The feed sits under the title. Today, Activity, Forecast, Silence and Trials are separate screens, so the page itself does not scroll. Forecast explorer opens `forecast.html`. Bot JSON opens the snapshot in a new tab.

The page and any Grok bot read the same file: `data/hub.json`, schema `ca-japan.sales-intelligence.v1`. Bots should read that JSON and not scrape the HTML.

## What is on the board

- **Today.** Jake's own calendar is the top strip. Under it, each column is that rep's Google Calendar for Tokyo today, with the clock time from their calendar. A Salesforce meeting dated today that is not on their calendar stays on the column with no clock time. Under the columns, prospects, calls, emails and bookings are that Tokyo day's counts from Salesforce. A dash means Salesforce was not signed in for that pull. The quarter pace sheet stays on Activity.
- **Activity.** The top of the screen is today's schedule from those same calendars. Under it, the same filters as the forecast explorer: week or month, meetings booked / opportunity count / pipeline yen, inbound in or out, created or qualified date, and open or qualified scope. Click a cell for the records. Follow-up meetings (a later booking for the same account) are marked. The prep on those uses notes already on the deal. The live Gong inbox was not opened. Prospect and call counts are still the extract; a planned call block is not a completed call.
- **Meetings on the calendar.** First demos by the Salesforce meeting date. Inbound is marked. "Ahead" means the meeting date is after the extract date.
- **Director calls.** Commit, Most likely and Upside on the director ladder, with the carried amount where one exists. This is the operating number. The 3-of-4 spec is shown beside it and is a different figure.
- **Forecast.** The director ladder, the five moves, the changes since Monday, the Q1 2027 outlook, and the Q4 deal register. Director calls sit on this screen.
- **Trials.** A month calendar, with the overlapping days of the previous and next month. Start, finish, interim, final, Q&A and decision marks use different shapes. The yen on this screen is the trial pipeline only.
- **Silence.** One row per quiet deal, ranked by yen: unassessed pipeline, expired close dates, no live trail, no Gong on a director call, deals pushed out since Monday. Amount gaps and the 3-of-4 gate sit under Hygiene.
- **Pace.** Meetings booked, SQLs and pipeline created across the last four complete weeks. The open week is not in the average. Ayumi is named when she booked none of those meetings.
- **Meeting click.** Forecast-change posts, content downloads and Gong posts from Slack, snapshotted in `data/slack.json`. A related hit is labeled as a different account. Rebuild after that file changes.
- **Findings.** Bots append to `data/findings.json` and the hub is rebuilt. The board does not invent a finding. Empty means nothing has been written back yet.
- **Wire.** The strip under the title. Each line is a headline: a new booking (the day it was booked), a closed-won, new pipeline yen, or a Salesforce move in the last 14 days of the extract. A #ca-jp booking alert or a forecast-channel move is added when it is not already in the extract. Click a headline for the rep, the dates, the amount and the next step. Scheduled meeting dates and Gong notes are not on the wire. The page reloads `data/hub.json` every minute. The pull runs on weekdays from 08:00 to 19:00 JST. A quiet hour does not commit. The stamp on the strip is the hour of the last change.

Amounts are integer yen. `as_of` is the extract date. The clock is Tokyo wall time and is not a data timestamp.

## Sources in this snapshot

| Source | State |
|---|---|
| Salesforce opportunities, via the Snowflake extract in `data/summary.json` | Snapshot |
| Gong notes and last-activity dates carried on each deal | Snapshot |
| First-demo bookings in `data/activity.json` | Snapshot |
| Director review (call, evidence, action) | Snapshot |
| Meltwater listening | Not connected. No query is attached to this book. |

Live Gong and Snowflake sign-in were not available when this board was built. A refresh still lands in the JSON files below, then the hub is rebuilt. Do not invent rows for a connector that is `not_connected`.

## Refresh

The box drops the CSV snapshot. Browser sign-in is not part of this refresh. From the repository root:

```bash
python3 pipeline-dashboard/refresh_from_snapshot.py /path/to/snapshot
python3 pipeline-dashboard/hub/build_hub.py --snapshot /path/to/snapshot
```

`build_hub.py` reads that same directory (`manifest.json`, `sf_opps.csv`, optional `sf_bookings.csv` and `sf_activity.csv`). It exits non-zero when `sf_ok` is false or `pulled_at` is more than 12 hours old. Director calls already in the extract stay as they are.

The wire stamp runs on weekdays from 08:00 to 19:00 JST and skips the commit when nothing but the hour changed:

```bash
python3 pipeline-dashboard/hub/stamp_wire.py --commit
```

Serve the folder and open the hub:

```bash
python3 -m http.server 8765
```

Then open `http://localhost:8765/hub/`.

## Bot contract

Top-level keys a bot can rely on:

| Key | Use |
|---|---|
| `schema` | `ca-japan.sales-intelligence.v1` |
| `as_of` | Extract date, `YYYY-MM-DD` |
| `headline.director` | Booked, commit, expected, upside, gap. The ladder the week is managed on. |
| `headline.spec` | The 3-of-4 forecast. Do not mix it with `headline.director`. |
| `meetings.week` / `meetings.month` | First demos in those windows. `cajp` is the #ca-jp booking brief when one was posted. `from_cajp` means the meeting is not in the Snowflake extract and is not counted as booked. |
| `director_calls.groups` | Commit, Most likely, Upside. A `synthetic` row is not a Salesforce record. |
| `trials` | `note` is a verbatim sentence from the deal, not a summary. |
| `progression.stages` | Qualified, Evaluate, Commit, Booked. |
| `brief` | The morning line, plus `moves`. An `add` changes expected. A `hold` is yen already in expected that can leave it. |
| `sop` | Quarterly pace by rep: prospects, calls, emails, meetings. Separate from the Snowflake booked series. |
| `silence` | Quiet yen, largest first. One row per deal. |
| `pace` | Four complete weeks. Excludes the open week. |
| `findings` | What a bot wrote back. Empty until something is appended. |
| `alerts` | `high` or `watch`. The monitor shows `silence` and files the smaller items under Hygiene. |
| `wire` | The window the strip covers. `through` is the extract date. |
| `feed` | Wire items, newest first. `kind` is `book`, `won`, `pipe` or `move`. `ticker` is the headline. `facts` is what the click opens. |
| `deals` | Full drawer payload, keyed by Salesforce opportunity name. |
| `connectors` | `snapshot` or `not_connected`. |
