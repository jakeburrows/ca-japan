# Japan MM/SMB pipeline dashboard

The published page is the Japan MM/SMB Q4 2026 forecast explorer. `index.html` is that self-contained page. `calc.py` and `data/*.json` are an older separate path and are not what the live page renders.

The always-on monitor is `hub/`. It reads the same snapshot and shows meetings this week and this month, the director-call ladder, trials, deal movement, flags, and a rolling feed. Bots read `hub/data/hub.json` rather than the page. See `hub/README.md`.

GitHub Pages publishes this folder from `main`. See `.github/workflows/pipeline-dashboard-pages.yml`. Live page: https://jakeburrows.github.io/ca-japan/

Data as of **3 Dec 2026**, read from Salesforce in the browser. Director calls were not changed. How to refresh next time is in `REFRESH.md`.

## Live page, 3 Dec 2026

Director-call scenarios, same ladder as 30 Nov because nothing new was signed and the director lists did not move:

| | JPY |
|---|---:|
| Target | ¥71,235,275 (¥71.2M) |
| Booked | ¥25,836,364 (¥25.8M, 36%) |
| Commit | ¥35,836,364 (¥35.8M, 50%) |
| Expected | ¥52,436,364 (¥52.4M, 74%) |
| Upside | ¥66,436,364 (¥66.4M, 93%) |

Movement since Monday 30 Nov: Iconia Hospitality ¥3.8M closed lost on 2 Dec. Animate Ltd. is ¥1.0M in Salesforce (was ¥3.6M). CARTA ZERO is Feeling Lucky (was Strong). Daily Information is Strong (was Feeling Lucky). GENDA GiGO and inglewood are Strong (were Commit). Hoshino close date is 15 Dec. Niwaka close date is 18 Dec. Q1 pipeline is ¥79.6M across 18 deals, including new Milbon ¥6.0M and Fuji Yakuhin ¥4.2M. Quota credit is unchanged.

## Seed numbers from calc.py

These are not the live page. Forecast rules are Jake's, **2 Dec 2026**. Data below is the 1 Dec seed with 3-of-4 left unknown.

## Headline on this seed

New spec, Salesforce amounts, 3-of-4 left unknown where the extract had no answer:

| | JPY | USD at ¥150 |
|---|---:|---:|
| Target | ¥71,235,275 (¥71.2M) | US$474,902 |
| Booked | ¥25,836,364 (¥25.8M, 36.3%) | US$172,242 |
| Commit case (Booked + Commit) | ¥25,836,364 | US$172,242 |
| Expected (weighted forecast) | ¥25,836,364 | US$172,242 |

Rep attainment **¥24,436,364 / ¥43,609,500 (56.0%)**. Team attainment **¥25,836,364 / ¥71,235,275 (36.3%)**.

Upside **¥13,200,000** and Ambition **¥0** sit in the section labelled **not forecast**. They are not in the headline.

Commit case and Expected equal Booked because all 35 open Q4 deals are 3-of-4 unknown. Nothing was guessed into a weight. Two deals (Asahi, CARTA ZERO, ¥19.6M) are flagged **expired close date** and excluded until re-dated.

Director-call mode, kept only as a cross-check, reproduces the 30 Nov ladder: Booked ¥25.8M, Commit ¥35.8M, Expected ¥52.4M, Upside ¥66.4M, target ¥71.2M.

## How to refresh the data

1. Replace the three input files from the live read. Do not hand-edit `data/summary.json`.
   - `data/deals.json` — open opportunities, including Q1 2027 deals (close date in that quarter).
   - `data/booked.json` — Closed Won / quota credit for the quarter.
   - `data/quotas.json` — rep quotas, the carried line, the team target, and the FX rate.
2. Use Salesforce `amount_jpy`. Leave a 3-of-4 boolean `null` when the source did not say yes or no.
3. Recalculate:

```bash
cd pipeline-dashboard
python3 calc.py
```

4. Serve the folder and reload. `index.html` reads `data/summary.json`, so opening that file directly will not load the data.

```bash
python3 -m http.server 8765
```

Then open `http://localhost:8765/`. The header shows the data as-of date and the time `calc.py` ran.

The page is interactive. Click a deal row for evidence, Gong, email and the recommended action. Filter the register by rep, month, director call, Salesforce category and what changed since Monday. In Meetings and pipe, switch week or month, the metric, inbound and date basis, then click a cell to list the records behind it. `data/activity.json` feeds that grid.

To open one self-contained file instead, with the CSS, the script, and every `data/*.json` file inlined:

```bash
python3 build_standalone.py
```

That writes `dist/pipeline-dashboard-standalone.html` (gitignored). Open that file directly. Run `calc.py` first so `summary.json` is current.

Check the rules against the seed:

```bash
python3 -m unittest test_calc.py
```

## Forecast rules

A deal is in the forecast only when all of these are true:

- Close date is on or after `as_of`. Earlier dates are flagged `expired close date` and dropped until re-dated.
- Stage is later than Qualified (Discovery and Omitted are out as well).
- At least 3 of Champion, Economic Buyer, Process, Pricing/T&Cs are true.
- Salesforce strength is Commit, Strong, or Feeling Lucky.
- Director call is not Upside or Ambition.

