# Template Specification

Use this specification for professional Japanese business HTML reports.

## Visual System

- Page background: white.
- Primary accent: burgundy `#9b0048`.
- Dark accent: `#61002d`.
- Soft accent: `#f8edf3`.
- Text: near-black `#19171b`.
- Muted text: `#66616a`.
- Lines: `#ded9df`.
- Risk accent: muted ochre `#8f5a00`.
- Use thin rules, strong hierarchy, compact tables, and restrained chart blocks.
- Avoid blue unless the user provides a blue brand color.
- Avoid decorative gradients, large rounded card grids, badges, emojis, and marketing-hero layouts.

## Page Structure

Use this order unless the user explicitly asks otherwise:

1. Header
   - Small meta line: audience and period.
   - H1: report title.
   - Short lead sentence.
   - Right-aligned brand mark or company name when relevant.
2. Answer block
   - Left: `結論`
   - Right: `留意点`
3. Four finding tiles
   - `01` to `04`
   - Each tile: short heading plus one-line implication.
4. Numbered sections
   - `1. 話題量...`
   - `2. 示唆...`
   - `3. リスク...`
   - `4. 競合...`
   - `5. 推奨アクション`
   - `6. 追加で確認したい点`
   - `前提`

## Japanese Content Standards

- Default visible language is Japanese.
- Use normal business Japanese, not literal translation.
- Prefer:
  - `話題量` over `ボリューム`
  - `好意的` over `ポジティブ`
  - `懸念` over `ネガティブ`
  - `前提` over `Basis`
  - `推奨アクション` over `Recommended actions`
- Do not use labels like `Executive Summary`, `Corporate Communications`, `mentions`, `keyphrase`, or `reviewed rows` in Japanese reports.
- Avoid exposing internal retrieval mechanics unless directly relevant to trust.

## Chart Standards

- Use simple horizontal bar rows for small ranking/comparison views.
- Use burgundy bars for primary volume and muted gray/burgundy for secondary risk charts.
- Show compact values such as `17.3千件` in Japanese or `17.3k` in English.
- Keep chart subtitles factual and non-technical.

## Table Standards

- Use dense tables with a burgundy top rule.
- Header row uses soft burgundy background.
- Japanese standard columns:
  - `テーマ`
  - `話題量`
  - `好意的`
  - `中立`
  - `懸念`
  - `広報上の読み`

## Validation Checklist

- HTML parses successfully.
- All visible text is in the requested language.
- Japanese output contains no generic English labels except proper nouns or technical abbreviations.
- The first screen states the business conclusion and caveat.
- The report looks like a strategy memo, not a landing page.
