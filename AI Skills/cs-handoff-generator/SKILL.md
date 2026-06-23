---
name: cs-handoff-generator
description: Generate a SPICED-formatted CS handoff for Meltwater Japan won deals — Situation, Pain, Impact, Critical Event, Decision plus per-product question sets (Explore, Engage, Klear, Newsletter, Media Relations, API, etc.). Trigger on "CS handoff for [company]", "post-close handoff", "kickoff prep", "CS引継ぎ", "ハンドオーバー資料", "オンボーディング準備", or any won-deal-to-CS transition context. Pulls MEDDIC notes, Gong, Drive, and Notion context; produces .xlsx (matches the Meltwater Japan workbook format) or .docx (narrative briefing). Always use for CS handoffs — never freehand.
---

# CS Handoff Generator (Meltwater Japan)

Produce the SPICED handoff document that closes the sales cycle and starts
the CS relationship. Goal: the CSM should be able to land the account
confidently without re-discovering everything from scratch.

This skill maps to the Meltwater Japan "Onboarding Discovery Questions"
workbook format used internally — same structure, same sections, ready for
CS to consume.

## When this skill applies

Jake (or any Meltwater AE) tells you a deal closed-won and CS needs the
handoff:
- "CS handoff for [Company]"
- "Onboarding prep for [Company] — send to CS"
- "[Company] is signed, hand off to CS"
- "Kickoff prep for [Company]"
- "SPICED handoff for [Company]"

## When NOT to use this skill

- Win/loss documentation (internal post-mortem) → `win-loss-documenter`
- External case study → `case-study-drafter`
- Mid-cycle customer health check (post-handoff) → handled by CS, not AE

## Required input

Minimum:
- Company name + outcome confirmation (closed-won)
- Primary contact(s) + roles
- Decision maker (name + email + phone)
- Customer Project Owner / Champion (name + email + phone)
- Signed plan: tier + add-ons + term
- Close date / contract start

Pull the rest from sources (Step 1).

## Workflow

### Step 1: Pull source material

In priority order:
1. **Notion**: MEDDIC tracker, deal notes, internal summaries
2. **Google Drive**: signed proposal, MAP document, ROI build, security
   responses, signed quote
3. **Gong** (manual paste — MCP not connected): call summaries, especially
   the proposal-acceptance call where KPI targets are agreed and the
   closing call
4. **Salesforce** (manual paste — MCP not connected): deal record,
   contract terms, primary contact, stage history
5. **meltwater-quote-builder** history: the final signed quote details

If material is missing, ask Jake for it OR flag gaps in the handoff doc.

### Step 2: Build the Gong AI Summary section

