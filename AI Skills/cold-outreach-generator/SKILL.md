---
name: cold-outreach-generator
description: Generate cold outreach emails for Meltwater Japan prospects — single touches, sequences, webinar follow-ups, re-engagement, and trigger-event hooks. Trigger on "cold email to X", "outreach to [company]", "cold sequence", "webinar follow-up", "アウトバウンドメール", "プロスペクトメール", "コールド営業メール", "休眠リード再エンゲージメント", or any non-customer outreach context. Pulls MIRA for trigger events, auto-generates a personalized one-page coverage report per prospect (via the weekly-coverage-brief skill), and produces the Meltwater Japan house format (tailored insight hook → ご連絡した理由 transition → named customer references → tied-to-their-work value props → Calendly booking link). Always use for prospecting — never freehand cold outreach.
---

# Cold Outreach Generator (Meltwater Japan)

Produce prospecting emails to non-customer targets, matching the Meltwater
Japan house template that's actually closed deals (AOYAMA, Pizza Hut,
Baskin Robbins, Odakyu patterns). Output reads as consultative, insight-
anchored, with restrained keigo. The meeting hook is a personalized one-
page coverage report auto-generated for the prospect, and the ask is a
single Calendly booking link.

## When this skill applies

Jake (or any Meltwater AE) hands you one of:
- A prospect name + company (cold first touch)
- A trigger event signal (exec change, M&A, crisis, product launch,
  IR event, campaign) plus a target
- A webinar attendee list (warm follow-up)
- A dormant lead from CRM (re-engagement, gap >90 days)

You return a polished JP outreach email (or sequence) ready to send,
plus a personalized one-page coverage report PDF to attach.

## When NOT to use this skill

- Post-call follow-ups with engaged prospects → `follow-up-email-generator`
- Quote-related emails → `meltwater-quote-builder`
- First-meeting brief prep → `meeting-prep`
- Communications to existing customers (expansion, renewal) → handled separately

## Required input (ask if missing)

Minimum:
- Prospect company name (正式名称)
- Contact name + department (or "to be inferred" — use email pattern rules
  in project knowledge)
- Touch type: single cold / sequence / webinar follow-up / re-engagement /
  trigger event

Helpful but inferrable:
- Trigger event source (pulled from MIRA / web search if not provided)
- Persona seniority (担当 / 課長 / 部長 / 役員 — infer from title, but
  remember title is NOT included in the email itself)
- Industry (for named-customer selection and value-prop tuning)

## Workflow — do not skip steps

### Step 1: Pull MIRA for the trigger and prospect context

Query MIRA via `meltwater:ask`:

> "Recent news, press releases, exec mentions, and major campaigns for
> [Company] in the last 90 days. Include any named individuals
> (especially [contact name] if provided) and notable accomplishments
> with numbers where available."

Identify:
- The trigger signal — campaign, launch, exec change, IR event, crisis,
  partnership, sponsorship
- The specific accomplishments tied to the contact (if discoverable) —
  what they led, numbers achieved, project names, brand partnerships
- The industry challenge their work addresses (e.g., "SNS-to-purchase
  conversion / OMO" for retail-apparel; "ファン拡大" for entertainment;
  "ESG広報" for industrial)

If MIRA returns nothing, fall back to web search for
"[Company] [contact name] 2026" or recent press releases. If still
nothing, anchor on the company's most recent visible activity rather
than the contact's individual work.

### Step 2: Generate the personalized one-page coverage report

This replaces the manual screenshot attachments of the old workflow.

Invoke the `weekly-coverage-brief` skill (or use MIRA directly via
`meltwater:ask`) to produce a one-page PDF coverage brief for the
prospect company, covering the last 30 days.

The report becomes the lead deliverable: the email offers the report,
and the report is what gets shown on the meeting. Save the PDF in the
workspace and reference its filename in the handoff summary so Jake
knows what to attach when sending.

