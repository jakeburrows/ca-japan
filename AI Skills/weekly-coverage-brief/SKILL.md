---
name: weekly-coverage-brief
description: Generates a single-page narrative-driven PDF news coverage brief for any company. Use this skill whenever a user asks for a "weekly brief", "weekly coverage report", "news coverage brief", "PR weekly", "media monitoring report", or any one-page recap of news coverage for a specific company over a date range. Also use when the user mentions Meltwater-style coverage analysis, even if they don't say "weekly". The skill produces a polished, branded one-page PDF with executive summary, two coverage analytics charts (mentions over time + sentiment), 5 articles driving the narrative with hyperlinks and reach, and 3 strategic recommendations grounded in the week's coverage.
---

# Weekly Coverage Brief

Produces a single-page PDF news coverage brief for any company in a tight, brand-aware layout inspired by Meltwater's Brand Pulse format. The output is the kind of report a PR & comms team would circulate weekly to leadership.

## ⚠️ DATA INTEGRITY — NON-NEGOTIABLE

**Every fact, number, article, quote, and source in the brief must come from data the user provides.** This is the single most important rule. Briefs are read by PR professionals who will share them with leadership and act on them. Fabricated content destroys their value and damages trust.

Specifically:
- **Do NOT use web_search or web_fetch** to find articles, headlines, quotes, reach numbers, or context. Even when search results look highly relevant, they are off-limits as inputs to the brief.
- **Do NOT estimate** reach, sentiment, week-over-week deltas, or any other number. If the user didn't provide it, it doesn't go in.
- **Do NOT infer sentiment** from article tone or coverage themes. Sentiment is a metric the user provides, not one Claude derives.
- **Do NOT invent** article titles, outlet names, URLs, quotes, or recommendation specifics. Every quoted phrase, every named outlet, every URL must trace back to user-supplied data.
- **Do NOT fill gaps** by reasoning about what "probably happened" that week. Empty data means an empty section, a question to the user, or a missing brief — never a fabricated one.

If a required input is missing, **stop and ask the user** for it. Briefs with placeholder or invented content must not be produced.

The user may explicitly grant permission to source content elsewhere (e.g., "search the web for articles" or "use your best estimate for reach"). That permission must be explicit and per-request — never assumed, never carried over from previous turns.

## When to use this skill

Trigger on requests like "create a weekly brief for [company]", "build a coverage report for last week", "summarize this week's news coverage for [company] in a one-pager", or anything Meltwater-adjacent. If the user provides articles, sentiment data, or a date range, this skill is almost certainly the right fit.

## What the skill produces

A single-page letter-size PDF saved to `/mnt/user-data/outputs/<company_slug>_weekly_brief.pdf` containing:

1. **Header band** (bleeds to top edge) — company logo, "[Company] Weekly Brief", reporting period
2. **The story this week** — 4–5 sentence executive summary in a soft tan card
3. **Coverage analytics** — two side-by-side charts: mentions over time (line/area with peak callout) + sentiment breakdown (donut + horizontal bars)
4. **Articles driving the narrative** — 5 article rows, each with outlet, headline, 1-sentence synthesis, hyperlink, estimated reach, and color-coded sentiment dot
5. **Strategic recommendations** — 3 numbered recommendations grounded in specifics from the week's coverage
6. **Footer** — Meltwater attribution line

## How to run the skill

The skill bundles a working template at `assets/build_brief.py`. To use it:

1. **Gather the inputs.** Talk with the user to collect (or extract from documents/links they provide): the company name, date range, summary narrative, daily mention counts, sentiment percentages, 5 key articles with URLs and reach figures, and 3 recommendations. See the "Input data spec" section below for the exact structure.
2. **Copy the template** to the working directory: `cp /path/to/skill/assets/build_brief.py /home/claude/build_brief.py`
3. **Edit the `CONFIG` dict** at the top of `build_brief.py` with the user's data. Do not edit anything below the `CONFIG` block — the layout is tuned to fit on one page.
4. **Run it**: `python /home/claude/build_brief.py`
5. **Verify it's one page** with pypdf, then call `present_files` with the resulting PDF path.

The script writes to `/mnt/user-data/outputs/<company_slug>_weekly_brief.pdf` automatically based on the company name.

## Input data spec

The `CONFIG` dict in `build_brief.py` has these fields. All are required unless noted.