Pull the AI summary from Gong if available. Confirm with Jake:
- Is the AI summary accurate?
- Any corrections / additions?
- Customer name(s) need to be added (Gong LLMs don't capture them)

Personal Information section captures:
- Decision maker name, email, phone
- Customer Project Owner (Champion), email, phone
- Any other people worth noting

### Step 3: Complete SPICED

The core framework. From the Meltwater Japan workbook:

**SITUATION** — High-level background facts about the client's world and
how it connects to our product:
- Company name + link to sales order
- Decision maker name, email, phone
- Customer Project Owner (Champion), email, phone
- PM or POC name, email, phone (if different from above)
- Number of users and locations
- List any vendors we are replacing or complementing
- What were the determining factors for us over competitors

**PAIN** — Problems the client purchased our solutions to solve:
- Pain 1
- Pain 2
- Pain 3

(Pull from MEDDIC "I" notes — the 3 stages: Identify, Indicate, Implicate.
Use customer's own language where possible.)

**IMPACT** — Outcomes the client is trying to achieve:
- High-level desired business outcomes across all solutions
- First priority / first deliverable
- Key beneficiaries (stakeholders) from MW program success
- How they measure success (Time / Value / ROI / Benefits)

**CRITICAL EVENT** — Deadlines by which client must achieve impact:
- Critical event 1 (date + consequence)
- Critical event 2 (date + consequence)
- Critical event 3 (if applicable)

**DECISION** (additional info per workbook):
- Sensitive topics (roadmap features, integrations, complex workflows)
- Optional: Gong recording links
- Escalation process with client (if known)
- Solutions demoed but not purchased
- Questions for the CSE
- Will Jake draft and present the Joint Impact Plan for First Delivery?

### Step 4: Complete Product Questions per product purchased

For EACH product in the signed plan, complete the relevant question set.

#### Support

- Support Level (None / Standard+ / Premium Essentials / etc.)
- If no Premium Support, is client aware of limitations?
- Driving factors for premium support purchase
- Any upcoming Search / Dashboard lift expected
- Was a Microsite discussed? Significant value-add?
- Other Premium Support components to flag

#### Media Monitoring with Explore

- Explore Use Cases (search/monitor brand, products, competitors,
  campaigns, market research)
- PR or Social/Marketing focused?
- Known topics/brands/competitors to monitor
- Have searches/dashboards been pre-built by SC? Which SC?
- How was MIRA positioned during sales? Which prompts impressed?
  Will users lean heavily on MIRA?
- Premium data sources purchased (Dow Jones, Asian Monitoring, etc.)
- Premium data demoed but not purchased — why?
- Print PLIs? Activation ticket submitted? Print keywords collected?
- Expected number of active Explore users
- Specific KPIs to report on / who receives reports
- Alerts/digest reports needed before kickoff
- NLA discussed? (UK only)

#### Always On Listening with Explore+

- Use cases that Explore+ solves vs Explore
- Topics/brands/competitors to monitor
- Number of users + types of users
- Number of queries expected
- Annual documents expected (with reasoning)
- Insights pages that impressed client
- Known deadlines for Explore+
- How is client currently doing always-on listening?

#### Engage & Measure

- How is client currently managing social profiles?
- Expected active Engage users
- Profiles to connect (count)
- Value ranking: Conversations / Publish / Measure
- Reply patterns (none / some / all incoming)
- Measure use case (monthly reporting / tag campaigns / etc.)

#### Klear / Social Influencers

- Use Cases (minimum 3) + corresponding Klear features
- Influencer community size + list
- Payment/gifting/contracts relationships
- Approval workflow for influencer content
- eCommerce website URL
- Influencer investment reporting approach
- Users (per team, names) + total users on account

#### Consumer Insights / Radarly

- Product sold (Local / Regional / Global / CX / Sponsorship / Add-ons)
- Data platforms sold
- Number of queries
- Language scope + countries/territories scope
- Client use cases (benchmarking / campaigns / reputation / CX / etc.)
- Data structuring level required
- Historical data period required
- Silkroad keyword historical for Sina Weibo needed?
- Project ID (PID) if exists, or file ticket

#### Audiense

- Use Cases
- Known topics for Audiense Reports
- Is contract signer the main user? If not, who?
- Active user ticket submitted? Admin confirmed? Activation link received?
  Client domain URL
- Example reports shared — tailored or generic? Share queries/dashboards
- Other teams that could benefit from Audiense access?

#### Author Segments
- Use Cases
- Known topics
- Example reports shared

#### Newsletter (Customer Managed)
- Use Cases
- Custom template expected?
- Example existing newsletter to replicate? Customer webpage?
- Newsletter recipients
- Data expected in newsletter

#### Media Relations
- Key MR user(s)
- Use Cases
- Key industries / themes / publications of interest
- Media lists need importing?
- Contacts need cross-referencing (Premium only)?
- Upcoming campaigns / pitches
- Client understands contacts are voluntary?

#### Meltwater API
- Use Cases
- Main POC for API implementation
- BI connector to use
- Tech Ticket open? Number?

#### Insight Reports (Customer Managed)
- Use Cases
- Which insights report (PR/Social)
- Example seen? Link?
- Recipients
- Report cadence
- Critical or add-on?
- Data expected

#### Active Display
- Screens + widgets count
- Specs from Solutions Engineering
- Use Cases
- Main POC for Display implementation
- Brand guidelines / design discussed?
- Delivery timeline
- 3rd-party data integrations

#### Insights Services (if purchased)

For Custom Reporting & Engineering:
- Purpose of report
- Intended audience
- Go-live date
- Cadence
- Deliverables in contract
- First delivery date
- Example reports shared
- Mock created? Link?
- Data types + access
- Competitor/peer list
- Key messages reporting against
- Custom scoring? Which model?
- Manual tagging required?

For Custom Newsletters:
- Use Cases
- Template created?
- Frequency + delivery time
- Executive summary needed?
- Article summary type

### Step 5: Identify risks for the CSM

What could go wrong in the first 90 days? Common categories:
- **Champion fragility**: champion new in role / departing / over-extended
- **Exec change risk**: recent or imminent leadership change on customer side
- **Competitive pressure**: incumbent tool still in flight; switch not complete
- **Integration dependency**: critical workflow blocked by IT timing
- **Procurement/legal residual**: outstanding 稟議, MSA, or DPA items
- **Timing pressure**: customer expecting value by specific date
  (campaign launch, IR event)
- **Internal politics**: champion and EB in different factions

For each risk: name it, give evidence, suggest mitigation.

### Step 6: Sales commitments

Anything promised during the cycle that CS now owns:
- Custom features or roadmap commitments
- SLA promises (response times, uptime guarantees)
- Training sessions (number, format, audience)
- Exec meetings (QBRs scheduled, exec sponsor commitments)
- Specific integrations promised (SSO, Slack, BI tool)
- Data import commitments (historical data, competitor sets)
- Custom dashboards or saved searches promised

If you commit anything here, the CSM is on the hook. Be precise.

### Step 7: First 30/60/90 milestones

Tie milestones to Impact KPI targets from Step 3.

| Day | Milestone | Owner |
|---|---|---|
| 0–30 | Kickoff, user provisioning, initial training, search/topic setup | CSM + customer admin |
| 30–60 | First insight delivery tied to KPI target #1, training round 2, exec checkpoint | CSM |
| 60–90 | KPI baseline established, expansion conversation framed | CSM + AE if expansion live |

Customize per the customer's stated outcomes.

### Step 8: Generate the document

Two output options:

**Option A — .xlsx (matches workbook format exactly):**
Use the `xlsx` skill to create a multi-sheet workbook:
- Sheet 1: 🤖 Gong AI Summary of Presales
- Sheet 2: 🌶️ SPICED
- Sheet 3: 🧑‍💻 Product Questions
- Sheet 4: 📊 Insights Services (if applicable)
Save to: `/mnt/user-data/outputs/cs-handoff-[company]-[YYYYMMDD].xlsx`

**Option B — .docx (narrative format):**
Use the `docx` skill for a single-doc handoff. Use the structure in
`references/spiced_format.md`.
Save to: `/mnt/user-data/outputs/cs-handoff-[company]-[YYYYMMDD].docx`

Ask Jake which format the receiving CSM prefers. .xlsx is the canonical
Meltwater Japan workbook; .docx is more readable for narrative briefings.

### Step 9: Deliver

Output:
1. The handoff doc (.xlsx or .docx per request)
2. Summary (5 lines):
   - Plan: tier + add-ons + term + ACV
   - Champion + EB
   - Top business outcome / KPI target
   - Top risk for CSM
   - First milestone
3. Note any gaps requiring Jake to fill before sending to CS
4. Reminder: confirm with Jake whether the Joint Impact Plan (JIP) will be
   drafted by him or by the assigned CSE

## Failure patterns to avoid

- ❌ Vague KPI targets ("improve their PR") — be specific or mark as
  "TBC with customer in first call"
- ❌ Hiding risks to make the handoff look clean — risks are the most
  useful section for the CSM
- ❌ Generic 30/60/90 milestones not tied to Impact KPI targets
- ❌ Promising things in "sales commitments" that weren't actually committed
  in writing or verbally during cycle
- ❌ Forgetting to list detractors / skeptical stakeholders — the CSM needs
  to know who to handle carefully
- ❌ Treating expansion as committed — it's a hypothesis, not a promise
- ❌ Omitting the open questions section because "we'll figure it out" —
  that's exactly what creates re-discovery work for CS
- ❌ Skipping the per-product question sets — these are required by
  Meltwater Japan CS workflow, not optional
- ❌ Generic Pain entries — should be customer's own language from
  discovery, not Meltwater marketing language
- ❌ Missing the JIP commitment question — without confirming who owns
  the JIP, it falls through the cracks

## Reference

For the full SPICED + Product Questions structure with section-by-section
guidance, see:
`references/spiced_format.md`