If the prospect is in a category where MIRA coverage will be thin
(e.g., very small B2B firms, very new entities), generate a brief that
focuses on category/competitor coverage instead and frame it as
"[Industry] 業界レポート" rather than "[Company] レポート".

### Step 3: Build the hook commentary (tailored prose, not bulleted)

The hook is a 2–3 sentence prose commentary — never a bullet list of
recent activities. It must:

1. Name 1–2 specific accomplishments with numbers/specifics where
   available
2. State **why** it was insightful or compelling from the sender's
   perspective (not generic admiration — a real observation)
3. Connect it to a broader industry challenge the prospect's work
   addresses

Worked example (AOYAMA / 宮下様):

> 先日、「新しい学校のリーダーズ」を起用されたTikTokキャンペーンが
> オリジナル動画で総再生回数500万回以上を達成されたこと、また
> モーニング娘。'24とのコラボプロジェクトをプロジェクト初期から
> 推進されたこと、非常に印象的でした。SNSから購買・OMOへの導線
> という難しい課題に真正面から取り組まれている姿勢に、共感する
> ところが大きくございます。

The commentary must feel earned. If the contact has no individually
attributable accomplishments, anchor the commentary on the company's
recent campaign/news instead, and address the company rather than
the individual. Never invent accomplishments or numbers — only use
what MIRA / public sources confirm.

### Step 4: Select named customers for industry credibility

Pick 2–3 named Meltwater customers in the prospect's industry to
reference in the credibility line. Default mapping (extend from project
knowledge customer list as needed):

- **Fashion / Apparel**: AOKI, ファーストリテイリング, アダストリア
- **Food & Beverage (QSR)**: Pizza Hut, Baskin Robbins, スターバックス
- **Transit / Rail / Real estate**: 小田急電鉄, JR系
- **Beauty / Cosmetics**: 資生堂, コーセー
- **Auto**: トヨタ, 日産, ホンダ
- **Entertainment / Media**: 東映アニメーション, 集英社系
- **Telco / IT**: NTTドコモ, リコー
- **Financial services**: 大手銀・証券系（要確認）

Frame: "Meltwaterは[業界名]業界において、[名前1]、[名前2]、[名前3]と
お取引させていただいており、各社の[業務領域]をご支援しています。"

If the prospect's industry has no named Meltwater customer in project
knowledge, use the nearest adjacent industry and frame as
"近接業界（例：ファッション・小売業界）において..." Never fabricate
customer names.

### Step 5: Build the value props (4 bullets, tied to their work)

Choose 4 bullets tailored to the contact's specific area of responsibility.
These should feel like a direct answer to the accomplishments named in
Step 3.

**Marketing / Campaign / Brand leads:**
- TikTok/Instagram/Xを横断した投稿ごとのリーチ・エンゲージメント計測
- キャンペーン前後のブランド話題量と感情分析（ポジティブ／ネガティブの内訳）
- 競合他社（[Named direct competitors of the prospect]）との認知・話題量の
  リアルタイム比較
- 次回施策に向けたトレンドワードとオーディエンス属性のインサイト

**PR / Communications leads:**
- ニュース・SNS・TVを横断した露出量と主要媒体の可視化
- リリース・記者発表の反響を定量・定性（感情傾向等）で振り返り
- 競合他社（[Named direct competitors]）の広報施策のベンチマーク
- ネガティブ兆候・炎上初動の早期検知

**Insights / CMO leads:**
- ソーシャルデータを活用した消費者調査・カスタマーインサイト
- ブランド健康度（SOV／感情／話題化要因）の継続モニタリング
- 競合ブランドとの差異化ポジションの可視化
- 次期戦略策定に向けたカテゴリトレンド分析

Adapt bullets to the specific accomplishments named in Step 3 — they
should feel directly responsive to what the contact is working on,
not boilerplate.

