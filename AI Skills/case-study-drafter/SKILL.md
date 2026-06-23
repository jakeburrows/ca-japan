---
name: case-study-drafter
description: Draft customer case studies for Meltwater Japan won deals in the house format used for RICOH, NTT Docomo, Toei Animation, and other published cases. Trigger on "case study for [company]", "customer story", "success story", "ケーススタディ", "顧客事例", "導入事例", "成功事例", "事例記事ドラフト", or any customer-story packaging request. Produces a .docx draft with the canonical structure (顧客紹介 → 当初の課題 → 選定理由 → 活用機能 → 成果 → 今後の展望) plus customer quotes — always marked DRAFT pending customer approval until sign-off. Always use for customer stories — never freehand.
---

# Case Study Drafter (Meltwater Japan)

Produce a customer case study draft matching the published Meltwater Japan
house format (RICOH, NTT Docomo, Toei Animation, etc.). Output is .docx,
suitable for marketing handoff and customer approval review. Always marked
"DRAFT — pending customer approval" until signed off.

## When this skill applies

Jake (or any Meltwater AE) wants to package a customer's outcome:
- "Draft a case study for [Company]"
- "Customer story for [Company]"
- "Write up our win with [Company] for marketing"
- "Success story / 事例記事 / 導入事例"

Customer is a current Meltwater customer (or recent closed-won) with a
measurable outcome worth telling.

## When NOT to use this skill