| Field | Type | Notes |
|---|---|---|
| `company_name` | str | E.g. "Anthropic". Used in header, footer, and output filename |
| `date_range` | str | E.g. "Apr 20 – Apr 27, 2026". Display format only |
| `logo_path` | str or None | Path to a **white** PNG logo (transparent bg). Set to `None` if no logo |
| `accent_hex` | str | Brand color hex, e.g. `"#C89B76"`. Used for charts, links, badges |
| `accent_dk_hex` | str | Darker shade of accent, e.g. `"#A07654"`. Used for hyperlinks and rec badges |
| `story_summary` | str | 4–5 sentence summary. Supports `<b>...</b>` for emphasis |
| `mentions_dates` | list[str] | 7–8 daily date labels, e.g. `["4/20","4/21",...]` |
| `mentions_values` | list[int] | Daily mention counts, same length as `mentions_dates` |
| `mentions_peak_label` | str | Optional caption under the peak day, e.g. "Glasswing event". Use `""` to hide |
| `sentiment_positive` | int | % positive (must sum with neutral + negative to ~100) |
| `sentiment_neutral` | int | % neutral |
| `sentiment_negative` | int | % negative |
| `sentiment_total_mentions` | int | Total mention count, shown in chart subtitle |
| `articles` | list[dict] | **Exactly 5** articles. See structure below |
| `recommendations` | list[dict] | **Exactly 3** recommendations. See structure below |

### Article object structure

```python
{
    "outlet":    "NBC News",
    "title":     "Headline of the article",
    "summary":   "1-sentence synthesis of the article's role in the narrative.",
    "reach":     "12.4M",          # string, formatted however you want
    "sentiment": "Positive",       # exactly: "Positive", "Neutral", or "Negative"
    "url":       "https://...",
}
```

### Recommendation object structure

```python
{
    "title": "Short imperative headline (5-10 words)",
    "body":  "2-3 sentence rationale grounded in something specific from the week's coverage.",
}
```

## Logo handling

If the user provides a logo image, prepare it before running:
- The header band is dark, so the logo should render in white. If you only have a dark-on-light logo, use PIL to invert it to white-on-transparent. The `references/logo_prep.md` file has a working snippet.
- Save the prepped logo somewhere stable like `/home/claude/<company>_logo_white.png` and point `logo_path` at it.
- If no logo is available, set `logo_path = None` and the header will show just the headline text.

## Writing the recommendations

This is the part that most affects whether the brief feels valuable or generic. Each of the 3 recommendations should:

1. **Be anchored in something specific from the week's coverage** — name an outlet, a quote, a partner, a number. Generic advice ("engage stakeholders proactively") fails this test.
2. **Be actionable in the next 1–4 weeks** — not strategic platitudes.
3. **Address a different angle** — don't have all three address the same risk. Spread them across: defensive (counter a critique), offensive (own a narrative), and structural (process / cadence).

If the user hasn't been specific enough about what's in the coverage to ground the recommendations, ask them follow-up questions before writing — don't fabricate specifics.

## Writing the story summary

The 4–5 sentence summary should arc through:
1. What dominated the cycle (1 sentence with `<b>...</b>` on the launch/event)
2. The dominant frame and why it landed (1–2 sentences)
3. The counter-narrative or sceptical angle (1 sentence)
4. The forward-looking implication for the comms team (1 sentence)

This is roughly the structure that lets a PR director get the gist in 15 seconds.

## Common pitfalls

- **Page overflow.** The layout is tuned for exactly 5 articles, 3 recommendations, and a ~6-line summary. If the user's content is significantly longer, prune for length rather than letting the PDF spill onto a second page. Verify with `pypdf.PdfReader(path).pages` count == 1 after building.
- **Wrong sentiment color.** "Positive" / "Neutral" / "Negative" must match exactly (capitalized). Other strings will throw a KeyError.
- **Mention counts that produce a flat chart.** If all values are similar, the peak callout looks weird. Either scale the y-axis (the script does this automatically based on max value) or re-check the data.
- **Sentiment numbers that don't sum to 100.** The donut still draws but the chart is misleading. Always validate sum ≈ 100.
- **Missing logo.** If `logo_path` points to a file that doesn't exist, the script silently skips drawing the logo — the header still renders fine. But verify what the user expects.

## Reference files

- `references/data_gathering.md` — Suggested questions to ask the user when collecting the week's data.
- `references/logo_prep.md` — Snippets for inverting a dark logo to white-on-transparent for the dark header.

## Example trigger and response

User: "Build me a weekly coverage brief for Stripe covering last week. I'll send you the articles."

Response: "Sure — happy to build that. To do this without inventing anything, I'll need: (1) the date range, (2) daily mention counts and total mentions for the week, (3) the positive/neutral/negative sentiment split, and (4) 5 articles with outlet, headline, URL, reach figure, sentiment, and a one-line note on what each article contributed to the narrative. Once I have those, I'll draft the story summary and 3 recommendations from your data and run them past you before generating the PDF."