**Note on competitors:** Naming the prospect's competitors in the
comparison bullet (e.g., AOKI, スーツセレクト for AOYAMA) is encouraged
and grounds the value. Do NOT name Meltwater's competitors (other
social listening / media monitoring tools).

### Step 6: Draft the email

Structure exactly:

```
[Company name (正式名称)]
[Department only — NO title]
[Last name]様

突然のご連絡で大変失礼致します。
Meltwater Japanのバロウズと申します。

先日、[article source / news context]にて[last name]様のご活躍を
拝読いたしました。
[Tailored hook commentary from Step 3 — 2–3 sentences naming specific
accomplishments + WHY insightful + empathy line connecting to industry
challenge]

ご連絡した理由をお伝えさせてください。

Meltwaterは[their industry]業界において、[2–3 named customers from
Step 4]とお取引させていただいており、各社の[specific support areas —
e.g., UGC分析、SNSパフォーマンス計測、インフルエンサー効果の可視化、
競合ブランドとのベンチマーク分析]などをご支援しています。

[Last name]様がご担当されているような、[specific area of their work
e.g., インフルエンサー・タレント起用キャンペーン]においては特に、
以下のような点でお役に立てると考えております。

・[value prop 1 from Step 5]
・[value prop 2]
・[value prop 3]
・[value prop 4]

SNSの数字を「感覚」ではなく「データ」で語れるようになることで、
社内での施策承認や予算獲得にも説得力が増すと、多くのお客様から
お声をいただいています。

もしよろしければ、オンラインにて30分ほどお時間をいただき、
実際に「[Their company / brand]」の関連データをお見せしながら
ご説明できればと思います。

下記のリンクよりご都合の良い日時をお選びいただけますと幸いです。
https://calendly.com/jake-burrows-meltwater/30min

お忙しいところ恐れ入りますが、ご検討の程お願い致します。
以上、引き続きよろしくお願い致します。

Meltwater Japan
バロウズ
```

### Step 7: For sequences, draft the full cadence

If touch type is "cold sequence", produce 5 touches over 28 days:

| Touch | Day | Angle | Notes |
|---|---|---|---|
| 1 | 0 | Trigger hook + tailored commentary + report offer | Full structure as Step 6 |
| 2 | +5 | Different angle — same trigger, different value lens | Shorter, references the unread first touch lightly |
| 3 | +10 | Deeper social proof — share a specific customer story (1 named customer in their industry, 2–3 lines on what we helped them measure) | Reference 1 named customer in detail |
| 4 | +18 | Softer ask — share a relevant insight or category trend unprompted ("ご参考までに") | No meeting ask, just value-add |
| 5 (break-up) | +28 | Acknowledge no response → offer to close loop | Brief, polite, leaves door open |

Each touch must carry a new piece of value. Never "just checking in."
All touches use the new 宛名 format (last name + 様, department only,
no title) and the Calendly link (no date slot lists).

The break-up email pattern:

```
[Last name]様

度々のご連絡となり恐れ入ります。

これまで数度ご連絡を差し上げてきましたが、ご返信を頂戴できていない
状況のため、現時点でのご検討は難しいかと拝察いたしました。

タイミングが合いましたら、改めてご連絡させていただけますと幸いです。
また、[last name]様にとって最適なタイミングがございましたら、お気軽に
お知らせください。

引き続き、どうぞよろしくお願いいたします。

Meltwater Japan
バロウズ
```

### Step 8: Run the pre-output checklist

Before delivering, verify:

**宛名:**
- Company (正式名称) included?
- Department only — NO title?
- Last name + 様 (no first name)?

**Opening:**
- 突然のご連絡で大変失礼致します?
- Self-intro: と申します (cold) NOT でございます (warm)?

**Hook:**
- Tailored prose commentary (NOT a bullet list of activities)?
- Names specific accomplishments with numbers/details where available?
- States WHY insightful from sender's perspective?
- Connects to industry challenge / empathy line?

