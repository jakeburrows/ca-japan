---
name: champion-prospecting
description: >
  Meltwater Japan の新規営業担当向け：対象企業のマーケティング・広報・CX・デジタル担当者（チャンピオン候補）を特定するためのリサーチスキル。
  企業名を受け取り、(1) Project内のSalesforce Contactsから既存連絡先とメールパターンを抽出、(2) Web検索で企業背景を取得、(3) 担当〜課長〜部長〜執行役員〜CMO/CCOまで全階層をカバーする日英キーワードでWeb検索、(4) Lusha と (5) ZoomInfo で英日両言語の人物検索を行い、Web検索で漏れた人物を補完する。
  人事・経理・法務・物流・店舗運営など Meltwater 製品と無関係な部署の人物は除外フィルターで自動的に外す。
  新発見champion候補は既存SF連絡先と突合し、SFステータス・確認済メール・推定メール（信頼度ラベル付き）を併記してExcelに出力する。
  以下のようなトリガーで必ずこのスキルを使うこと：
  「〇〇のチャンピオンを探して」「〇〇社の担当者を調べて」「〇〇のキーパーソンを特定して」
  「〇〇に対してアプローチするためのリサーチをして」「〇〇社のマーケ担当や広報担当は誰？」
  「新規開拓のための事前調査」など、企業名を伴うリサーチ・営業準備のリクエスト全般。
---

# Champion Prospecting スキル

対象企業のマーケティング・広報・CX・デジタル担当者（＝Meltwaterを使う可能性が高いチャンピオン候補）を
Salesforce既存連絡先 + Web検索 + Lusha + ZoomInfo を組み合わせて特定し、メール推定込みのExcelレポートとして出力するスキル。
**担当〜CMOまで全階層をカバー**し、**Meltwater無関係部署は除外**する。

---

## ステップ 1：企業名を確認する

ユーザーが企業名を提供していない場合は必ず確認すること。

---

## ステップ 1.5：Project内のSalesforce Contactsを参照する（必ず最初に実行）

Project Knowledge 内に Salesforce からエクスポートされた Contacts ファイル（CSV / XLSX / TSV）が存在するか確認する。
典型的なファイル名パターン：`*contacts*`, `*sf*`, `*salesforce*`, `territory*`, `accounts*` 等。

### 1.5.1 ファイル発見・読み込み

- ファイルが見つかったら `pandas` で読み込み、想定カラム（Account Name / Company / Name / First Name / Last Name / Email / Title / Phone 等）を検出する。
- カラム名はファジーマッチで判定（「Account」「Company」「会社名」→ 企業名カラム）。
- 対象企業名で**部分一致フィルター**を実行。

### 1.5.2 既存連絡先の抽出

対象企業に紐づくContactsを取得し、以下のフィールドを保持：
- `sf_last_name`, `sf_first_name`, `sf_full_name`
- `sf_email`（確認済メール）
- `sf_title`、`sf_phone`、`sf_account_name`、`sf_record_id`

### 1.5.3 メールパターンの推定

既存メールから企業のメール命名規則を推定する。日本企業で頻出するパターン：

| パターン | 例（小田 寛 → Hiroshi Oda） |
|---|---|
| `firstname.lastname@domain` | hiroshi.oda@pizzahut.jp |
| `lastname.firstname@domain` | oda.hiroshi@pizzahut.jp |
| `firstinitial.lastname@domain` | h.oda@pizzahut.jp |
| `lastname.firstinitial@domain` | oda.h@pizzahut.jp |
| `firstname_lastname@domain` | hiroshi_oda@pizzahut.jp |
| `firstnamelastname@domain` | hiroshioda@pizzahut.jp |
| `lastnamefirstname@domain` | odahiroshi@pizzahut.jp |
| `firstinitiallastname@domain` | hoda@pizzahut.jp |

**信頼度ラベル：** 高（3件以上同一パターン）/ 中（2件同一 or 1件+明確な規則）/ 低（1件のみ or 混在）/ N/A（既存連絡先0件）

### 1.5.4 SFファイルが見つからない場合

`sf_data_available = False` でマーク。メール推定は会社HPドメインのみベース（信頼度＝N/A）。

---

## ステップ 2：Web検索で企業背景を取得する

`web_search` を使い、対象企業の概要・規模・主要役員・事業内容・直近のニュースを取得。

