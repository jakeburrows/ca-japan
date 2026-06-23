---
name: call-to-deck
description: >
  Edits the Meltwater Master Proposal Deck (.pptx) based on a sales call transcript.
  Use this skill whenever the user provides a call transcript AND a proposal deck to personalise,
  or asks to "update the deck", "tailor the slides", "edit the proposal", or "customise the presentation"
  based on a call. Always run the full SPICED → Module Detection → Deck Edit workflow even if the
  user only mentions one part. Trigger any time a .pptx file and a sales call transcript appear
  together in the conversation.
---

# Call-to-Deck Skill

Turn a sales call transcript into a personalised Meltwater proposal deck. The process has four stages:

1. **Extract SPICED notes** from the transcript
2. **Detect which Meltwater modules were discussed** on the call
3. **Edit the master deck**: personalise cover, remove irrelevant module slides, update pricing page
4. **Generate a Pain / Impact / Solution slide** unique to this prospect and insert it into the deck

---

## Stage 1: Extract SPICED Notes

Before touching the deck, read the transcript and extract the five SPICED elements. Present them to the user — this is an intermediate output they should be able to read and correct.

### S — Situation
Current tools, workflows, team size, reporting obligations, org structure.

### P — Pain
What is broken, manual, missing, or being cobbled together with workarounds?

### I — Impact
The downstream consequences of those pains — time, money, visibility, credibility, missed opportunity.
**These map directly to the personalised content on the pricing slide.**

### CE — Critical Event
The reason they need a solution now — grant deadline, board presentation, contract renewal, campaign launch.

### D — Decision
Who signs off? Timeline? Budget constraints? Champion vs decision-maker?

**SPICED Output Format:**
```
SPICED NOTES

S (Situation):
- [bullet points]

P (Pain):
- [bullet points]

I (Impact):
- [bullet points]

CE (Critical Event):
- [bullet points]

D (Decision):
- [bullet points]
```

After presenting SPICED, proceed directly to Stage 2. Do not wait for confirmation unless something critical is ambiguous.

---

## Stage 2: Detect Meltwater Modules

Scan the transcript for any mention (direct or indirect) of these Meltwater modules/features. Mark each as **mentioned** or **not mentioned**.

**Inclusion threshold: lean towards keeping.** If a module was mentioned at all — even briefly, even with hesitation like "that'd be a bonus if the price was right" — keep the slide. Only remove a module if it was genuinely never raised, or the prospect explicitly said they don't need it. The deck shows the full value story; price negotiation happens separately.

| Module | Slide Title in Deck | Triggered by mentions of... |
|--------|--------------------|-----------------------------|
| Media Monitoring | "Media Monitoring" (slide 11) | online news, media alerts, coverage tracking, monitoring, mentions, paywall content, broadcast, print |
| Social Media Listening | "Social Media Listening" (slide 12) | social listening, social media monitoring, Twitter, Instagram, TikTok, Facebook, Reddit, social data, unsampled |
| Media Relations & Outreach | "Media Relations & Outreach" (slide 13) | journalists, press releases, media contacts, CRM, pitching, outreach, journalist database |
| Social Media Management | "Social Media Management" (slide 14) | scheduling posts, publishing content, social pages, community management, conversations |
| Measurement & Analysis | "Measurement & Analysis" (slide 15) | reporting, dashboards, share of voice, sentiment analysis, ROI, analytics, competitor benchmarking |
| Newsletter / Sharing & Reports | "Sharing & Reports" (slide 16) | newsletter, newsfeed, daily report, executive briefing, internal comms, stakeholder updates |
| Real-time Alerts | "Real-time Alerts" (slide 17) | alerts, notifications, crisis, spike detection, real-time, Slack integration, Teams integration |
| Mira Studio | "Mira Studio" (slide 18) | AI, MIRA, research, strategic insights, AI assistant |
| Social Influencer Marketing / Klear | "Social Influencer Marketing" (slide 19) | influencer, Klear, creator, influencer marketing, influencer discovery |
| Audience Insights | "Audience Insights & Analysis" (slide 20) | audience insights, consumer insights, audience analysis, demographic data |
| API Integration | "API Integration" (slide 21) | API, Tableau, data lake, BI integration, Domo, data integration |

**Print** and **Broadcast** are add-on features within Media Monitoring (not separate slides). Note if mentioned — they affect the pricing slide inclusions.

Present the module detection results like this before editing:

```
MODULES DETECTED

✅ Mentioned (slides to KEEP):
- Media Monitoring (print & broadcast add-ons noted)
- Newsletter / Sharing & Reports
- Social Media Listening

❌ Not mentioned (slides to REMOVE):
- Social Media Management
- Mira Studio
- Audience Insights
- API Integration
- Social Influencer Marketing
- Real-time Alerts
- Media Relations & Outreach
- Measurement & Analysis
```

---

## Stage 3: Edit the Deck

### Step 1: Read the PPTX skill
Before writing any code, read the PPTX editing skill at the path provided in the available skills list. Follow its workflow for unpacking, editing, and repacking.

### Step 2: Unpack and read the deck

```bash
# Copy to working directory
cp /mnt/user-data/uploads/<filename>.pptx /home/claude/proposal.pptx

# Extract text to understand slide structure
python -m markitdown /home/claude/proposal.pptx

# Unpack XML for editing
python scripts/office/unpack.py /home/claude/proposal.pptx /home/claude/proposal_unpacked/
```

### Step 3: Identify slides to edit and remove

The deck structure (from the master template):

| Slide # | Content | Action |
|---------|---------|--------|
| 1 | Cover — "Meltwater Proposal / Client Name" | **Personalise**: replace "Client Name" with prospect's company name |
| 2 | Agenda | **Keep as-is** |
| 3 | Meltwater Overview (global stats) | **Keep as-is** |
| 4 | One Platform, Multiple Use Cases | **Keep as-is** |
| 5 | The Most Comprehensive Dataset | **Keep as-is** |
| 6 | 30,000+ Clients Globally | **Keep as-is** |
| 7 | What Our Clients Say | **Keep as-is** |
| 8 | Meltwater Compared to Market | **Keep as-is** |
| 9 | Meltwater's ROI | **Keep as-is** |
| 10 | Section divider: "02 Solutions" | **Keep as-is** |
| 11 | Media Monitoring | **Keep or REMOVE** based on module detection |
| 12 | Social Media Listening | **Keep or REMOVE** based on module detection |
| 13 | Media Relations & Outreach | **Keep or REMOVE** based on module detection |
| 14 | Social Media Management | **Keep or REMOVE** based on module detection |
| 15 | Measurement & Analysis | **Keep or REMOVE** based on module detection |
| 16 | Sharing & Reports | **Keep or REMOVE** based on module detection |
| 17 | Real-time Alerts | **Keep or REMOVE** based on module detection |
| 18 | Mira Studio | **Keep or REMOVE** based on module detection |
| 19 | Social Influencer Marketing | **Keep or REMOVE** based on module detection |
| 20 | Audience Insights & Analysis | **Keep or REMOVE** based on module detection |
| 21 | API Integration | **Keep or REMOVE** based on module detection |
| 22 | Section divider: "03 Onboarding" | **Keep as-is** |
| 23 | Your Meltwater Team | **Keep as-is** |
| 24 | Your Meltwater Experience | **Keep as-is** |
| 25 | Onboarding & Implementation | **Keep as-is** |
| 26 | Section divider: "04 Pricing" | **Keep as-is** |
| 27–33 | Pricing pages (various packages) | **See pricing logic below** |
| 34 | Closing / Contact slide | **Keep as-is** |

### Step 4: Personalise the cover slide (Slide 1)

Find and replace `Client Name` in the XML with the prospect's company name extracted from SPICED.

### Step 5: Remove unmentioned module slides

Delete the XML entries for any module slides not in the **mentioned** list. Use the slide index numbers from the unpacked `prs/slides/` directory.

> ⚠️ When removing slides, also remove their corresponding `slide_rels` entries and update `presentation.xml` slide list to avoid broken references.

### Step 6: Select and personalise the correct pricing slide

The deck contains multiple pre-built pricing pages (slides 27–33). For most deals (3+ modules, any broadcast/social management discussion), use the **Custom/Full Package page (slide 27)** — this is a bespoke line-item layout where each component is listed separately. It is the most common choice for comprehensive proposals.

Only use a pre-built package page (slides 28–33) if the prospect clearly wants a simple, minimal package with no add-ons or bespoke components.

**Pricing page guide:**

