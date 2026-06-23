# Platform & Content

## Vision
"A trusted data and intelligence foundation that delivers complete, contextual, and compliant insights at scale. Empowering seamless discovery and the next generation of intelligent, confidence-driven understanding for every brand."

## What it is
The shared data, intelligence, and discovery layer that powers all front-end product experiences across Explore, Unified Dashboards, Mira Studio, Companion, and more. This is largely the "engine room" — not a customer-facing product per se, but its improvements are felt across all products.

---

## 2026 Product Strategy

1. **Power every user with trusted content** — the most complete, reliable, global content foundation
2. **Turn content into intelligence at scale** — raw content → structured, enriched, connected intelligence through consistent entities, enrichments, and platform-level AI
3. **Enable seamless discovery** — effortless to find, explore, and act on the most relevant signals through unified profiles, scalable retrieval, and shared discovery experiences

---

## Content Coverage (current + upcoming)

### Social Platforms
- X (Twitter), Instagram, Facebook, TikTok, LinkedIn, YouTube, Reddit, Bluesky, Threads, Snapchat
- **2026 additions**: YouTube channel-based monitoring (expanded), Substack (dedicated source), Telegram (via DarkOwl firehose), China Social via Midu partnership, Facebook/IG coverage expansion

### News & Editorial
- Global news, blogs, forums, review sites, online media
- Dow Jones Premium Content: Wall Street Journal, Barron's, MarketWatch, The Globe & Mail, IBD, FN, Private Equity News, Dow Jones Newswires

### Broadcast (add-on)
- TV & radio transcript monitoring (available via API add-on)

### First-Party / Custom Content
- **BYOC (Bring Your Own Content)** — CSV upload of first-party data (survey responses, customer feedback, licensed editorial/social) for analysis alongside Meltwater data

---

## Key Technical Capabilities

### Vector Database
- 20+ billion vectors; launched at scale in 2025
- Enables: Mira's question answering, 79% improvement in relevance accuracy, semantic search across platform
- Powers: AI Sorting (ranks by meaning not keyword), Top Themes (grouping related stories), AI Summaries (diverse perspectives from varied but related content), improved clustering

### Enrichments (current)
- Sentiment analysis (English, improving to 5-point scale from 3-point)
- Entity extraction (people, brands, products, locations)
- Reach / engagement metrics
- Geographic tagging
- Risk scoring and categorisation (ESG, reputational, regulatory)
- Bot detection and misinfo flagging
- Visual analytics (logo detection, celebrity detection, image analysis)

### Enrichments (2026 improvements)
- **Stronger core enrichments** — GPT-level quality at scale; reduced neutral sentiment bias
- **Expanded sentiment depth** — 3-level → 5-level scale; entity-level sentiment (how the brand specifically is perceived in a post, not just post-level)
- **Speech-to-Text** — video transcript indexing (Instagram + TikTok in Q1; YouTube + Facebook in Q2)
- **Visual Analytics** — logo and celebrity detection in filter panel
- **LLM-based custom enrichments** — natural language prompts to categorise content by brand-specific terminology (trust, sustainability, innovation) — replaces manual Boolean tagging
- **Risk Scoring & Categorisation** — automated classification of content by risk type (feeds Reputation Intelligence)

### Unified Profiles
- Journalist, influencer, and source profiles unified across products
- Semantic profile search
- Scalable agentic enrichments
- Universal Author Profile (consistent author view across Explore, Media Relations)

---

## Reputation Intelligence (cross-suite initiative, 2026)

A major 2026 initiative that spans monitoring, analysis, reporting, and next actions:

**Detect**
- Risk categories in Unified Filters
- Health labels on content cards in Explore and Monitor
- Risk scoring on content

**Understand**
- LLM-based prompts for custom risk categories
- Templated + custom Reputation dashboards in Unified Dashboards
- Narrative Risk Score (NRS)

**Defend**
- Automated bot + fake image detection
- Risk alerting via Alerts system
- Reputation Management Playbooks (triggered alert-based action guides)

**Packaging**: Initially included at no additional cost across existing packages; plans to introduce paid add-on as solution matures in 2026.

---

## 2026 Roadmap

### Q1 2026
- YouTube channel-based monitoring expansion
- Substack as dedicated source type
- Geo-location + reach data for YouTube & TikTok
- Risk Categories in Unified Filters
- BYOC CSV Upload
- Speech-to-Text (Instagram + TikTok)
- 24 months historical data in Explore
- Brand Sentiment (entity-level sentiment in Explore, English, Enterprise)
- China Social via Midu

### Q2 2026
- Visual Analytics (logo + celebrity filter in Explore)
- Contextualised AI Enrichments (LLM-based custom enrichment/tagging)
- Unified Social Connections + Setup Improvements (authenticate once; use across earned, owned, paid)
- Facebook/IG coverage expansion
- Facebook/IG and X geo improvements
- Profile search relevance and recommendations
- 5-point scale entity-level sentiment
- Speech-to-Text: YouTube + Facebook
- Telegram as a source
- Meta Business Manager authentication for Facebook/IG (more stable long-term access)
- In-app source issue reporting
- Content: Unified Klear Data (Stories + campaign data accessible in Explore/+)

### H2 2026 Vision
- Risk Intelligence Add-On (premium tier)
- Continuous accuracy improvements across more languages
- Aspect/topic-based sentiment (how is brand perceived specifically on sustainability, quality, etc.)
- Visual Search (search by image)

---

## Suite Connections
Everything runs on this layer. Key connections:
- **Explore/Explore+** — all content, enrichments, vector search delivered here
- **Mira Studio** — vector database powers question answering, semantic search, summaries
- **Unified Dashboards** — enriched data, entities, risk signals surface in widgets
- **Alerts** — risk scoring triggers alert conditions
- **Media Relations** — journalist profiles powered by the unified profile architecture
- **Klear** — influencer profiles and creator data feeds into Klear discovery
- **GenAI Lens** — separate data layer (LLM responses) but connected to unified profiles and dashboards
