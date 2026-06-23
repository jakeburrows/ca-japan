---
name: meltwater-brand-may2026
description: >
  Apply Meltwater's May 2026 Visual Brand Guidelines when creating any presentation, dashboard,
  artifact, slide deck, one-pager, report, social asset, event banner, or any other branded
  visual output. Trigger this skill whenever the user asks for anything Meltwater-branded,
  mentions "our brand", "brand guidelines", "on brand", or asks to make something look like
  Meltwater material. Also trigger when building or restyling any internal tool, HTML artifact,
  or React component that should reflect Meltwater's visual identity. Always read this file
  before generating any Meltwater-branded visual output — even for quick one-pagers or
  internal slides. This supersedes any older Meltwater brand skill.
---

# Meltwater Visual Brand Guide — May 2026

Source: Meltwater Visual Brand Guide May 2026 (Proprietary and Confidential)

---

## Typography

**Hero font:** GT Walsheim
**Digital fallback:** Poppins (Google Fonts — use when GT Walsheim unavailable, e.g. Google Slides/Docs)
**Last resort:** Arial or Helvetica

### GT Walsheim weights available
| Weight | font-weight |
|--------|-------------|
| Thin   | 100 |
| Light  | 300 |
| Regular | 400 |
| Medium | 500 |
| Bold   | 700 |
| Black  | 900 |

### Typography rules
- **Sentence case** for all headlines — never all-caps, never title case (exception: actual product/publication titles)
- Avoid Thin weight — difficult to read
- Display headings: GT Walsheim Bold, 100% leading, -15 tracking
- Body text: GT Walsheim Regular, auto leading, -5 tracking
- Supporting headings: GT Walsheim Bold, auto leading, -5 tracking
- Medium weight: single line spacing for additional supporting text

### For HTML/React artifacts
```css
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;900&display=swap');
font-family: 'Poppins', Arial, Helvetica, sans-serif;
```

---

## Color Palette

### Core colors (primary — hero colors for external communications)

| Name | HEX | RGB | Notes |
|------|-----|-----|-------|
| Meltwater Brand Teal | `#28BBBB` | 40, 187, 187 | Primary brand signal |
| Medium Teal | `#00A7A5` | — | Depth, hover states |
| Dark Teal | `#1C7070` | — | Headers, dark backgrounds |
| Gray | `#F0F4F4` | — | Cool blue-tinted light gray for backgrounds |
| Black | `#1A1A1A` | — | Body text, CTAs (near-black, not pure black) |

**White `#FFFFFF`, Meltwater Teal `#28BBBB`, and Dark Teal `#1C7070` are the hero colors** for external communications. Use these when there are no other brand elements to give context.

### Teal tints (use with teal family only)

| Name | HEX |
|------|-----|
| Teal Tint 1 | `#A3DFDF` |
| Teal Tint 2 | `#C0EBEB` |
| Teal Tint 3 | `#E1EFF0` |

### Accent colors (internal presentations and organic social only)

| Name | HEX | Pantone |
|------|-----|---------|
| Orange | `#FF6221` | 165C |
| Yellow | `#FFCC01` | 012C |
| Purple | `#B627A1` | 247C |

### Accent tints (must be paired with their own accent only — never mix across families)

| Accent | Medium Tint | Light Tint |
|--------|-------------|------------|
| Orange `#FF6221` | `#FFDDCC` | `#FFEFEA` |
| Yellow `#FFCC01` | `#FCFCCC` | `#FFFAE7` |
| Purple `#B627A1` | `#E0A6D7` | `#F0D4EC` |

### Color rules — critical
- **Do NOT use accent colors as hero** where there are no other brand elements to give context
- **Do NOT mix accent families** in a single design (e.g. no Orange + Purple tint together)
- Only full-saturation accent + its corresponding tint(s) can appear together
- Limit any design to 2–3 colors max
- No gradients (exception: Meltwater Summit / Mira AI product only)
- `#1A1A1A` is the only color for body text and CTA buttons

### CSS variables for HTML/React
```css
:root {
  --mw-teal:        #28BBBB;
  --mw-teal-medium: #00A7A5;
  --mw-teal-dark:   #1C7070;
  --mw-teal-t1:     #A3DFDF;
  --mw-teal-t2:     #C0EBEB;
  --mw-teal-t3:     #E1EFF0;
  --mw-gray:        #F0F4F4;
  --mw-black:       #1A1A1A;
  --mw-white:       #FFFFFF;
  /* Accents — internal/social use only */
  --mw-orange:      #FF6221;
  --mw-yellow:      #FFCC01;
  --mw-purple:      #B627A1;
  --mw-orange-mid:  #FFDDCC;
  --mw-orange-lt:   #FFEFEA;
  --mw-yellow-mid:  #FCFCCC;
  --mw-yellow-lt:   #FFFAE7;
  --mw-purple-mid:  #E0A6D7;
  --mw-purple-lt:   #F0D4EC;
}
```