| Slide | Package | Use when... |
|-------|---------|-------------|
| 27 | Custom / Full Package | **Default for most deals.** 3+ modules, any add-ons (broadcast, SMM), bespoke user/profile counts, or when price was discussed on call. Lists each component as a line item. |
| 28 | Media Intelligence Essentials | Online news + social monitoring only, very budget-conscious, no SMM need |
| 29 | Media Intelligence Advanced | Online news + social + newsletter + media relations, no SMM |
| 30 | Social Essentials | Social-first prospect, no media monitoring or media relations need |
| 31 | Social Advanced | Social listening + social media management only |
| 32 | MI + Social Suite Essentials | Media + social + media relations, mid-market |
| 33 | MI + Social Suite Advanced | Full suite without bespoke add-ons |

Remove all pricing slides **except** the one selected.

**Personalise the selected pricing slide (slide 27 / custom):**
- Replace `X Users` with the platform user count discussed (base = 3 users; note: platform users ≠ social profiles)
- Replace `X Saved Search Folders` with folders discussed (base = 15)
- Replace `X Social Profiles` with the social profile count discussed explicitly (e.g. "10 profiles")
- Replace `AUD$X` with the total price quoted on the call (e.g. AUD$22,000)
- **Broadcast**: Include the Broadcast Monitoring line item if discussed — even if prospect said "maybe", "periodically", or "for awareness week". Do not remove it.
- **Print**: Include only if explicitly requested. If James said "not worth it" or "99% online anyway", omit the print line item.
- If Klear/influencer was mentioned, ensure that add-on line item is visible

**Important distinction: Users vs Social Profiles**
- "Users" = platform login seats (3 is the base; scale up only if explicitly discussed)
- "Social Profiles" = channels in Social Media Management (Facebook, Instagram, LinkedIn, etc.)
- These are priced separately. Both may appear on the custom pricing page.

### Step 7: Repack and output

```bash
python scripts/office/pack.py /home/claude/proposal_unpacked/ /home/claude/proposal_edited.pptx
cp /home/claude/proposal_edited.pptx /mnt/user-data/outputs/
```

### Step 8: QA

```bash
python -m markitdown /home/claude/proposal_edited.pptx
```

Check for:
- "Client Name" still present anywhere (should be replaced)
- Module slides that should have been removed still appearing
- Pricing slide showing the wrong package
- Broken slide count or missing content

---

## Stage 4: Generate the Pain / Impact / Solution Slide

