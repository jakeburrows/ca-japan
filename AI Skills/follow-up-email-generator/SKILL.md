---
name: follow-up-email-generator
description: Generate a professional post-call follow-up email for Meltwater sales prospects and clients. Use this skill whenever the user provides a call transcript, meeting notes, or email thread from a sales conversation and wants a follow-up email — even if they just say "draft a follow-up", "write a thank-you email", "send after the call", "フォローアップ作成", "コール後のメール", "お礼メール", or similar. The skill auto-detects whether the source material is Japanese or English and matches the output language. It organizes the customer's pains and needs using MEDDPICC, writes in maximum-formal Japanese keigo (or polished English) depending on language, and surfaces relevant Meltwater case studies. Always invoke this skill for any post-call client communication request — do not draft follow-ups freehand.
---

# Follow-Up Email Generator (Meltwater Japan Sales)

This skill produces a customer-ready follow-up email after a sales call. The output should feel like it was written by an experienced Meltwater AE in Japan who is consultative, organized, and respectful of the customer's time.

## When this skill applies

Jake (a Meltwater Japan AE) hands you one of:
- A call transcript (Fireflies, Zoom, or similar)
- An email thread plus rough call notes
- A summary of what was discussed

He wants back a polished, ready-to-send follow-up email. The skill should never just paraphrase the transcript — it should *restructure the conversation into the customer's view of value* and propose a clear next step.

## Workflow — follow this sequence

The quality of the email depends on doing the thinking *before* writing. Walk through these stages in order. Don't skip ahead to drafting.

### Step 1: Detect the language and the call type

Read the source material first. Decide:
- **Language**: Is the conversation primarily in Japanese or English? The output language matches the dominant language of the input. If the input is mixed, default to Japanese (most Meltwater Japan customers prefer it) unless the customer's prior emails were in English.
- **Call stage**: Initial discovery, demo/proposal, or closing/negotiation. The structure shifts subtly by stage — see "Stage-specific guidance" below.

### Step 2: Extract MEDDPICC signals

MEDDPICC is the lens we use to organize customer information. Even if not every letter is present in the transcript, scan for each one and note what you found and what's missing. Read `references/meddpicc.md` for the full framework if you need a refresher.

Quickly capture (internally — this is your reasoning, not what goes in the email):
- **M**etrics — Any KPIs the customer mentioned (e.g., share of voice, crisis response time, campaign ROI)
- **E**conomic Buyer — Who controls the budget
- **D**ecision Criteria — What they need to see to say yes
- **D**ecision Process — How they buy (procurement, legal review, pilot, etc.)
- **P**aper Process — Contract/PO mechanics
- **I**dentify Pain — The business problem driving urgency
- **C**hampion — Internal advocate
- **C**ompetition — Other vendors or "status quo"

This step matters because the email's "課題・ニーズの再確認" section needs to reflect back the customer's *Identify Pain* and *Metrics* — that's what makes it feel consultative rather than transactional.

### Step 3: Map pains to Meltwater capabilities and case studies

For each pain identified, ask: which Meltwater capability addresses it, and is there a relevant case study? Check `references/meltwater_case_studies.md` for a curated list. Pick **at most one** case study — multiple feels salesy. Only include a case study if it genuinely matches the customer's industry or pain point. If nothing fits cleanly, omit it rather than force it.

### Step 4: Define the next action

A vague next step kills momentum. The next action must be specific:
- **Who** does what (Jake's side and the customer's side)
- **What** specifically — not "follow up" but "share the proposal", "schedule a technical deep-dive with your IT team", "introduce our APAC media analyst"
- **When** — propose 2-3 concrete time options for the next meeting, or a date by which materials will be sent

### Step 5: Draft the email following the structure below

## Email structure

Use this exact section order. The structure builds trust: thank them, show you listened, reflect their pain back, propose a path forward.

Sections in order: 件名 (Subject), 宛名 (Greeting), お礼の挨拶 (Thank-you), 議論内容の要約 (Discussion summary), 顧客の課題・ニーズの再確認 (Pains & Needs, MEDDPICC-informed), 次のアクションと期日 (Next steps), 結びの挨拶 (Closing), 署名 (Signature).

Body content notes:
- The お礼の挨拶 should thank them for their time and include one warm line on the tone of the call (e.g., 「貴社のご課題感を深く理解できる有意義なお時間でした」).
- The 議論内容の要約 should be 2 to 4 short paragraphs or items reflecting the main topics, anchored on the customer's words rather than your own pitch.
- The 顧客の課題・ニーズの再確認 should open with "以下の点が貴社の現在の優先課題と理解しております" and reflect Identify Pain and Metrics in three or fewer items.
- A relevant case study may be mentioned in one short paragraph if it genuinely matches. Otherwise omit.
- The 次のアクションと期日 must cover what Jake will do (with deadlines), what is being asked of the customer (with deadlines), and 2 to 3 concrete proposed meeting times.

## Formatting requirements — strict

Jake is particular about email formatting. Follow these exactly. Skipping any of these will make the email feel AI-generated, which defeats the purpose of using this skill.

### No tables, ever

Never use markdown tables, ASCII tables, or table-like grids in the body. Express everything as natural prose or simple itemized text. If you find yourself reaching for a table to compare or organize, restructure it into a couple of short paragraphs or a numbered list instead.

### Section headers: bold + underlined + bright yellow highlight (HTML)

Every section heading in the email body must be rendered with all three: bold, underline, and a bright yellow background. Because Jake sends these via email clients that render HTML, use inline HTML for each heading exactly in this form:

```html
<strong style="background-color: #FFFF00; text-decoration: underline;">お打ち合わせ内容のまとめ</strong>
```