推奨クエリ例：
- `"{企業名}" 会社概要 主要役員`
- `"{企業名}" マーケティング戦略 広報`
- `"{企業名}" 最新ニュース 2025 2026`

取得した情報は `company_info` に格納：`name` / `industry` / `size` / `founded` / `headquarters` / `description` / `competitors` / `key_executives` / `funding`

---

## ステップ 3：WebSearch で全階層キーワード検索を実行する

以下の**4階層 × 各カテゴリ**のクエリを `web_search` で実行する。
`{企業名}` を実際の会社名に置き換える。

> **設計方針（重要）：クエリは引用符で囲まず、検索エンジンのファジーマッチを活用する。**
> 引用符で完全一致を強制すると「マーケティング部 部長」（スペース有）「マーケティング統括部長」「デジタルマーケティング部 部長」「グローバルマーケティング部長」等の変形を取りこぼすため。
> 検索結果が極端にノイズが多い場合（例：企業名のみマッチして役職と無関係な記事ばかり）に限り、企業名のみを引用符で囲むことを許容する。

### 3.1 部長・課長・担当階層（Manager / Director tier）— 必須21クエリ

```
1.  {企業名} マーケティング部長
2.  {企業名} 広報部長
3.  {企業名} マーケティング課長
4.  {企業名} 広報課長
5.  {企業名} マーケティング担当
6.  {企業名} 広報担当
7.  {企業名} SNS担当
8.  {企業名} マーケティング部
9.  {企業名} 広報部
10. {企業名} 広報課
11. {企業名} マーケティング課
12. {企業名} SNS 運用
13. {企業名} デジタル マーケティング
14. {企業名} CX部長
15. {企業名} CX担当
16. {企業名} 営業企画部長
17. {企業名} 営業企画課長
18. {企業名} 営業企画部
19. {企業名} 商品企画部長
20. {企業名} 調査部
21. {企業名} コーポレートコミュニケーション
```

### 3.2 役員・C-Suite階層（Executive / C-Level tier）— 必須9クエリ

```
22. {企業名} CMO Chief Marketing Officer 最高マーケティング責任者
23. {企業名} CCO Chief Communications Officer 最高広報責任者
24. {企業名} CXO Chief Experience Officer 顧客体験責任者
25. {企業名} CDO Chief Digital Officer デジタル責任者
26. {企業名} 執行役員 マーケティング 広報 デジタル CX
27. {企業名} 取締役 マーケティング 広報 デジタル
28. {企業名} マーケティング本部長 マーケティング本部
29. {企業名} 広報本部長 コミュニケーション本部
30. {企業名} CGO Chief Growth Officer 事業開発 経営企画 役員
```

各検索結果から以下を抽出：
- **氏名**、**役職・部署**、**発言・コメント・活動内容**
- **情報源のタイトルとURL**、**掲載日**、**検索ヒットしたキーワード**

> **抽出時の判断指針：**
> ファジーマッチで広く拾うため、検索結果には対象企業以外の記事も混ざる可能性がある。
> 各結果について「対象企業の人物か」「Meltwater関連性のある役職か」を必ず人手判断で確認してから抽出する。
> 役職の表記揺れ（「部長」/「部 部長」/「ディレクター」等）は同一階層として扱う。

---

## ステップ 4：Lusha で担当者を補完検索する

### 使用ツール
- `Lusha:companies_search`、`Lusha:prospecting_contact_filters`、`Lusha:prospecting_contact_search`、`Lusha:prospecting_contact_enrich`

### 検索ロジック（4階層 × 4ロール × 日英2言語）

**ロール（4カテゴリ）**
- PR / 広報
- Communications / コミュニケーション / コーポレートコミュニケーション
- Marketing / マーケティング
- CX / Customer Experience / カスタマーエクスペリエンス

**レベル（4階層）— 役員層を追加**
- **C-Level / Executive / 役員 / 取締役 / 執行役員 / 本部長 / CMO / CCO / CXO / CDO（NEW）**
- Director / 部長
- Manager / 課長 / マネージャー
- Specialist / 担当 / スペシャリスト

→ 計 4 × 4 = 16通り × 日英 2言語の検索パターンを試みる。
Lushaの`seniority`フィルターを使用する際は、`prospecting_contact_filters(type="seniority")`で「C-Suite」「VP」「Director」等のIDを事前取得してから検索する。

