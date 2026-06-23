---
name: mira-pr-analysis-report
description: Create polished, consulting-style PR analysis HTML reports in Japanese by default, using the established burgundy business-report template for MIRA and Meltwater media analysis. Use when asked to turn MIRA, Meltwater, media, social, competitive intelligence, PR, corporate communications, IR, or source-backed findings into a professional standalone HTML report. Only create the report in English when the user explicitly asks for English.
---

# MIRA PR Analysis Report

## Purpose

Create a clean, board-ready HTML report that looks like a professional strategy-consulting memo rather than a generic generated webpage. Default to Japanese for all visible text unless the user explicitly requests English.

## Workflow

1. **Clarify output language**
   - Use Japanese by default.
   - Use English only when the user explicitly asks for English.
   - If the user asks for bilingual, create clearly separated Japanese and English sections rather than mixing languages in the same paragraph.

2. **Shape the story before writing HTML**
   - Start with the business outcome and decision implication.
   - Use a concise answer box with `結論` and `留意点`.
   - Follow with four concise finding tiles, then numbered sections.
   - Make recommendations action-oriented, not descriptive.

3. **Use the template standard**
   - Read `references/template-spec.md` before building or revising the report.
   - Use the burgundy brand accent, white background, thin rules, dense tables, and restrained chart blocks.
   - Avoid marketing-page tropes: no hero gradients, decorative cards, badges, emojis, large rounded panels, or “AI generated” phrasing.

4. **Build the HTML**
   - Prefer `scripts/render_report.py` when the report can be expressed as structured JSON.
   - Otherwise hand-author a single `index.html` using the same structure and CSS rules from `references/template-spec.md`.
   - Save user-facing outputs under the workspace `outputs/` directory.

5. **Quality check**
   - Parse the HTML with Python `HTMLParser`.
   - Extract visible text and verify the requested language.
   - Check for generic English labels in Japanese outputs, such as `Executive Summary`, `mentions`, `positive`, `negative`, `keyphrase`, `reviewed rows`, or internal-source caveats.
   - Confirm the page reads like a business report: answer first, implication-led, no filler, no raw process notes.

## Writing Rules

- Japanese tone: normal business Japanese, concise, direct, and suitable for corporate communications, IR, strategy, or executive stakeholders.
- English tone when requested: polished consulting-report English, not casual product copy.
- Keep source limitations factual but not distracting. Do not foreground internal tool inconsistencies unless the limitation changes the recommendation.
- Prefer labels such as `好意的`, `中立`, `懸念`, `広報上の読み`, `推奨アクション`, and `前提`.
- Keep proper nouns and technical abbreviations unchanged when they are standard, such as `Advantest`, `Meltwater`, `AI`, `HBM`, `SoC`, `EPIC`, or company names.

## Resource Use

- `references/template-spec.md`: visual, structural, and wording contract.
- `scripts/render_report.py`: deterministic renderer for structured report inputs.