**Transition:**
- ご連絡した理由をお伝えさせてください included?

**Credibility:**
- 2–3 named Meltwater customers in their industry referenced?
- Specific support areas listed (UGC分析, SOV, sentiment, etc.)?

**Value props:**
- 4 bullets tied to specific area of contact's work?
- Includes the prospect's direct competitors in the benchmark bullet
  (where relevant)?
- No Meltwater competitor names mentioned?

**Soft proof + ask:**
- 「感覚」ではなく「データ」で語れる soft-proof line?
- Offer for 30-min online meeting with their data shown?
- Calendly link: https://calendly.com/jake-burrows-meltwater/30min?

**Close:**
- お忙しいところ恐れ入りますが、ご検討の程お願い致します。
  以上、引き続きよろしくお願い致します?
- Signature: Meltwater Japan / バロウズ?

**Deliverable:**
- Personalized one-page coverage report PDF (from Step 2) generated
  and filename noted for Jake?

**Style:**
- One ask only (the meeting via Calendly)?
- Verb formality consistent (致します vs いたします — pick one)?
- 様 used (never さん)?
- No JP/EN mixing within the email body?

### Step 9: Deliver

Output structure:

1. The email(s) — ready to paste
2. Trigger source: which MIRA signal / news article anchored the hook
3. Named customers chosen + why (industry fit rationale)
4. Value props selected + why (function fit rationale)
5. Cadence summary (if sequence): which touch on which day
6. **Filename of the one-page coverage report PDF** (from Step 2) —
   Jake attaches this when sending
7. Note on email address inference (if applicable — point to email
   pattern rules in project knowledge)
8. Reminder for Jake: send the Calendly link + attach the coverage
   report PDF

## Failure patterns to avoid

- ❌ Bullet-point hook listing instead of tailored prose commentary
- ❌ Full name in 宛名 (must be last name only)
- ❌ Including title in 宛名 (department only)
- ❌ Generic openings ("I hope this finds you well") instead of an
  article-referenced tailored hook
- ❌ Generic admiration in the hook ("素晴らしいご活躍") without
  naming specific accomplishments or stating why insightful
- ❌ Naming Meltwater's competitors (other listening tools) in cold
  outreach — naming the prospect's direct competitors in the
  benchmark bullet IS OK and encouraged
- ❌ Generic value props — must be tied to the contact's specific area
  of responsibility
- ❌ Missing ご連絡した理由をお伝えさせてください transition
- ❌ Date-slot lists (日程候補日) — replaced by Calendly link
- ❌ Forgetting to generate the personalized one-page report in Step 2
- ❌ Attaching static solution screenshots — replaced by MIRA-generated
  coverage report
- ❌ "Just checking in" or "I wanted to follow up" — every touch needs
  a new value angle
- ❌ Multiple asks in one email (one ask only: book via Calendly)
- ❌ Over-keigo to the point of evasiveness — be commercially direct
  even in restrained keigo
- ❌ Pasting MIRA output verbatim — synthesize into one clean line
- ❌ Mixing JP/EN within a single email body
- ❌ Drafting without checking ICP fit first (don't waste touches on
  disqualified targets — see project instructions for ICP)
- ❌ Verbatim copy from closed/won templates — always adapt the hook
  to the specific prospect
- ❌ Fabricating Meltwater customer names or prospect accomplishments
  not confirmed by MIRA / public sources

## Notes on email address inference

When recipient email is not provided, infer using rules in project
knowledge (`firstname.lastname@company.co.jp` default, cross-checked
against existing contacts). Mark inferred addresses as "unverified —
confirm via LinkedIn or call" in delivery.

## Reference

For the exact structural templates and worked examples, see:
`references/outreach_templates.md` — annotated templates with the
AOYAMA / closed-won example showing the new tailored-hook + named-
customers + Calendly structure.
