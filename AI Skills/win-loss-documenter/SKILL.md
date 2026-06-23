---
name: win-loss-documenter
description: Document closed deals (won/lost/no-decision) with full MEDDIC retrospective and a repeatable lesson for Meltwater Japan. Trigger on "document this win", "win/loss writeup", "deal review for [company]", "post-mortem [company]", "we lost X", "勝敗分析", "案件振り返り", "デブリーフ", or any deal-closure context. Pulls Gong, Drive, and Notion notes (manually pasted — SF/Gong MCPs not connected), runs Meltwater's 6-letter MEDDIC retrospective plus the 3 WHYs test, and produces an internal English markdown writeup with deal snapshot, MEDDIC at close, top reason, competitor analysis, and the repeatable lesson tied to a specific MEDDIC letter. Always use for deal closures — never freehand.
---

# Win/Loss Documenter (Meltwater Japan)

Internal-only document. Captures what happened, why, and what the team
should do differently next time. The point is the **repeatable lesson** —
not a history report. Uses Meltwater's MEDDIC framework (6 letters, not
MEDDPICC).

## When this skill applies

Jake (or any Meltwater AE) tells you a deal just closed and wants it
documented:
- "We won [Company]"
- "We lost [Company] to [Competitor]"
- "Deal review for [Company]"
- "Post-mortem on [Company]"
- "[Company] went no-decision"

## When NOT to use this skill

- Mid-cycle deal reviews → use deal coaching flow, not win/loss
- Forecast notes → `forecast-rollup`
- CS handoff for won deals → `cs-handoff-generator` (distinct purpose —
  win/loss is internal lessons, CS handoff is for landing the account)
- External case study → `case-study-drafter`

## Required input

Minimum:
- Company name
- Outcome (won / lost / no-decision)
- Deal value (ARR + total contract value if multi-year)

Helpful but inferrable from sources:
- Stage at close
- Competitor (if applicable)
- Timeline (open date → close date)
- Source material: Gong call IDs, Drive proposal links, Notion notes,
  SF stage history

## Workflow

### Step 1: Pull available source material

In priority order:
1. **Notion**: MEDDIC tracker entries, deal notes, internal summaries
2. **Google Drive**: proposal docs, ROI builds, MAP documents
3. **Gong** (manual paste — MCP not connected): call summaries, especially
   the final 2–3 calls before close (or the call where deal died for losses)
4. **Salesforce** (manual paste — MCP not connected): stage history,
   open/close dates, deal value, primary contact, owner notes

If sources are missing, ask Jake to point to where the notes live, OR
proceed with what's available and flag gaps in the output.

### Step 2: Reconstruct MEDDIC at close

Use Meltwater's 6-letter framework. For each letter, capture strength
(strong / partial / weak / unknown) and 1-line evidence. For weak letters:
was that weakness causal to the outcome?