After the deck edits are complete, generate a bespoke slide using PptxGenJS that summarises the value story surfaced on the call. This slide should be inserted **after slide 9 (Meltwater's ROI)** and **before the "02 Solutions" section divider**, so it sits at the transition point where the deck pivots from "why Meltwater" to "here's what we'd give you."

### Slide design

Match the Meltwater brand language from the existing deck exactly:
- **White background** with a teal top accent bar (`1DBFBF`) and teal footer bar (`28C4C4`)
- **Footer**: "MELTWATER PROPOSAL | MELTWATER © [YEAR] CONFIDENTIAL" left, `<O> Meltwater` right — both white on teal
- **Title**: teal (`1DBFBF`), Calibri ~26pt — e.g. "Understanding [Company]'s Needs"
- **Subtitle**: grey (`888888`), Calibri ~13pt — e.g. "Where you are today — and how Meltwater closes the gap"

### Three-column layout

| Column | Colour | Background | Content |
|--------|--------|-----------|---------|
| Current Pain | Red (`E05A5A`) | Light pink (`FFF0F0`) | 3–4 specific pains from P in SPICED |
| Business Impact | Amber (`E08A00`) | Light amber (`FFF8ED`) | 3–4 downstream consequences from I in SPICED |
| Meltwater Solution | Teal (`1DBFBF`) | Light teal (`F0FBFB`) | 3–4 direct Meltwater answers to each pain |

Each card has a coloured top accent strip, a circular icon (react-icon), a bold column header, and 3–4 rows of **Bold title + body sentence** per point.

### Content rules

- **Every point must come from the transcript** — no generic benefits that weren't raised on the call
- Pain and Impact should feel like the prospect's own words
- Solution points must directly answer the pain in the same row — a 1:1 mapping
- Use specific details: product names, grant names, dollar amounts, timelines from the call
- 3–4 points per column — do not pad with filler

### PptxGenJS implementation

```javascript
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");

async function iconToBase64Png(IconComponent, color, size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(
    React.createElement(IconComponent, { color, size: String(size) })
  );
  const pngBuffer = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + pngBuffer.toString("base64");
}
// Icons: react-icons/fi FiAlertCircle (pain), react-icons/md MdTrendingDown (impact), MdAutoGraph (solution)
```

Key layout parameters (10" × 5.625" slide):
- Column width: 2.9", 3 columns starting at x: 0.35, 3.68, 7.0
- Cards: y: 1.12, height: 3.75"
- Text rows: starting y: 2.28, row height: 0.66", font: 10pt body / 10pt bold title
- Icon circle: centered above column header, y: 1.2

### Inserting into the deck

Generate the pain slide as a standalone PPTX first, then insert it into the edited master deck using the PPTX unpack/pack workflow — copy the slide XML, its rels, and any media into the master unpacked folder, register it in `presentation.xml` after slide 9, then repack.

> If slide insertion proves complex, deliver the pain slide as a **separate file** alongside the main deck and note in the output summary that it should be inserted after slide 9.

---

## Personalisation Rules

### What to personalise
| Element | Where | How |
|---------|-------|-----|
| Company name | Cover slide (slide 1) | Replace "Client Name" text box |
| Package/pricing | Selected pricing slide | Update `X Users`, `X Folders`, `AUD$X` values |
| Add-ons | Pricing slide | Ensure print/broadcast/Klear rows present if discussed |

### What NOT to change
- Slide designs, colours, images, or layouts
- Pre-written feature descriptions on module slides
- Stats and data slides (slides 3–9)
- Onboarding section slides
- Contact/closing slide

### Prospect name
The prospect's first name and company name come from SPICED — S (Situation) and D (Decision).
If not found, use `[PROSPECT NAME]` and `[COMPANY]` as placeholders and flag them.

---

## Edge Cases

- **Module mentioned with hesitation** ("that'd be a bonus if the price was right"): **KEEP the slide.** The deck shows value; price negotiation happens after.
- **No package discussed**: Use slide 27 (custom) if 3+ modules are present. List components individually with `AUD$X` for the total.
- **Price quoted verbally on call**: Use that exact figure on the pricing slide (e.g. AUD$22,000).
- **No company name in transcript**: Use `[CLIENT NAME]` placeholder and flag it.
- **Broadcast mentioned as periodic / seasonal** ("we'd turn it on for awareness week"): **INCLUDE** the broadcast line item. It was mentioned — keep it.
- **Print explicitly discouraged** ("99% syndicated online anyway"): **OMIT** the print line item.
- **Klear / influencer marketing mentioned**: Keep slide 19 AND ensure the Klear add-on row appears in pricing.
- **User count not discussed**: Default to 3 users (base package). Do NOT use the social profile count as the user count — these are different things.
- **Social profile count discussed**: Use that exact figure (e.g. "10 profiles" → 10 Social Profiles on pricing slide).
- **Nonprofit / price flexibility mentioned**: Include the quoted price. James handles discounting verbally — don't pre-discount in the deck.

---

## Worked Example: Wounds Australia

**Transcript signals:**
- Media Monitoring ✅, Social Listening ✅, Social Media Management ✅, Measurement & Analysis ✅, Newsletter/Sharing ✅, Real-time Alerts ✅
- Media Relations: "added bonus if the price was right" → **KEPT** (positive interest = keep)
- Broadcast: "maybe for wound awareness week, maybe for campaign" → **KEPT as add-on**
- Print: James said "not worth the extra $4k, 99% online" → **NOT included**
- Mira Studio, Influencer, Audience Insights, API → never mentioned → **REMOVED**
- Price: AUD$22,000 quoted verbally → **shown on pricing slide**
- Users: 3 (base); Social Profiles: 10 (explicitly discussed)

**Resulting deck:**
- 17 slides (down from 24 in the template)
- Module slides: Media Monitoring, Social Listening, Media Relations, Social Media Management, Measurement & Analysis, Sharing & Reports, Real-time Alerts (7 kept, 4 removed)
- Pricing: Slide 27 custom layout with Media Intelligence Platform (3 users, 15 folders), Broadcast Monitoring (add-on), Social Media Management (10 profiles) → AUD$22,000

---

## Output Summary to User

After editing, present the files and give the user a brief summary:

```
Done. Here's what I changed:

✅ Cover: "Client Name" → [Prospect Company]
✅ Kept X module slides: [list]
✅ Removed X module slides: [list]
✅ Pricing: [Package name] — AUD$X, X users, X social profiles
✅ Pain/Impact/Solution slide generated and inserted after slide 9
⚠️ Flagged: [any placeholders or uncertainties]
```