- Internal win/loss documentation → `win-loss-documenter`
- CS handoff at close → `cs-handoff-generator`
- Outreach referencing a similar customer's story (no names) →
  `cold-outreach-generator` (references case studies but doesn't draft them)

## Required input (ask if missing)

Minimum:
- Customer name (and confirmation: approved for use / anonymized OK / pending)
- Outcome — at least one quantified metric
- Permission status: "approved by customer" / "pending approval" / "anonymized only"

Helpful but inferrable from sources:
- Industry, headcount, function
- Trigger (why they evaluated)
- Pain points addressed
- Customer quote(s) from cycle (often available in Gong)
- Products / features being used
- Sales owner perspective on what made the deal land

## Workflow

### Step 1: Confirm approval status

Before drafting anything that names a customer, confirm with Jake:
- Has the customer agreed in writing to be a public reference?
- If yes → full draft with name + photos placeholder
- If no → draft anonymized version ("a leading consumer goods brand in Japan")
- If unclear → draft anonymized, note name version requires customer
  approval before publication

This is not optional. Customer-identifying details require approval per
project instructions confidentiality rules.

### Step 2: Pull source material

In priority order:
1. **Notion**: customer case study templates, prior approved case studies
   in project knowledge (RICOH, NTT Docomo, Toei Animation as canonical
   references)
2. **Google Drive**: sales cycle docs (proposal, ROI build, MAP),
   post-sale business reviews (QBR decks if available)
3. **Gong** (manual paste — MCP not connected): call summaries — especially
   the closing call and any post-sale check-in calls (often contains
   customer quotes about outcomes)
4. **Salesforce** (manual paste — MCP not connected): deal record, signed
   terms, primary contact
5. **Slack** internal channels: any CS-team mentions of customer outcomes

If material is missing, ask Jake to provide:
- Why they bought (the trigger)
- Top 2–3 pains we solved
- Measurable outcome since deployment (at least one quantified metric)
- A quote-worthy customer statement (or note that Jake should solicit one)
- Which Meltwater products/features they actively use
- Who their key users are (name + title for the customer quote)

### Step 3: Identify the trigger (なぜMeltwaterを検討したか)

Why did this customer evaluate? Examples mapped to real Meltwater customers:
- **Crisis response capability** (e.g., NTT Docomo: needed to capture
  顧客の生の声 in real-time)
- **Tool consolidation** (e.g., RICOH: APAC各国で別々のツールを使っていた状況の統合)
- **Market understanding / global expansion** (e.g., Toei Animation:
  グローバル市場でのファン層分析)
- **Campaign measurement** (e.g., quantified SOV/反響 for specific releases)
- **IR / ESG perception** (earnings narrative + ESG measurement)
- **Competitor switch** (specific pain with prior tool)

The trigger anchors the whole story. Make it concrete.

### Step 4: Identify top 2–3 pains addressed

The 課題 section. From the Meltwater Japan canonical pattern:

> 「以前は...」 framing — what was broken before Meltwater

Pull pains from:
- Sales cycle MEDDIC notes (the "I — Implicate the Pain" section)
- Customer's own language in Gong calls
- The SPICED handoff doc if available

Pattern: 2–3 specific pains, in the customer's own words where possible.
Examples from published cases:
- "以前はPRの企画や提案を代理店に依頼し、その結果として露出量のレポートを
  受け取る形でした。しかし、自社でリアルタイムにメディア露出やSNSの反応を
  把握することができず..." (NTT Docomo)
- "アジア太平洋地域の国でSNS、PR、ブランドモニタリング、競合分析を
  それぞれ独自に行っていました。無料と有料のツールが混在し..." (RICOH)
- "国内の調査ツールだと取得できるデータ量に制限がある...リサーチ会社に
  市場調査を依頼すると莫大なコストと調査の時間がかかってしまいます" (Toei)

### Step 5: Map features to use cases

Which Meltwater products are actively used and how? Specific cadence and
team. Don't write generic capability descriptions ("media monitoring") —
describe how the customer ACTUALLY uses it.

Canonical pattern from published cases:
- RICOH: メディアリレーション / ソーシャルリスニング / SNS管理 (Engage)
  + AI機能 (Mira) + API連携 (Power BI)
- NTT Docomo: エクスプロア (Explore) + プレミアムサポート + ダッシュボード
  構築 + X分析 + AI機能
- Toei Animation: エクスプロア + オーディエンスインサイト + プレミアムサポート

For each product/feature used, write 2–3 sentences describing:
- Who uses it (which team, what frequency)
- What specifically they monitor / analyze / report on
- A concrete example workflow

### Step 6: Quantify outcomes

The case study lives or dies on the metrics. At least one quantified
outcome, ideally two. Examples to anchor against:
- "SOV vs [competitor] improved from 32% → 48% in 6 months"
- "Crisis response time reduced from 4 hours → 25 minutes"
- "Campaign reach measurement consolidated from 3 dashboards into 1 —
  saving ~12 hours per week of analyst time"
- "Print + social earned media value tracked for the first time in
  unified view"
- "アジア太平洋地域のすべての国のマーケティング担当者がMeltwaterを使い、
  以前とは比べものにならない知見・経験・データの共有" (RICOH)
- "年間目標として掲げていた露出量の進捗を数字で確認" (NTT Docomo)
- "市場分析のリードタイムも1～2週間で済んでいます" (Toei Animation)

If you have no quantified outcome, the case study isn't ready — flag this
to Jake and propose specific metrics he could ask the customer for.

### Step 7: Pull customer quotes

The Meltwater Japan house pattern uses 2–3 prominent customer quotes:
1. **Featured quote** — top of doc, attributed with photo (placeholder),
   captures the value proposition in customer's own words
2. **Mid-doc quote** — in the "why we chose Meltwater" or "how we use it"
   section
3. **Forward-looking quote** — in the "future outlook" section

Pull from:
- Gong transcripts (closing call, post-deploy check-in)
- Post-sale QBRs
- Direct outreach to customer for quote solicitation

Always mark `[DRAFT — pending customer approval]` next to every quote
until customer signs off in writing.

If no quotes available yet, suggest 2–3 quote prompts Jake could ask:
- "What's the single biggest change you've noticed since switching?"
- "How do you describe Meltwater to peers in your industry?"
- "What would you tell other PR/Marketing leaders considering this?"

### Step 8: Generate the document

Use the standard Meltwater Japan structure. Output as .docx (use the `docx`
skill if available) and save to:
`/mnt/user-data/outputs/case-study-[company]-[YYYYMMDD]-DRAFT.docx`

See `references/case_study_format.md` for the full section-by-section
template with worked examples from RICOH, NTT Docomo, Toei Animation.

### Standard structure (Meltwater Japan house format)

```
[Header tag — Marketing / PR & Communications / Sales / etc.]

[Customer Name]

[Brief company intro paragraph — what they do, scale, market position
 — 2–3 sentences]
[Photo placeholder: customer building / facility]

成果
[2–3 sentence outcome summary tying their challenge to the result]

導入製品
・[Product 1]
・[Product 2]
・[Product 3]

[FEATURED CUSTOMER QUOTE — DRAFT pending approval]
「[Quote — captures core value proposition]」
— [Name]様 [Company] [Department/Title]
[Photo placeholder]

Meltwater 導入以前の課題
「[Mid-quote from customer about challenge — DRAFT pending approval]」

[Paragraph describing the situation before Meltwater — pull from customer's
own words. Address: what was the workflow / org structure / approach
before? What were the gaps?]

Meltwaterを選定した理由
「[Quote from customer about why they chose Meltwater — DRAFT pending approval]」

[Paragraph on the evaluation process. Other tools considered. Why Meltwater
won — specifically. Champion's perspective if available.]

[Photo placeholder]

[Function]チームに不可欠な機能とは
「[Quote about feature usage — DRAFT pending approval]」

[Detailed paragraphs describing actual usage:
- Which features (PR向け機能, Engage, レポート, メディアリレーション, AI, etc.)
- Who uses them, with what cadence
- Specific workflows and examples
- Integration with other tools (Power BI, etc.)]

[Photo placeholder]

[Optional: Cross-organizational impact section, e.g., "国を越え、組織を越え、
[Company]全体でお客様の声を共有"]

[Paragraph describing how value extends beyond the original use case —
expansion to other teams, regions, business outcomes that were unexpected]

Meltwaterをご検討中の方へ
「[Customer's advice to peers considering Meltwater — DRAFT pending approval]」

[1–2 sentences of context for the advice]

今後に向けて
[Forward-looking statement from Meltwater perspective — how Meltwater
will continue to support this customer's growth and evolution. 2–3 sentences.]

[Optional: 当社がこれからさらにお手伝いできること — concrete commitments
about future support / product development direction]

[Standard CTA closing — already in marketing template, not in draft]
```

### Step 9: Deliver

Output:
1. The .docx draft (clearly marked "DRAFT — pending customer approval" on
   every page header)
2. Summary block:
   - Customer + industry + function
   - Top quantified outcome
   - Approval status
   - What's missing (quotes still needed / metrics to confirm / etc.)
3. List of items requiring customer confirmation before publication:
   - Each quote (verbatim approval needed)
   - Customer name + logo use
   - Specific metrics (especially competitive comparisons)
   - Any roadmap commitments mentioned
4. Suggested quote-solicitation prompts (if quotes missing)
5. Photo placeholders flagged for marketing to source

## Failure patterns to avoid

- ❌ Including customer name without explicit approval confirmation
- ❌ Reproducing verbatim quotes from Gong as "approved" — they need
  customer sign-off
- ❌ Vague outcomes ("improved their PR") — at least one quantified
  metric or it's not ready
- ❌ Listing 5+ pains — focus on the 2–3 that tell the cleanest story
- ❌ Generic capability descriptions instead of specific usage details
  ("they use media monitoring" vs. "the comms team monitors 12 specific
  brand and campaign keywords daily, surfacing top mentions to the 部長
  in a weekly digest")
- ❌ Forgetting the "DRAFT pending approval" marker on every version
- ❌ Naming competitors in the case study (acceptable to say "previous
  tools" generically)
- ❌ Drafting without quantified outcome — flag as incomplete and propose
  what to solicit from the customer instead
- ❌ Generic future-outlook section — should reference specific Meltwater
  roadmap items relevant to this customer's growth path
- ❌ Quotes too long — Meltwater house format uses 1–3 sentence quotes,
  not paragraph-long testimonials
- ❌ Mixing tone within quotes — every quote should sound like the SAME
  person in the SAME conversation, not stitched together from multiple calls
- ❌ Omitting the photo placeholders — marketing needs them flagged for
  production

## Approval flow reminder

After Jake reviews the draft:
1. Jake sends draft to customer for review and approval
2. Customer marks quotes as approved / requests edits
3. Once approved, the DRAFT marker can be removed
4. Approved version goes to marketing for production design + photography
5. Anonymized version (if customer doesn't want name used) can be used
   internally for sales without further approval

Never publish externally without recorded customer approval.

## Reference

For the full canonical structure with worked examples from RICOH, NTT
Docomo, Toei Animation, see:
`references/case_study_format.md`
