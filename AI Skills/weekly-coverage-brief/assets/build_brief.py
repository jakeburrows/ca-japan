"""
Weekly Coverage Brief — single-page PDF template.

USAGE: Edit the CONFIG block below with the week's data, then run:
    python build_brief.py

OUTPUT: /mnt/user-data/outputs/<company_slug>_weekly_brief.pdf
"""

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY, TA_RIGHT
from reportlab.platypus.flowables import Flowable
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon, Circle
import math
import os
import re

# ════════════════════════════════════════════════════════════════════════════
#  CONFIG — fill in before running
# ════════════════════════════════════════════════════════════════════════════

CONFIG = {
    # — Header —
    "company_name": "Anthropic",
    "date_range":   "Apr 20 – Apr 27, 2026",

    # — Brand —
    # Optional path to a company logo PNG (white version, transparent bg recommended).
    # If None, header shows just the company name.
    "logo_path": "/home/claude/anthropic_logo_white.png",

    # Brand color used for accents (eyebrow text, links, dots, recommendation badges).
    "accent_hex":    "#C89B76",
    "accent_dk_hex": "#A07654",

    # — The story this week —
    "story_summary": (
        "<b>Anthropic's launch of Claude Mythos Preview</b> dominated the news cycle, "
        "generating the company's largest mention volume in three months and broadly "
        "favorable but polarized coverage. Withholding the model on safety grounds — "
        "paired with the $100M Project Glasswing consortium — secured supportive framing "
        "across mainstream tech press. A sceptical counter-narrative led by Bruce "
        "Schneier and amplified by the data-leak origin is emerging, while a third "
        "thread — Mythos as evidence of a structural cybersecurity shift — is the "
        "fastest-growing storyline and the one to actively shape going forward."
    ),

    # — Coverage analytics —
    # Mentions over time: 7–8 daily data points
    "mentions_dates":  ["4/20","4/21","4/22","4/23","4/24","4/25","4/26","4/27"],
    "mentions_values": [38, 52, 71, 95, 142, 118, 88, 76],
    "mentions_peak_label": "Glasswing event",   # caption under peak day, optional ""

    # Sentiment breakdown (must sum to ~100)
    "sentiment_positive": 48,
    "sentiment_neutral":  31,
    "sentiment_negative": 21,
    "sentiment_total_mentions": 680,    # used in the chart subtitle

    # — Articles driving the narrative —
    # 5 articles. Sentiment must be one of: "Positive", "Neutral", "Negative"
    # Reach is a string (e.g. "12.4M"). URL is the link target.
    "articles": [
        {
            "outlet": "NBC News",
            "title": "Anthropic Says Newest AI Model Is Too Powerful to Release to Public",
            "summary": "Set the dominant frame: principled restraint plus Project Glasswing as a $100M consortium with Amazon, Apple, Microsoft, NVIDIA.",
            "reach": "12.4M",
            "sentiment": "Positive",
            "url": "https://www.nbcnews.com/tech/security/anthropic-project-glasswing-mythos-preview-claude-gets-limited-release-rcna267234",
        },
        {
            "outlet": "Fortune",
            "title": "Anthropic 'Mythos' AI Model — A Step Change in Capabilities",
            "summary": "Broke the story via accidental data-cache exposure. Framed launch as reactive, raising IPO-readiness questions.",
            "reach": "8.7M",
            "sentiment": "Neutral",
            "url": "https://fortune.com/2026/03/26/anthropic-says-testing-mythos-powerful-new-ai-model-after-data-leak-reveals-its-existence-step-change-in-capabilities/",
        },
        {
            "outlet": "Schneier on Security",
            "title": "On Anthropic's Mythos Preview and Project Glasswing",
            "summary": "The most-cited sceptical take. Called the launch \"very much a PR play\" and noted reporters uncritically repeated talking points.",
            "reach": "1.2M",
            "sentiment": "Negative",
            "url": "https://www.schneier.com/blog/archives/2026/04/on-anthropics-mythos-preview-and-project-glasswing.html",
        },
        {
            "outlet": "Bloomberg",
            "title": "The Potential Peril and Profit of Anthropic's Mythos",
            "summary": "Framed the story through investor lens: Wall Street fear alongside a reported $800B valuation context. Bridged alarm and opportunity.",
            "reach": "6.1M",
            "sentiment": "Neutral",
            "url": "https://www.bloomberg.com/news/articles/2026-04-23/video-the-potential-peril-and-profit-of-anthropic-s-mythos",
        },
        {
            "outlet": "InfoQ",
            "title": "Anthropic Releases Claude Mythos Preview with Cybersecurity Capabilities",
            "summary": "Deep-technical frame for developer audiences. Highlighted 181 Firefox exploits versus Opus 4.6's two, and a 27-year-old OpenBSD bug.",
            "reach": "0.9M",
            "sentiment": "Positive",
            "url": "https://www.infoq.com/news/2026/04/anthropic-claude-mythos/",
        },
    ],

    # — Strategic recommendations —
    # Exactly 3 recommendations. Each one anchored in something specific from the
    # week's coverage so it feels grounded, not generic.
    "recommendations": [
        {
            "title": "Get ahead of the systemic-cybersecurity narrative",
            "body":  "The fastest-growing storyline this week — Mythos as evidence of a structural shift in cyber risk — is being shaped largely by analysts and outside experts (Schneier, SecurityBrief, CFR). Anthropic should publish a forward-looking POV from leadership that owns this framing before it solidifies without you in it.",
        },
        {
            "title": "Plan a Glasswing outcomes update before the 135-day disclosure window",
            "body":  "Bruce Schneier's \"PR play\" critique gained meaningful traction (1.2M reach, widely re-cited). The most direct counter is concrete defensive results: schedule a coordinated disclosure with 3–5 Glasswing partners showing patched vulnerabilities and measurable defender impact, before the 135-day clock creates a credibility vacuum.",
        },
        {
            "title": "Decouple Mythos messaging from IPO-adjacent perception",
            "body":  "Fortune and TruenetLab both linked Mythos to a reported 2026 IPO timeline, framing the launch cadence as commercially motivated. Future safety-driven announcements should land at distinct moments from any commercial milestones, with messaging that explicitly anchors the decision in capability data rather than market context.",
        },
    ],
}