---

## ステップ 5：ZoomInfo で担当者をさらに補完検索する

`tool_search(query="ZoomInfo contact search company")` でツール特定。
**ステップ4と完全に同じロジック**（同4階層 × 4ロール × 日英2言語）。
ツール未発見の場合はユーザーに報告し Web + Lusha + SF のみで進める。

---

## ステップ 6：情報を整理・統合する（除外フィルター・SF突合・メール推定）

### 6.0 除外フィルター（必須・最初に実行）

以下の部署・役職に該当する人物は、たとえ氏名が判明していても **champion 候補から完全除外** する：

**完全除外リスト：**

| カテゴリ | 含まれるキーワード |
|---|---|
| 人事系 | 人事部 / 人事課 / 採用 / 採用トレーニング / HR / Human Resources / Recruiting / Talent / 教育研修 / 労務 |
| 経理・財務系 | 経理部 / 財務部 / Finance / Accounting / Treasury（※CFOは予算決裁者として「参考連絡先」シートに記録） |
| 法務・コンプライアンス | 法務部 / Legal / Compliance / リスク管理 |
| 総務・庶務 | 総務部 / General Affairs / Administration / 庶務 |
| 物流・SCM | 物流部 / SCM / Logistics / Supply Chain / 購買 / Procurement |
| 製造・R&D（食品） | 製造部 / 生産管理 / Production / R&D（食品開発・調理） / 品質管理 / QA / QC |
| 店舗・FC運営 | 店舗運営 / Store Operations / 店長 / スーパーバイザー / SV / エリアマネージャー / FC運営 / フランチャイズ |
| 情報システム | 情報システム部 / IT Department / 社内SE / インフラ（※martech/CXを兼任する場合は除く） |
| 営業（現場・店舗営業） | 営業部 / 法人営業 / 店舗営業 / 卸営業（※「営業企画」は除外しない — マーケ寄りのため） |

**例外規定（除外しない場合）：**
- 上記部署でも、肩書きに「マーケティング」「広報」「PR」「CX」「デジタル」「DX」「CRM」「データ活用」「コミュニケーション」「ブランド」のいずれかが含まれる場合 → 除外しない（職務がマーケ/CX領域に踏み込んでいる）。
- CFO / 経営企画役員 → 完全除外せず「参考連絡先」として priority=★ で記録（予算決裁・経営アジェンダで関わる可能性のため）。
- 代表取締役・社長 → 完全除外せず priority=★★ で記録（経営アジェンダの最終承認者として）。

除外した人物については内部ログ（`excluded_people` 配列）に「除外理由」とともに記録しておき、最終Excelの「除外ログ」シートに参考表示する。

### 6.1 SF既存連絡先との突合

ステップ1.5で取得した既存SF連絡先と、新発見champion候補を**氏名ベースで突合**：

- **完全一致**（姓＋名）→ `sf_status = "Already in SF"`、SFのメール・電話・SF登録役職をそのまま採用
- **姓のみ一致 or 部分一致** → `sf_status = "Possible match (要確認)"`、両情報を保持
- **不一致（新規）** → `sf_status = "New"`

### 6.2 メール推定（新規候補のみ）

`sf_status = "New"` の候補について、ステップ1.5で推定したパターンを適用：

1. 氏名を**ヘボン式ローマ字**に変換（複数読みは最頻出を採用、第2候補も併記）
2. 推定パターンを適用（例：`firstname.lastname@pizzahut.jp` → `kohei.yabuuchi@pizzahut.jp`）
3. SFデータがない場合は会社HPドメイン + 標準パターン（`firstname.lastname@domain`）、信頼度＝低 or N/A

### 6.3 統合データ構造

各champion候補のフィールド：
- `last_name`, `first_name`, `title`, `department`
- `activity_summary`, `latest_article_title`, `source_url`, `published_date`
- `trigger_keyword`, `approach_suggestion`, `priority`
- `sf_status`, `email_confirmed`, `email_estimated`, `email_pattern_confidence`

### 6.4 優先度の付け方

**高優先度（★★★）**：
- 氏名判明 ＋ Meltwater関連性高い役割（マーケ・広報・SNS・CX・調査）
- 部長・課長・担当役員・**執行役員・CMO・CCO・CXO**などの意思決定層
- 直近12ヶ月以内の発言・露出あり、または連絡先取得済み