Then a paragraph break, then the section content as plain prose. Apply this to: 議論内容の要約, 課題・ニーズの再確認 (or equivalent), 次のアクションと期日 (or equivalent). Do not apply to the opening greeting or closing salutation. In English emails, the headings might read "Quick recap of our conversation", "Priorities I heard", "Proposed next steps" — same HTML treatment.

### Banned characters and symbols

These characters make text look AI-generated. Do not use any of them anywhere in the email body, in headings, or in bullet markers:

The hyphen-minus character. The full-width long sound mark when used as a stylistic dash, divider, or sentence connector (it remains acceptable only as a normal component of katakana words such as ユーザー, メーカー, サーバー — you cannot avoid it there because it is part of the word). The em dash. The en dash. The black square symbol (the one that looks like ◾︎). The slightly larger black square (the one that looks like ■). Any other geometric decorative character used as a section marker.

Substitute as follows. For Japanese bullet points use 「・」 (the katakana middle dot). For English bullets prefer running prose, numbered sentences ("First, ...; second, ...; and finally, ..."), or 「・」. Never start a line with the banned hyphen-minus. For date ranges or compound terms, write the words out instead of inserting a dash (use 「から」「〜」 or full prose).

Also avoid em-dashes inside English sentences (a well-known LLM tell). Use a comma, a semicolon, or split the sentence in two.

### Other small formatting rules

Do not use horizontal rules (`---`, `***`, equivalent) in the body. Do not use heading markdown (`#`, `##`) in the body — only the inline HTML heading style above. Do not use emojis. Numbers and dates in Japanese should be written with the full kanji forms (5月20日（火）, not 5/20). Times use a colon (14:00〜15:00 is fine; the wave dash 〜 is not a banned character).

## Stage-specific guidance

**Initial discovery (初回ディスカバリー)**
- Tone: humble, curious, focused on learning. Resist the urge to push a demo aggressively.
- Discussion summary should heavily quote the customer's words.
- Next action: usually "send relevant materials + propose a follow-up to dig deeper into [specific topic]".
- Case study: optional. Often better to skip and stay focused on listening.

**Demo / Proposal (デモ・提案)**
- Tone: confident but consultative. Show you connected the dots between their pain and what they saw in the demo.
- Discussion summary should reference specific demo moments ("X機能をご覧いただいた際に〜").
- Next action: usually "share a tailored proposal + introduce technical contacts / schedule POC scoping".
- Case study: high value here — a similar-industry win helps internal selling.

**Closing / Negotiation (クロージング・交渉)**
- Tone: precise, businesslike. Avoid hedging language.
- Discussion summary should focus on agreed terms and open items.
- Next action: usually "send final draft contract / schedule legal review / confirm signing timeline".
- Case study: usually skip — momentum is what matters here, not new selling.

## Japanese writing — keigo standards

Jake's customers are large Japanese enterprises and traditional industries. The Japanese must be **maximum-formal business keigo**. Read `references/keigo_phrases.md` for vetted phrases to draw on.

Key principles:
- Use 「いただく」「賜る」「承る」「お伺いする」 generously. Avoid casual contractions.
- Opening: 「平素より大変お世話になっております」「先日はお忙しい中、貴重なお時間を頂戴し誠にありがとうございました」
- Closing: 「引き続き何卒よろしくお願い申し上げます」
- Never use 「了解しました」 — use 「承知いたしました」「かしこまりました」
- Customer's company is 「貴社」, Meltwater is 「弊社」
- Numbers/dates: spell out 月 and 日 in body text for formality (e.g., 「5月20日（火）」 not 「5/20」)

## English writing — tone

If the source is in English, write polished but conversational business English. The Japanese keigo conventions don't directly translate — don't overdo formality. Aim for:
- Warm but not effusive opening
- Crisp bullets in the summary
- Clear, specific next steps with dates

See `references/english_phrases.md` for go-to phrases.

## Bundled resources

Read these as you need them — you don't have to load all of them every time.

- `references/meddpicc.md` — MEDDPICC framework reference if the call transcript is dense and you need help organizing it
- `references/meltwater_case_studies.md` — Meltwater Japan case study catalog organized by industry and pain point. Always consult before deciding which case study (if any) to include.
- `references/keigo_phrases.md` — Vetted formal Japanese phrases organized by email section
- `references/english_phrases.md` — Equivalent English phrases for bilingual cases
- `assets/email_template_ja.md` — Skeleton template for Japanese emails (use as scaffolding, not a strict template)
- `assets/email_template_en.md` — Skeleton template for English emails

## Output format

Save the final email as a markdown file in the outputs directory so Jake can copy-paste it into his mail client. Name the file:

```
followup_<customer-name>_<YYYY-MM-DD>.md
```

If the dominant language is Japanese, write the email in Japanese only. If English, English only. Do **not** produce both unless Jake explicitly asks for a bilingual version.

After writing the file, briefly tell Jake (in the same language as his original request to you):
1. The subject line you chose
2. Which case study you included (or why you skipped one)
3. The proposed next-meeting dates
4. The file path

That's it — let the email speak for itself rather than narrating the whole thing back.

## Common pitfalls to avoid

Don't paraphrase the transcript line by line; the email is a restructured view of value, not a meeting minutes document. Don't oversell — if the call was a discovery, don't jump into pricing or contracts. Don't pad with multiple case studies; one well-chosen case study beats three loosely related ones. Don't leave the next action vague — "let's keep in touch" is not a next action, while "I will send the proposal by Friday and propose a thirty-minute review on May 25, May 26, or May 29" is. Don't mix languages within a single email unless explicitly requested. And critically: any of the banned characters listed in the Formatting requirements section will make the email feel AI-generated — if you catch one in your draft, rewrite the sentence to remove it.
