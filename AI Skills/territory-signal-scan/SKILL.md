---
name: territory-signal-scan
description: "This workflow automatically scans all accounts in my territory every day to detect high-value business signals — like executive changes, funding rounds, campaigns, crises, or competitor dissatisfaction — that indicate a company may be more likely to engage. It then prioritizes those accounts by urgency, recommends the best outreach timing, creates Salesforce follow-up tasks for high-priority opportunities, and generates a daily intelligence digest for sales action."
---

Trigger Event Intelligence Workflow

Objective

This workflow helps prioritize the right accounts at the right time by identifying real-time business, reputation, and organizational signals that suggest a higher likelihood of engagement.

Instead of treating all accounts equally, the system continuously monitors territory accounts for meaningful changes such as:

* Executive leadership changes
* Major marketing campaigns
* Funding or IPO activity
* Corporate crises
* Competitive movement

This allows outreach to happen when timing, urgency, and relevance are strongest.

Key Benefits

* Prioritize high-potential accounts more effectively
* Improve outbound timing and personalization
* Increase response rates and meeting conversions
* Identify competitive replacement opportunities earlier
* Manage territories dynamically using live market activity

In Short

Focus on the accounts most likely to engage — exactly when the opportunity is highest.

⸻

Workflow Overview

Trigger Prompt Example

“Run today’s trigger event intelligence scan across the full territory.”

⸻

Cadence

Daily — every morning
(Automated or on-demand)

⸻

Workflow Steps

1. Load Territory Accounts

Import all accounts from:

Jake Burrows - Territory 2026.xlsx

Mandatory Coverage

Scan ALL accounts across every tier:

Tier	Accounts
Big Bets	22
Tier 1	37
Tier 2	46
Tier 3	53
Tier 4	104
Total	262 Accounts

Critical Requirement

* Do NOT sample or truncate the list
* Every scan must cover all 262 accounts
* If needed, split work into parallel batches/sub-agents
* Final report must show completion status
    Example: 262 / 262 accounts scanned

⸻

2. Run Daily Intelligence Scans

Executive & Organizational Monitoring

Track developments from the past 24 hours using Google Search (NOT Meltwater MIRA):

* CEO / CMO / CCO changes
* Head of PR or Communications hires
* Marketing leadership restructures
* Corporate communications appointments
* Agency or vendor changes

⸻

Nikkei Monitoring

Track major business developments including:

* M&A activity
* IPO preparation signals
* Funding rounds / capital raises
* Corporate crisis incidents
* Strategic partnerships
* Earnings or market-moving announcements

⸻

Nikkei Cross Trend Monitoring

Detect market-facing initiatives such as:

* New campaign launches
* Brand launches or rebrands
* Large PR or marketing investments
* Consumer engagement initiatives
* Influencer or creator campaigns

⸻

Corporate Press Release Monitoring

Monitor official company announcements for:

* Brand strategy updates
* Communications initiatives
* ESG / sustainability programs
* Product or service launches
* Reputation-sensitive developments
* Crisis response statements

⸻

Competitive & Market Signal Monitoring

Identify signals including:

* Competitor tool mentions
* Vendor dissatisfaction
* Negative sentiment spikes
* Viral media exposure
* Agency review or procurement activity

⸻

3. Event Classification & Priority Scoring

All events are categorized by urgency, commercial opportunity, and actionability.

Priority	Criteria	Recommended Action
High	Executive changes, crisis events, competitor replacement opportunities, viral exposure, major transformation initiatives	Immediate outreach within 24 hours
Medium	Brand launches, major campaigns, funding announcements, expansion initiatives	Follow up within 3–5 business days
Low	Routine personnel updates, recurring announcements, standard press releases	Monitor and nurture

⸻

4. Automated Salesforce Task Creation

For all High Priority events:

Automatically create Salesforce follow-up tasks including:

* Event summary
* Recommended outreach angle
* Relevant news links
* Suggested value proposition
* Competitive positioning notes

Optional Automations

* Auto-draft personalized outreach messages
* Send Slack alerts to account owners

⸻

5. Daily Intelligence Digest

Generate a consolidated territory intelligence report and send a japanese Slack summary to:

@Jake Burrows

Include:

* High-priority trigger events
* Accounts requiring immediate action
* Competitive displacement opportunities
* Emerging PR or market trends
* Suggested outreach priorities for the day

⸻

Expected Outcomes

* Faster identification of high-intent accounts
* Better-timed outbound engagement
* Increased pipeline generation from trigger-based outreach
* Improved competitive displacement timing
* Stronger sales and marketing coordination
* Centralized visibility into account and market movement