OUTPUT_DIR = "/mnt/user-data/outputs"


# ════════════════════════════════════════════════════════════════════════════
#  Layout — do not edit below unless you want to change the design
# ════════════════════════════════════════════════════════════════════════════

def build(cfg):
    # Resolve palette
    ACCENT        = colors.HexColor(cfg["accent_hex"])
    ACCENT_DK     = colors.HexColor(cfg["accent_dk_hex"])
    ACCENT_LT     = colors.HexColor("#F5EBDC")
    ACCENT_BORDER = colors.HexColor("#E8D5BC")
    DARK          = colors.HexColor("#1A1108")
    TEXT          = colors.HexColor("#2A2218")
    TEXT_MUTED    = colors.HexColor("#6B6258")
    BORDER        = colors.HexColor("#EAEAEA")
    SOFT_BG       = colors.HexColor("#F9F7F3")
    POS = colors.HexColor("#7A9B6E")
    NEU = colors.HexColor("#B8A88A")
    NEG = colors.HexColor("#C97B5C")
    SENT_FILL = {"Positive": POS, "Neutral": NEU, "Negative": NEG}

    # Output path
    slug = re.sub(r"[^a-z0-9]+", "_", cfg["company_name"].lower()).strip("_")
    output = os.path.join(OUTPUT_DIR, f"{slug}_weekly_brief.pdf")
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    W, H = letter
    CONTENT_LM = 0.42*inch
    CONTENT_RM = 0.42*inch
    CONTENT_W  = W - CONTENT_LM - CONTENT_RM

    def S(name, **kw):
        return ParagraphStyle(name, **kw)

    SECTION_TTL = S("st", fontName="Helvetica-Bold", fontSize=11,
                    textColor=TEXT, leading=13, spaceAfter=6)
    BODY        = S("b",  fontName="Helvetica", fontSize=8,
                    textColor=TEXT, leading=11, alignment=TA_JUSTIFY, spaceAfter=0)
    ART_OUTLET  = S("ao", fontName="Helvetica-Bold", fontSize=6.2,
                    textColor=ACCENT_DK, leading=8, spaceAfter=2)
    ART_TTL     = S("at", fontName="Helvetica-Bold", fontSize=7.6,
                    textColor=TEXT, leading=9.5, spaceAfter=2)
    ART_BODY    = S("ab", fontName="Helvetica", fontSize=7,
                    textColor=TEXT_MUTED, leading=9.5, alignment=TA_LEFT, spaceAfter=2)
    ART_LINK    = S("al", fontName="Helvetica-Bold", fontSize=6.5,
                    textColor=ACCENT_DK, leading=8, spaceAfter=0)
    META_VAL    = S("mv", fontName="Helvetica-Bold", fontSize=10,
                    textColor=TEXT, leading=12, alignment=TA_CENTER, spaceAfter=0)
    META_LBL    = S("ml", fontName="Helvetica", fontSize=6,
                    textColor=TEXT_MUTED, leading=8, alignment=TA_CENTER)
    REC_T       = S("rt", fontName="Helvetica-Bold", fontSize=8.2,
                    textColor=TEXT, leading=10, spaceAfter=2)
    REC_B       = S("rb", fontName="Helvetica", fontSize=7.4,
                    textColor=TEXT_MUTED, leading=10, spaceAfter=0, alignment=TA_JUSTIFY)
    REC_NUM     = S("rn", fontName="Helvetica-Bold", fontSize=11,
                    textColor=colors.white, leading=13, alignment=TA_CENTER)
    FOOTER_S    = S("ft", fontName="Helvetica", fontSize=6.5,
                    textColor=TEXT_MUTED, leading=9, alignment=TA_CENTER)

    # Header flowable
    class HeaderBand(Flowable):
        def __init__(self, height, company, daterange, logo_path):
            Flowable.__init__(self)
            self.h = height
            self.company = company
            self.daterange = daterange
            self.logo_path = logo_path
        def wrap(self, aw, ah):
            return (CONTENT_W, self.h)
        def draw(self):
            c = self.canv
            c.setFillColor(DARK)
            c.rect(-CONTENT_LM, 0, W, self.h + 100, fill=1, stroke=0)
            c.setFillColor(ACCENT)
            c.rect(-CONTENT_LM, 0, W, 2.5, fill=1, stroke=0)
            if self.logo_path and os.path.exists(self.logo_path):
                try:
                    from reportlab.lib.utils import ImageReader
                    img = ImageReader(self.logo_path)
                    iw, ih = img.getSize()
                    target_h = 9
                    target_w = target_h * (iw/ih)
                    c.drawImage(self.logo_path, 0, self.h - 18,
                               width=target_w, height=target_h, mask='auto')
                except Exception:
                    pass
            c.setFont("Helvetica-Bold", 18)
            c.setFillColor(colors.white)
            c.drawString(0, self.h - 44, f"{self.company} Weekly Brief")
            c.setFont("Helvetica", 8)
            c.setFillColor(colors.HexColor("#C8B89A"))
            c.drawString(0, self.h - 58, "Coverage analysis · top stories · sentiment & reach")
            c.setFont("Helvetica-Bold", 6)
            c.setFillColor(colors.HexColor("#C8B89A"))
            lbl = "REPORTING PERIOD"
            tw_lbl = c.stringWidth(lbl, "Helvetica-Bold", 6)
            c.drawString(CONTENT_W - tw_lbl, self.h - 35, lbl)
            c.setFont("Helvetica-Bold", 10)
            c.setFillColor(ACCENT)
            tw = c.stringWidth(self.daterange, "Helvetica-Bold", 10)
            c.drawString(CONTENT_W - tw, self.h - 50, self.daterange)

    class HRuleSoft(Flowable):
        def __init__(self, color=BORDER, thickness=0.5):
            Flowable.__init__(self)
            self.color = color
            self.thickness = thickness
        def wrap(self, aw, ah):
            return (CONTENT_W, self.thickness + 1)
        def draw(self):
            self.canv.setStrokeColor(self.color)
            self.canv.setLineWidth(self.thickness)
            self.canv.line(0, 0, CONTENT_W, 0)

    # Charts
    def make_mentions_chart(width, height):
        d = Drawing(width, height)
        dates  = cfg["mentions_dates"]
        values = cfg["mentions_values"]
        max_v = max(80, math.ceil(max(values) / 40) * 40)
        n = len(values)
        pad_l, pad_r, pad_t, pad_b = 24, 8, 12, 22
        pw = width - pad_l - pad_r
        ph = height - pad_t - pad_b
        gridvals = [int(max_v * f) for f in (0.25, 0.5, 0.75, 1.0)]
        for gv in gridvals:
            gy = pad_b + (gv / max_v) * ph
            d.add(Line(pad_l, gy, pad_l + pw, gy,
                       strokeColor=colors.HexColor("#F0EAE0"), strokeWidth=0.5))
            d.add(String(pad_l - 4, gy - 2, str(gv),
                         fontName="Helvetica", fontSize=5.8,
                         fillColor=TEXT_MUTED, textAnchor="end"))
        pts = []
        for i, v in enumerate(values):
            x = pad_l + (i / (n - 1)) * pw
            y = pad_b + (v / max_v) * ph
            pts.append((x, y))
        poly = [pad_l, pad_b]
        for x, y in pts:
            poly.extend([x, y])
        poly.extend([pad_l + pw, pad_b])
        d.add(Polygon(points=poly, fillColor=ACCENT_LT, strokeColor=None, fillOpacity=0.85))
        for i in range(len(pts) - 1):
            x1, y1 = pts[i]
            x2, y2 = pts[i+1]
            d.add(Line(x1, y1, x2, y2, strokeColor=ACCENT_DK, strokeWidth=1.5))
        peak_idx = values.index(max(values))
        for i, ((x, y), date) in enumerate(zip(pts, dates)):
            if i == peak_idx:
                d.add(Circle(x, y, 3.2, fillColor=ACCENT_DK, strokeColor=colors.white, strokeWidth=1.2))
                d.add(String(x, y + 8, f"PEAK · {values[i]}",
                             fontName="Helvetica-Bold", fontSize=5.8,
                             fillColor=ACCENT_DK, textAnchor="middle"))
            else:
                d.add(Circle(x, y, 1.8, fillColor=ACCENT_DK, strokeColor=None))
            d.add(String(x, pad_b - 9, date,
                         fontName="Helvetica", fontSize=5.8,
                         fillColor=TEXT_MUTED, textAnchor="middle"))
        if cfg.get("mentions_peak_label"):
            lx, _ = pts[peak_idx]
            d.add(String(lx, pad_b - 17, cfg["mentions_peak_label"],
                         fontName="Helvetica-Oblique", fontSize=5.5,
                         fillColor=TEXT_MUTED, textAnchor="middle"))
        return d

    def make_sentiment_chart(width, height):
        d = Drawing(width, height)
        pos = cfg["sentiment_positive"]
        neu = cfg["sentiment_neutral"]
        neg = cfg["sentiment_negative"]
        cx, cy = 36, height/2 - 2
        r_outer, r_inner = 26, 16
        segments = [(pos, POS), (neu, NEU), (neg, NEG)]
        start_angle = 90
        for pct, col in segments:
            end_angle = start_angle - (pct / 100) * 360
            pts_w = [cx, cy]
            steps = max(8, int(pct / 2))
            for s in range(steps + 1):
                ang = math.radians(start_angle - (pct / 100) * 360 * (s / steps))
                pts_w.extend([cx + r_outer * math.cos(ang), cy + r_outer * math.sin(ang)])
            d.add(Polygon(points=pts_w, fillColor=col, strokeColor=None))
            start_angle = end_angle
        d.add(Circle(cx, cy, r_inner, fillColor=colors.white, strokeColor=None))
        d.add(String(cx, cy + 1, f"+{pos - neg}",
                     fontName="Helvetica-Bold", fontSize=12,
                     fillColor=TEXT, textAnchor="middle"))
        d.add(String(cx, cy - 8, "NET SCORE",
                     fontName="Helvetica", fontSize=4.8,
                     fillColor=TEXT_MUTED, textAnchor="middle"))
        lx, pct_col_w, label_w = 76, 22, 42
        bar_start = lx + label_w
        bar_w = width - bar_start - pct_col_w
        items = [("Positive", pos, POS), ("Neutral", neu, NEU), ("Negative", neg, NEG)]
        ly_start = height - 16
        for i, (lbl, val, col) in enumerate(items):
            y = ly_start - i * 18
            d.add(Rect(lx, y, 7, 7, fillColor=col, strokeColor=None))
            d.add(String(lx + 11, y + 3, lbl,
                         fontName="Helvetica-Bold", fontSize=6.5,
                         fillColor=TEXT, textAnchor="start"))
            d.add(Rect(bar_start, y + 1, bar_w, 5,
                       fillColor=colors.HexColor("#F0EAE0"), strokeColor=None))
            d.add(Rect(bar_start, y + 1, bar_w * (val/100), 5,
                       fillColor=col, strokeColor=None))
            d.add(String(width, y + 3, f"{val}%",
                         fontName="Helvetica-Bold", fontSize=7.5,
                         fillColor=col, textAnchor="end"))
        return d

    # Build story
    doc = SimpleDocTemplate(output, pagesize=letter,
                            leftMargin=CONTENT_LM, rightMargin=CONTENT_RM,
                            topMargin=0, bottomMargin=0.12*inch)
    story = []

    # Header
    story.append(HeaderBand(66, cfg["company_name"], cfg["date_range"], cfg.get("logo_path")))
    story.append(Spacer(1, 7))

    # Story this week
    story.append(Paragraph("The story this week", SECTION_TTL))
    sb = Table([[Paragraph(cfg["story_summary"], BODY)]], colWidths=[CONTENT_W])
    sb.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), SOFT_BG),
        ('BOX', (0,0), (-1,-1), 0.5, BORDER),
        ('LEFTPADDING', (0,0), (-1,-1), 12),
        ('RIGHTPADDING', (0,0), (-1,-1), 12),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(sb)
    story.append(Spacer(1, 8))

    # Coverage analytics
    story.append(Paragraph("Coverage analytics", SECTION_TTL))
    chart_w = (CONTENT_W - 12) / 2
    chart_h = 1.2*inch
    inner_w = chart_w - 24
    inner_h = chart_h - 28

    chart1_inner = Table(
        [[Paragraph("MENTIONS OVER TIME",
            S("ch1", fontName="Helvetica-Bold", fontSize=7,
              textColor=TEXT, leading=9, spaceAfter=1))],
         [Paragraph("Daily news mentions across all tracked outlets",
            S("ch1s", fontName="Helvetica", fontSize=6.2,
              textColor=TEXT_MUTED, leading=8, spaceAfter=4))],
         [make_mentions_chart(inner_w, inner_h)]],
        colWidths=[inner_w])
    chart1_inner.setStyle(TableStyle([
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
    ]))

    chart2_inner = Table(
        [[Paragraph("SENTIMENT BREAKDOWN",
            S("ch2", fontName="Helvetica-Bold", fontSize=7,
              textColor=TEXT, leading=9, spaceAfter=1))],
         [Paragraph(f"Tone distribution across {cfg['sentiment_total_mentions']:,} mentions",
            S("ch2s", fontName="Helvetica", fontSize=6.2,
              textColor=TEXT_MUTED, leading=8, spaceAfter=4))],
         [make_sentiment_chart(inner_w, inner_h)]],
        colWidths=[inner_w])
    chart2_inner.setStyle(TableStyle([
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
    ]))

    chart_row = Table(
        [[chart1_inner, "", chart2_inner]],
        colWidths=[chart_w, 12, chart_w], rowHeights=[chart_h])
    chart_row.setStyle(TableStyle([
        ('LEFTPADDING', (0,0), (0,0), 12),
        ('RIGHTPADDING', (0,0), (0,0), 12),
        ('TOPPADDING', (0,0), (0,0), 8),
        ('BOTTOMPADDING', (0,0), (0,0), 6),
        ('LEFTPADDING', (2,0), (2,0), 12),
        ('RIGHTPADDING', (2,0), (2,0), 12),
        ('TOPPADDING', (2,0), (2,0), 8),
        ('BOTTOMPADDING', (2,0), (2,0), 6),
        ('LEFTPADDING', (1,0), (1,0), 0),
        ('RIGHTPADDING', (1,0), (1,0), 0),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BACKGROUND', (0,0), (0,0), colors.white),
        ('BACKGROUND', (2,0), (2,0), colors.white),
        ('BOX', (0,0), (0,0), 0.5, BORDER),
        ('BOX', (2,0), (2,0), 0.5, BORDER),
    ]))
    story.append(chart_row)
    story.append(Spacer(1, 8))

    # Articles
    story.append(Paragraph("Articles driving the narrative", SECTION_TTL))
    art_rows = []
    for a in cfg["articles"]:
        sent_color = SENT_FILL[a["sentiment"]]
        sent_para = Paragraph(
            f'<font color="{sent_color.hexval().replace("0x","#")}" size="11">●</font><br/>'
            f'<b>{a["sentiment"]}</b>',
            S("sp", fontName="Helvetica", fontSize=7, textColor=TEXT,
              leading=10, alignment=TA_CENTER))
        content = [
            Paragraph(a["outlet"].upper(), ART_OUTLET),
            Paragraph(a["title"], ART_TTL),
            Paragraph(a["summary"], ART_BODY),
            Paragraph(
                f'<a href="{a["url"]}" color="{ACCENT_DK.hexval().replace("0x","#")}">'
                f'<u>Read article &rarr;</u></a>',
                ART_LINK),
        ]
        reach_cell = [Paragraph(a["reach"], META_VAL),
                      Paragraph("EST. REACH", META_LBL)]
        art_rows.append([content, reach_cell, sent_para])

    art_col_widths = [
        CONTENT_W - 0.85*inch - 0.75*inch,
        0.85*inch,
        0.75*inch,
    ]
    art_table = Table(art_rows, colWidths=art_col_widths)
    ts = [
        ('VALIGN', (0,0), (0,-1), 'TOP'),
        ('VALIGN', (1,0), (-1,-1), 'MIDDLE'),
        ('LEFTPADDING', (0,0), (-1,-1), 12),
        ('RIGHTPADDING', (0,0), (-1,-1), 12),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('BACKGROUND', (0,0), (-1,-1), colors.white),
        ('BOX', (0,0), (-1,-1), 0.5, BORDER),
    ]
    for r in range(len(cfg["articles"]) - 1):
        ts.append(('LINEBELOW', (0,r), (-1,r), 0.5, BORDER))
    art_table.setStyle(TableStyle(ts))
    story.append(art_table)
    story.append(Spacer(1, 8))

    # Strategic recommendations
    story.append(Paragraph("Strategic recommendations", SECTION_TTL))
    rec_rows = []
    for i, r in enumerate(cfg["recommendations"], 1):
        num_para = Paragraph(str(i), REC_NUM)
        num_cell = Table([[num_para]], colWidths=[0.32*inch], rowHeights=[0.32*inch])
        num_cell.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), ACCENT_DK),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('LEFTPADDING', (0,0), (-1,-1), 0),
            ('RIGHTPADDING', (0,0), (-1,-1), 0),
            ('TOPPADDING', (0,0), (-1,-1), 0),
            ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ]))
        content = [Paragraph(r["title"], REC_T), Paragraph(r["body"], REC_B)]
        rec_rows.append([num_cell, content])

    rec_table = Table(rec_rows, colWidths=[0.42*inch, CONTENT_W - 0.42*inch])
    rec_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (0,-1), 'TOP'),
        ('VALIGN', (1,0), (1,-1), 'TOP'),
        ('LEFTPADDING', (0,0), (0,-1), 0),
        ('RIGHTPADDING', (0,0), (0,-1), 8),
        ('LEFTPADDING', (1,0), (1,-1), 4),
        ('RIGHTPADDING', (1,0), (1,-1), 4),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(rec_table)
    story.append(Spacer(1, 4))

    # Footer
    story.append(HRuleSoft(color=BORDER, thickness=0.5))
    story.append(Spacer(1, 3))
    story.append(Paragraph(
        f"<b>MELTWATER</b> &nbsp;·&nbsp; {cfg['company_name']} Weekly Brief &nbsp;·&nbsp; "
        f"{cfg['date_range']} &nbsp;·&nbsp; Data via Meltwater Unified Retrieval",
        FOOTER_S))

    doc.build(story)
    print(f"✓ Written: {output}")
    return output


if __name__ == "__main__":
    build(CONFIG)