| Letter | Status | Evidence |
|---|---|---|
| **M**etrics | Strong/Partial/Weak/Unknown | [1-line evidence — M1 + M2] |
| **E**conomic Buyer | ... | [evidence covering the 3 C's: Cost / Completion / Confidence] |
| **D**ecision Criteria | ... | [evidence across 3 types: Technical / Economic / Relationship] |
| **D**ecision Process | ... | [evidence — Go-Live Plan / signature path / 稟議] |
| **I**mplicate the Pain | ... | [evidence — were all 3 stages reached: Identify / Indicate / Implicate?] |
| **C**hampion | ... | [evidence — Power + Influence + Vested Interest? Or just a coach?] |

### Step 3: Apply the 3 WHYs test

For wins:
- Why did they have to buy? — answered?
- Why did they have to buy from us? — answered?
- Why did they have to buy now? — answered?

For losses:
- Which of the 3 WHYs was NOT answered? — that's usually the loss cause.

If all 3 WHYs were unanswered for a win, that's actually a lucky win and
the repeatable lesson is "we got lucky, let's tighten discovery for
similar deals." If all 3 WHYs were answered for a loss, the cause is
likely competitive or pricing, not qualification.

### Step 4: Identify the top reason

ONE primary reason for the outcome. Resist listing five — pick the
strongest causal factor.

**Wins:**
- Champion strength (had Power + Influence + Vested Interest)
- Trigger event timing
- Competitor displacement (specific feature gap closed)
- Pricing flexibility
- Exec sponsor engagement (Executive Email worked)
- ROI proof landed (M2 quantification was sharp)
- Pain Implicated successfully (customer reached stage 3, not just stage 1)

**Losses:**
- No economic buyer engagement (E never qualified)
- Competitor incumbent (no compelling event, "Decision Criteria" favored them)
- Budget cycle missed
- Pain not severe enough (stayed at Identify stage, didn't reach Implicate)
- Champion left / role change / turned out to be a coach
- Feature gap (specific capability we lack — should update battlecard)
- Pricing — over budget
- Stalled in 稟議 (Decision Process unclear / underestimated)

**No-decision** (separate category — different lessons):
- Compelling event evaporated
- Internal reorg
- Budget reallocated mid-cycle
- Lost executive sponsor mid-cycle

Add 1–2 sentences of specific evidence for the chosen reason. Reference
specific MEDDIC weakness.

### Step 5: Competitor analysis (if applicable)

If a competitor was involved (named or "status quo"):
- Who they were
- Their winning/losing angle
- The proof point that decided it (in either direction)
- Whether the battlecard predicted this correctly — if not, what to update

### Step 6: Extract the repeatable lesson

The most important section. What would a future Meltwater AE do
differently based on this deal? Make it specific, actionable, and tied to
a MEDDIC letter.

**Good lessons (specific, MEDDIC-anchored, actionable):**
- "When 課長 is champion (good Power/Influence) but 部長 EB is unengaged
  by week 4, escalate via Executive Email before week 5 or deal will
  slip — happened here at week 6, too late."
- "Talkwalker's mention cap concern flips faster when shown a crisis-day
  mention volume from a similar customer — used in week 3, signed week 5.
  Add to Decision Criteria trap-setting pattern."
- "For pharma compliance teams, security & IT審査 must start in parallel
  with proposal (Decision Process), not after. Cost us 6 weeks in this
  deal."
- "When customer can't quantify M2 by call 3, run the ROI workshop
  immediately — without M2, EB will never approve. We waited until week 7
  here, and EB stayed lukewarm."

**Bad lessons (avoid):**
- "We need better discovery." (Too vague)
- "Champion development is important." (Generic — call out which MEDDIC
  stage failed)
- "We should have closed faster." (Not actionable)
- "Competition was tough." (Not actionable — name the specific angle)

Best practice: tie the lesson to a specific MEDDIC letter and a specific
action a future AE can take.

### Step 7: Document structure

Format as English markdown (internal audience):

```markdown
# Win/Loss: [Company] — [Won / Lost / No-Decision]

## Snapshot
- Company: [name]
- Industry: [vertical]
- Headcount: [size]
- Deal value: ARR ¥X.XM / TCV ¥X.XM ([N]-year)
- Outcome: [Won / Lost / No-Decision]
- Close date: [YYYY-MM-DD]
- Cycle length: [N] days (opened [YYYY-MM-DD])
- Sales owner: [name]
- Primary contact: [name, title]

## Timeline (key milestones)
- [Date]: Open / first meeting
- [Date]: Discovery → Qualified
- [Date]: Demo
- [Date]: Proposal sent
- [Date]: Negotiation start
- [Date]: Verbal yes / decision
- [Date]: Close

## MEDDIC at close

| Letter | Status | Evidence |
|---|---|---|
| **M**etrics | [status] | [evidence — M1 + M2] |
| **E**conomic Buyer | [status] | [evidence — 3 C's covered] |
| **D**ecision Criteria | [status] | [evidence — 3 types covered] |
| **D**ecision Process | [status] | [evidence — signature path] |
| **I**mplicate the Pain | [status] | [which of 3 stages reached] |
| **C**hampion | [status] | [Power + Influence + Vested Interest?] |

## 3 WHYs test
- Why did they have to buy? [answered? what evidence?]
- Why did they have to buy from us? [answered?]
- Why did they have to buy now? [answered?]

## Top reason for [win / loss / no-decision]
[Category]. [1–2 sentences of specific evidence tied to a MEDDIC weakness
or strength.]

## Competitor analysis (if applicable)
- Competitor: [name or "status quo"]
- Their angle: [what they pushed]
- Proof point that decided it: [what flipped it in either direction]
- Battlecard accuracy: [accurate / needs update — specify what to update]

## Repeatable lesson
[Actionable lesson tied to a specific MEDDIC letter, specific enough to
apply to a future deal in a similar pattern.]

## Asks / follow-ups for team
- [Anything that needs PM, marketing, leadership, etc. action — optional]
- [Battlecard updates needed]
- [Process changes needed]
```

### Step 8: Deliver

Output:
1. The markdown doc (paste in chat OR save as .md / .docx if requested)
2. Brief summary (3 lines): outcome, top reason, key lesson
3. Flag any gaps (e.g., "MEDDIC E never confirmed — recommend SF cleanup;
   battlecard for Talkwalker needs update on AI feature gap")

For .docx delivery, save to `/mnt/user-data/outputs/win-loss-[company]-[YYYYMMDD].docx`
and use the `docx` skill if available.

For wins worth telling externally, suggest Jake also run `case-study-drafter`
after — but that's a separate skill with a different audience and approval flow.

## Failure patterns to avoid

- ❌ Vague top reasons ("we lost on price" without showing the specific gap)
- ❌ Listing 5 reasons instead of picking 1 primary
- ❌ Generic lessons that don't change behavior
- ❌ Lessons not tied to a specific MEDDIC letter — without that anchor,
  it's harder for the next AE to apply
- ❌ Including customer-identifying details that shouldn't be shared
  internally without redaction (rare but worth checking)
- ❌ Optimistic framing on losses — be honest about what we missed
- ❌ Skipping competitor analysis when one was involved
- ❌ Treating no-decision as a loss — separate category, different lessons
- ❌ Reading like a history report — the lesson is the point
- ❌ Calling out a "champion" who was actually a coach — coaches lack
  Power or Influence or Vested Interest; if any of those three were
  missing, label it as a coach, not a champion
- ❌ Missing the 3 WHYs test — these surface qualification gaps faster
  than MEDDIC alone
- ❌ Using MEDDPICC instead of MEDDIC — Meltwater uses MEDDIC (6 letters);
  Paper Process is absorbed into Decision Process, Competition into
  Decision Criteria
