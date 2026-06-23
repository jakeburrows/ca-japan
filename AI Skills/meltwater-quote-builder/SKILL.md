---
name: meltwater-quote-builder
description: Generate Meltwater Japan sales quotes (お見積書 / 御見積書) as .docx files. Use this skill whenever the user (a Meltwater Japan sales rep, typically Jake) requests a quote for a prospect or customer — triggers include phrases like "〇〇社向けの見積書を作って", "見積書ドラフト", "お見積もりを作成して", "quote for X", "create a quote", or any time a customer name appears alongside pricing/proposal language. The skill bundles Meltwater's default pricing sheet (Minimum / Lite / Standard / Premium platform tiers plus add-ons like Newsletter, Influencer search, China SNS data, etc.) and produces a polished Japanese .docx quote matching Meltwater Japan's house format. Always confirm with the user whether the default pricing sheet applies before generating — enterprise/custom deals (e.g., 25+ users, API access, Explore+) require custom pricing outside this sheet. Workflow is draft → discuss adjustments → finalize. Do NOT freehand quotes — always use this skill.
---

# Meltwater Japan Quote Builder

## What this skill does

A skill for Meltwater Japan AEs (primarily Jake) to quickly and accurately
produce **quote documents (お見積書 / 御見積書)** for prospects or existing
customers, using the standard Meltwater Japan in-house format.

**Core principles:**
- Output MUST be a **.docx file** (never plain text)
- Use the default pricing sheet (`references/pricing_sheet.md`) as the
  **primary reference**
- When custom (off-sheet) pricing is needed, **always confirm with the
  user before proceeding**
- Workflow: **draft → discuss adjustments → finalize**
- All customer-facing content uses **maximum-formal Japanese keigo**

## When to use this skill

Trigger immediately on requests like:
- "Quote for [Company]" / 「〇〇社向けの見積書を作って」
- 「見積もりお願い」 / 「見積書ドラフト」
- "Create a quote" / 「クオート出して」 / 「ドラフトちょうだい」
- Any utterance where a customer name appears alongside contract terms
  (plan name, user count, term length)

## Workflow

### Step 1: Gather information

Organize what the user has provided. **Minimum required information:**

| Field | Example |
|---|---|
| Customer company name | Stellantisジャパン株式会社 |
| Department / contact | Marketing Coordination部 ドミニク・ウォーンズ様 |
| Platform plan | ライト / スタンダード / プレミアム etc. |
| User count | Plan default OR specified |
| Add-ons | ニュースレター, 活用サポートLv1, SNSアカウント分析, etc. |
| Contract term | 1 year / 2 years / 3 years |

**Common gaps and inference rules:**
- Contact name unknown → ask "ご担当者様のお名前と部署を教えていただけますでしょうか"
- User count not specified → use plan default (Lite=5, Standard=5, Premium=10)
- Term not specified → default to 1-year contract
- Payment terms not specified → default to "年額一括前払い（請求書発行後30日以内）"
- Quote date not specified → today's date
- Validity end date not specified → end of quarter the quote date falls in
  (issued Apr–Jun → 6/30, Jul–Sep → 9/30, etc.)
- Quote number not specified → auto-generate `MW-JP-{YYYYMMDD}-{CUST}-001`
  - CUST portion inferred from customer name (e.g., Stellantis→STEL,
    Toyota→TOYO, Sony Group→SONY)
  - Confirm with user if inference is uncertain

### Step 2: Reconcile against the pricing sheet (critical step)

Reference `references/pricing_sheet.md` to determine whether the requested
configuration is **supported by the default pricing sheet**.

**Supported (default) cases:**
- Plan: ミニマム / ライト / スタンダード / プレミアム
- User count: plan default or below
- Add-ons: only those listed on the pricing sheet
- Features: within pricing sheet scope

**Off-sheet (custom) cases** — always confirm with the user before
proceeding when any of these apply:
- User count exceeds plan default (e.g., Premium with 10+ users)
- Features not on pricing sheet (API integration, global broadcast
  monitoring 25,000ch, media contact DB, competitor profile 75-company
  setup, etc.)
- Product name differs from sheet tiers (e.g., Explore+, Enterprise)
- Non-standard discount rate (other than the standard 2-year 5%,
  3-year 10%)

**Confirmation message to the user** (when in JP context):

> 「お見積もり内容を確認させていただきます。今回のご要件は[XX]が
> デフォルト料金表外となりますが、以下いずれの方針でお進めいたしましょうか：
> 1. デフォルト料金表の範囲に収める形で再設計
> 2. カスタム見積として、金額・条件をご指示いただく
> 3. 別途料金表をお持ちでしたらお送りください」

### Step 3: Calculate pricing

Use unit prices from `references/pricing_sheet.md`.

**Standard formula:**
```
Annual = (plan monthly + Σ add-on monthly) × 12
Total = Annual × contract years
```

**With discounts applied** (only when sales judgment dictates):
```
2-year contract: Total = Annual × 2 × 0.95
3-year contract: Total = Annual × 3 × 0.90
```

Always confirm calculation results with the user before proceeding to
quote generation.

### Step 4: Generate draft quote

Use `scripts/generate_quote.py` to produce the .docx file.

**Execution:**

1. Create a JSON config file in the working directory
   (`/home/claude/quote-builder-workspace/`)