Weights: **Commit 85%, Strong 65%, Feeling Lucky 20%**.

- **Commit case** = Booked + face value of in-forecast Commit deals.
- **Expected** = Booked + sum(amount × weight) for in-forecast deals.
- **Upside and Ambition** are not forecast. They never appear in the headline row.

Unknown booleans are not treated as true or false. If the known answers already include 3 trues, the gate passes. If the trues plus the unknowns cannot reach 3, the deal is out. Anything in between stays **Unknown** and out of the forecast.

Amounts are Salesforce amounts. USD is **¥150 = $1**.

Rep attainment uses the five rep quotas (¥43,609,500). Team attainment uses the team target (¥71,235,275), which adds the carried former-director line (¥27,625,775) as its own row.

Director-call mode is separate. It buckets deals by Jake's call at `director_amount_jpy` when that field is set, and it adds `director_upside_option_jpy`. That is how the 30 Nov ladder is reproduced. The new spec ignores the option and uses `amount_jpy`.

## Seed notes

- PlatinumGames ¥3.6M is in `booked.json` as Closed Won.
- BYD is ¥10.8M in Salesforce. The 30 Nov ladder carried ¥10.0M (`director_amount_jpy`).
- inglewood is ¥6.8M in Salesforce. The 30 Nov ladder carried ¥6.0M.
- The GiGO Chinese-SNS option (¥0.8M) is `director_upside_option_jpy` on that deal. It is not a Salesforce record and is not in the new-spec forecast.
- Champion, Economic Buyer, Process and Pricing were not in the 1 Dec extract. Every seed deal has those four fields set to `null`.

## JSON schema

`as_of` on every file is the extract date, `YYYY-MM-DD`.

### `data/deals.json`

```json
{
  "as_of": "2026-12-01",
  "deals": [ { "...": "one opportunity" } ]
}
```

Each deal:

| Field | Type | Meaning |
|---|---|---|
| `opp_name` | string | Salesforce opportunity name |
| `account` | string | Account |
| `rep` | string | Opportunity owner. Use the same spelling as `quotas.json` |
| `amount_jpy` | number | Salesforce amount in yen. No manual override |
| `stage` | string | Salesforce stage, such as Qualified, Evaluate, Commit |
| `close_date` | string | `YYYY-MM-DD` |
| `sf_forecast_strength` | string | Commit, Strong, or Feeling Lucky |
| `director_call` | string or null | Commit, Most likely, Upside, Feeling lucky, or Ambition. Null if nobody has called it |
| `champion` | boolean or null | 3-of-4. Null means unknown |
| `economic_buyer` | boolean or null | 3-of-4. Null means unknown |
| `process` | boolean or null | 3-of-4. Null means unknown |
| `pricing` | boolean or null | Pricing / T&Cs. Null means unknown |
| `next_step` | string | Next step text. Empty string if none |
| `next_step_date` | string or null | `YYYY-MM-DD` |
| `gong_last_activity` | string or null | Date of the latest Gong activity, `YYYY-MM-DD` |
| `as_of` | string | Extract date for this row |

Optional, used only by the director-call cross-check:

| Field | Type | Meaning |
|---|---|---|
| `director_amount_jpy` | number | Amount the 30 Nov ladder used, when it differs from Salesforce |
| `director_upside_option_jpy` | number | Legacy upside add-on with no Salesforce record. Ignored by the new spec |
| `amount_note` | string | Shown on the register |
| `unassessed` | boolean | Not yet through a director review |
| `pushed_from_q4` | boolean | Q1 deal that Salesforce moved out of Q4 |

Q4 and Q1 deals live in the same array. Quarter comes from `close_date`.

### `data/booked.json`

```json
{
  "as_of": "2026-12-01",
  "lines": [ { "...": "one closed line" } ]
}
```

Each line: `opp_name`, `account`, `rep`, `amount_jpy`, `stage` (`Closed Won`), `close_date`, `impact_date`, `quota_line` (`rep` or `carried`), `as_of`, optional `note`.

`quota_line: "carried"` lands on the former-director row (Jake Burrows' pre-transfer credit). Every other line lands on that rep.

### `data/quotas.json`

| Field | Meaning |
|---|---|
| `as_of` | Extract date |
| `period` | `2026-Q4` |
| `team_target_jpy` | ¥71,235,275 |
| `fx_jpy_per_usd` | 150 |
| `reps[]` | `rep`, `quota_jpy`, optional `note` |
| `carried` | `name`, `quota_jpy`, `credit_rep`, `note` |

`calc.py` stops if the rep quotas plus the carried line do not equal `team_target_jpy`.

### `data/summary.json`

Written by `calc.py`. The page does not read the three inputs itself. The summary carries `as_of`, `calculated_at`, the headline, attainment, the not-forecast block, the director-call cross-check, per-rep rows, the Q4 register, Q1, and the booked lines.