---

## Logo

**Components:** Eyecon (eye symbol) + Bracket + Word-mark = full logo
- Always use the full logo (eyecon + word-mark) unless corporate approval is given for eyecon alone
- Minimum size: 75px wide (digital), 1.2 inches (print)
- Exclusion zone: equal to the center of the eyecon on all sides
- Logo colors: Meltwater Teal `#28BBBB` on white/light backgrounds; White on teal/dark backgrounds
- Never stretch, recolor, rotate, or add taglines
- For landscape layouts: use standard horizontal logo
- For extreme portrait layouts only: stacked logo may be used

---

## Data Visualization

Style is **refined and restrained**:
- Balanced, limited use of color — teal family as primary data color
- Sophisticated typography providing clear information hierarchy
- Do not overwhelm — clarity over decoration
- Use teal tints (`#A3DFDF`, `#C0EBEB`) for secondary series or backgrounds in charts
- Use Medium Teal `#00A7A5` or Dark Teal `#1C7070` for emphasis/primary series
- Accent colors (orange/yellow/purple) may be used sparingly for a single highlighted data point if paired with their tint

---

## Brand Shapes

Three approved graphic devices:
1. **Bracket** — derived from the eyecon's angled shapes; use to layer with photography, as a typographic anchor, or as a 3D texture
2. **Pills** — two-pill and up-to-four-pill arrangements (30° and 52° angles)
3. **Chart elements and UI toggles** — abstractions related to Meltwater's platform/data processing

---

## Iconography

- Icons support text — they are not storytelling replacements for imagery
- Display in filled teal circles (`#28BBBB` background, white icon)
- Thin line style, scaled line weights
- Teal circle icons only — do not use accent colors for icon backgrounds

---

## Photography

Two audience personas to reflect:
- **Signal Seekers** — close to data, focused, filtering information
- **Strategic Thinkers** — big picture, decisive, forward-looking

### What to use
- Real people in authentic professional situations
- Natural lighting, credible settings
- Round image corners when used in layouts

### What to avoid
- Unrealistic scenes with too many people
- Overused cliché studio styling with fake emotion
- Dated graphics/overlays (glowing AI hands, neon tech aesthetics)
- AI-generated images

---

## Structural Patterns for HTML/React/Dashboards

```
Header/topbar:    background #28BBBB or #1C7070, white text
Body:             background #FFFFFF, text #1A1A1A
Cards/surfaces:   background #FFFFFF, border #E1EFF0 or #F0F4F4
Hover/active:     background #F0F4F4 or #E1EFF0 (teal tint 3)
KPI top-borders:  #28BBBB (default), semantic colors for status
Table headers:    background #28BBBB, text #FFFFFF
Active tab underline: #28BBBB
CTA buttons:      background #1A1A1A, text #FFFFFF
Secondary buttons: border #1A1A1A, background transparent
Muted text:       #1C7070 or mix of #1A1A1A at lower opacity
Border/dividers:  #E1EFF0 or #F0F4F4
```

---

## Presentation Standards

### Slide structure
- **Cover/title slides:** Teal (`#28BBBB`) background, white bold GT Walsheim heading, sentence case
- **Content slides:** White background, `#1A1A1A` body text, teal accents sparingly in headers/structural elements
- **Section dividers:** Bold, create visual pace — can use teal or white+black
- **Thank you/closing:** Teal background with white text, Meltwater logo

### Rules
- One color per slide (full-saturation accent + its tint only)
- Variation across the deck is fine — not every slide the same
- Typography leads, color supports
- Enterprise template: core brand colors only (teal family + black/white) — no accent colors
- All-purpose template: accent colors allowed sparingly with their tints

---

## Blog / Article / Social Assets

- Bracket used as image overlay/crop device
- Graph lines and dot matrix as light background graphic texture
- Meltwater Teal is the dominant color throughout
- One accent color may appear with its corresponding tint only
- Social: focus on single clear data point, minimal structured info
- Accent colors appropriate for organic social highlights

---

## Quick Checklist Before Finalizing Any Output

- [ ] Font: Poppins (if GT Walsheim unavailable) → Arial/Helvetica last resort
- [ ] Sentence case headlines — no all-caps, no title case
- [ ] Max 2–3 colors per design
- [ ] Teal `#28BBBB` as primary brand signal
- [ ] `#1A1A1A` for all body text and CTAs
- [ ] Accent colors only for internal/social — not as hero in external comms
- [ ] No mixing of accent families in one design
- [ ] No gradients
- [ ] Logo minimum 75px wide with correct exclusion zone
- [ ] Rounded image corners if photography is used
- [ ] Data viz: restrained teal-family palette, clear hierarchy