2. Run the script:
   ```bash
   python3 /mnt/skills/.../scripts/generate_quote.py \
     --config <config.json> \
     --output /mnt/user-data/outputs/<filename>.docx
   ```
   Note: the skill install path varies by environment — adjust to call
   `scripts/generate_quote.py` relative to the `SKILL.md` parent directory.

3. File name convention: `{customer_name}様_御中_お見積書_{YYYYMMDD}.docx`

### JSON config structure

The script accepts the following JSON. See the `build_quote()` docstring
in `scripts/generate_quote.py` for full details:

```json
{
  "customer": {
    "company": "顧客企業の正式名称",
    "department": "部署名（任意）",
    "contact": "ご担当者名（様付き、複数名は連名可）"
  },
  "quote_meta": {
    "quote_id": "MW-JP-YYYYMMDD-CUST-001",
    "issue_date": "YYYY-MM-DD",
    "valid_until": "YYYY-MM-DD"
  },
  "pricing": {
    "base_annual": 6000000,
    "contract_years": 1,
    "payment_terms": "年額一括前払い（請求書発行後30日以内）"
  },
  "discount_matrix": null,
  "product_name": "Meltwater Explore Lite ＋ Newsletter Add-on",
  "product_subtitle": "副題・補足説明",
  "service_items": [
    {"label": "ユーザー構成", "value": ["プラットフォームユーザー：5名", "..."]},
    {"label": "データ収集範囲", "value": ["...", "..."]},
    {"label": "検索・保存", "value": ["..."]},
    {"label": "レポーティング", "value": ["..."]},
    {"label": "サポート体制", "value": ["..."]}
  ],
  "biko_extra": ["案件特有の備考があれば追加"]
}
```

**When including a discount matrix** (only when sales judgment requires):
```json
"discount_matrix": {
  "description": "マトリクス上の説明文",
  "column_headers": ["締結特典なし", "① 特典A", "② 特典B"],
  "rows": [
    {"label": "1年契約", "values": [6000000, 4800000, 5400000], "annual_equiv": [null, null, null]},
    {"label": "2年契約（5%OFF）", "values": [11400000, 9120000, 10260000], "annual_equiv": [5700000, 4560000, 5130000]},
    {"label": "3年契約（10%OFF）", "values": [16200000, 12960000, 14580000], "annual_equiv": [5400000, 4320000, 4860000]}
  ]
}
```
Set to `null` when not including.

### Step 5: Present to user and iterate

1. After generating the draft, present the .docx via `present_files`
2. Summarize key assumptions (plan / user count / term / amount /
   discount applied) for user review
3. Ask: "Any corrections or additional requests?" (or in JP context:
   「修正点や追加のご要望はございますでしょうか」)
4. On revision instructions, update the JSON and regenerate
5. On user acceptance ("OK", "confirmed", "proceed with this",
   「これで OK」「確定」「これで進めます」) — workflow complete

## Service content table assembly

Standard row composition by plan tier. Combine with
`references/pricing_sheet.md`.

### Minimum row set (Lite / Standard / Premium)

```
製品 / ユーザー構成 / データ収集範囲 / 検索・保存 / レポーティング / サポート体制
```

### Add for Premium and above

```
+ AI機能（MIRA） / + 連携（SSO・Slack/Teams）
```

### Add for Custom / Enterprise

```
+ API連携 / + 競合分析 / + メディアリレーションズ
```

### Standard row content (copy-paste ready)

Reference the feature columns and the "sample quote reconciliation"
section in `references/pricing_sheet.md`.

## Output location and presentation

- Save the generated .docx to `/mnt/user-data/outputs/`
- Always present the file via the `present_files` tool
- After presenting, summarize the key points (amount / term / main
  conditions) in 3–5 lines

## Keigo and tone policy

- When responding to the user (Jake), match the language he's writing
  in — typically English, but switch to JP keigo if he writes in JP
- For JP-context acknowledgments to Jake, use 「承知いたしました」
  「かしこまりました」「承りました」 as appropriate
- The quote document body uses the established template phrasing
  (e.g., 「下記のとおりお見積もり申し上げます」)
- Customer name is always formatted with 「御中」「様」 as appropriate

## Bundled resources

- `references/pricing_sheet.md` — Meltwater Japan default pricing sheet
  (required reference)
- `references/quote_anatomy.md` — Detailed quote element specifications
- `assets/sample_stellantis.docx` — Stellantis-pattern sample (for
  format reference)
- `scripts/generate_quote.py` — Quote generation script

## Edge cases and notes

1. **Bundling multiple deals into one quote**: recommend separate
   quotes, but if user insists, group items under service_items
2. **Upsell quote for existing contract**: confirm current contract
   terms with user, then ask whether to show delta-only or full
   replacement
3. **Overseas subsidiary**: if currency or language is non-JPY /
   non-Japanese, not supported by default — ask user whether an
   English version is needed
4. **Tax-inclusive request**: standard is tax-exclusive. If
   tax-inclusive is requested, show the ×1.1 figure alongside
5. **PDF output request**: standard is .docx. PDF requires LibreOffice
   conversion (see docx skill)

## Failure patterns to avoid

- ❌ Setting a custom amount when configuration is off-sheet without
  asking the user
- ❌ Defaulting to the plan's maximum users when count is unspecified
- ❌ Returning the quote as plain text (must always be a .docx file)
- ❌ Adding sales rep info to the footer (e.g., "営業担当：Jake")
  without being asked
- ❌ Auto-including the discount matrix every time (sales judgment —
  only include when explicitly instructed)