**中優先度（★★）**：
- 氏名判明だが意思決定層でない、または発言・活動が古い
- 氏名は不明だが部署・役職が特定できた
- 代表取締役・社長（経営最終承認者）

**参考情報（★）**：
- 担当者名不明、部署存在確認のみ
- CFO・経営企画役員等の予算決裁関係者（マーケ・PRの本職ではないがアプローチ時に関わる）

---

## ステップ 7：Excel ファイルを生成する

```bash
pip install openpyxl --break-system-packages -q
python <skill-dir>/scripts/build_excel.py \
  --data-file '<JSONファイルパス>' \
  --company '企業名' \
  --output '/mnt/user-data/outputs/champion_report_{企業名}.xlsx'
```

### Excel フォーマット仕様（5シート構成）

**Sheet 1：チャンピオン候補一覧（除外後）**

| 列 | 内容 |
|----|------|
| A | 優先度（★★★ / ★★ / ★） |
| B | 姓 |
| C | 名 |
| D | 役職・役割 |
| E | 部署名 |
| F | 主な活動・発言内容 |
| G | 最新の露出（記事タイトル） |
| H | 情報源URL |
| I | 掲載日 |
| J | 発見キーワード／ソース |
| K | アプローチ提案 |
| L | SF Status |
| M | Email（確認済） |
| N | Email（推定） |
| O | Email Pattern Confidence |

**Sheet 2：検索結果詳細**（ステップ3〜5の生データ）
**Sheet 3：企業概要**（ステップ2から取得）
**Sheet 4：SF連絡先情報**（ステップ1.5で抽出した既存連絡先＋検出メールパターン＋使用ドメイン）
**Sheet 5：除外ログ（NEW）** — ステップ6.0で除外した人物の一覧

| 列 | 内容 |
|----|------|
| A | 氏名 |
| B | 役職 |
| C | 部署 |
| D | 除外理由（人事系 / 経理財務系 / 法務 / 総務 / 物流SCM / 製造R&D / 店舗FC運営 / 情報システム / 営業現場 等） |
| E | 情報源URL |

### スタイリング指定
- ヘッダー行：背景色 `#1F3864`、フォント白・太字
- 優先度 ★★★：背景色 `#E2EFDA`、★★：`#FFF2CC`、★：白
- `sf_status = "Already in SF"` セル：背景色 `#FCE4D6`（薄オレンジ）
- `sf_status = "Possible match (要確認)"` セル：背景色 `#FFF2CC`（薄黄）
- `email_estimated` 列：イタリック体
- 「除外ログ」シート：背景色 `#F2F2F2`（薄灰）— 参考情報であることを示す
- フォント：游ゴシック または Arial Unicode MS

---

## ステップ 8：結果をユーザーに報告する

`present_files` でExcelを提供し、チャットで以下を要約：

1. **発見した主要チャンピオン候補**（★★★ のみ）を箇条書き
2. **階層別カバレッジ**：C-Level / 部長 / 課長 / 担当 各層の発見数
3. **SF統合サマリー**：既存SF連絡先X名、うちchampion候補とY名一致、新規発見Z名、推定メール生成可能W名、検出パターン
4. **データソース別発見数**（Web N名、Lusha M名、ZoomInfo K名）
5. **除外サマリー**：除外した人物X名（カテゴリ別内訳）
6. **次のアクション提案**：最有望候補へのアプローチ切り口
7. **注意点**：SFファイル不在、情報の古さ、特定ソースが使えなかった場合等

---

## 注意事項

- **PII取り扱い**：Web由来は公開情報のみ。Lusha/ZoomInfoは B2B 営業範囲内で扱う。
- **推定メールの注意**：`email_estimated` は推定であり実在保証はない。送信前にバウンス確認推奨。低信頼度の場合は LinkedIn InMail / Twitter DM 先行を推奨。
- **SFデータの鮮度**：エクスポート日付をユーザーに確認推奨。
- **Lusha/ZoomInfoクレジット**：エンリッチは★★★候補に絞ることを推奨。
- **ZoomInfo MCP**：未接続またはツール未発見の場合は Web + Lusha + SF のみで完結。
- **除外フィルターの慎重な適用**：兼任役職には注意（例：「人事部長兼デジタル戦略責任者」のような肩書きは例外規定で除外しない）。常に役職全体を見て判断する。
