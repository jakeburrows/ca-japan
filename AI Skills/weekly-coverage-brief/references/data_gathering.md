# Data Gathering for the Weekly Brief

## Core principle

Every piece of content in the brief — numbers, articles, quotes, recommendations — must trace back to data the user provides. Claude does not search the web, estimate, infer, or fill gaps from general knowledge. If something is missing, ask for it; don't invent it.

## Required inputs

Every brief needs all of the following. If any are missing, ask the user before building.

1. **Company name**
2. **Date range** (e.g. "Apr 22 – Apr 28, 2026")
3. **Daily mention counts** — 7–8 numbers, one per day in the date range
4. **Total mentions for the week**
5. **Sentiment split** — positive / neutral / negative percentages (sums to ~100)
6. **5 articles** that drove the narrative — for each article:
   - Outlet name
   - Article headline
   - URL
   - Estimated reach (the user provides this; don't compute it)
   - Sentiment classification (Positive / Neutral / Negative)
   - A 1–2 sentence summary describing the article's role in the narrative

## Drafting the story summary and recommendations

These two sections — the executive summary and the three strategic recommendations — are *interpretive*, not factual. Claude writes the prose, but every claim in that prose must be supported by the data the user provided.

For the **story summary**: synthesize the user's data into a 4–5 sentence arc. Reference outlets and themes that appear in the user's article list. If the user noted a peak day, name what drove it only if the user said what drove it. Don't add speculation about what might happen next unless the user has provided forward-looking context.

For the **strategic recommendations**: each rec should anchor to something specific in the user's data — a particular article's framing, a sentiment trend, a peak event the user identified. If Claude finds itself writing a recommendation that doesn't tie back to the supplied articles or numbers, that's a sign to either ask the user for more context or drop the recommendation.

Always show the user the drafted summary and recommendations before building the PDF, so they can correct anything that doesn't match their reading of the week.

## What to do when data is missing

| Missing input | What to do |
|---|---|
| Daily mention counts | Ask the user for the daily numbers — don't fabricate a curve |
| Sentiment split | Ask the user for sentiment percentages — don't infer from article tone |
| Article reach | Ask the user — don't estimate from outlet tier |
| Article URLs | Ask the user — don't construct URLs from outlet + headline |
| Brand color | Ask the user, or use the default `#C89B76` and note it as a placeholder |
| Logo file | Set `logo_path = None` — the header still renders fine |
| Story summary content | Synthesize from the user's data only; if the data is too thin to support a coherent summary, ask follow-ups |
| Recommendations | Same — anchor to the user's data; if the data doesn't support 3 grounded recs, ask for more context |

## When the user says "use your judgment"

The user can explicitly grant permission to fill in specific gaps (e.g. "estimate reach based on outlet tier", "use a placeholder color"). That permission must be:
- **Explicit** — "you can estimate reach" not implied
- **Specific** — covers only the field they named
- **Per-request** — doesn't carry over to the next brief

Even with explicit permission, Claude should clearly mark estimated values in the conversation (e.g. "I'll estimate reach as 5M for this article — flag if that's off") so the user knows what's grounded vs. inferred.

## Workflow

1. User says "build me a weekly brief for [company]"
2. Claude asks for the required inputs above (or extracts them from documents/JSON the user provides)
3. Once inputs are gathered, Claude drafts the story summary and 3 recommendations from those inputs
4. Claude shows the drafts to the user for one round of revision
5. Claude builds the PDF
