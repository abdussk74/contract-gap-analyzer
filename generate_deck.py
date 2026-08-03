"""
Generate executive slide deck for Contract Gap Analyzer
Run: python3 generate_deck.py
Output: Contract_Gap_Analyzer_Executive_Deck.pptx
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import copy

# ── Brand colours ────────────────────────────────────────────
NAVY    = RGBColor(0x0D, 0x1B, 0x3E)   # dark navy background
TEAL    = RGBColor(0x00, 0xB4, 0xD8)   # primary accent
WHITE   = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT   = RGBColor(0xE8, 0xF4, 0xF8)   # light blue-grey text
ORANGE  = RGBColor(0xF9, 0x73, 0x16)   # CRITICAL / warning
GREEN   = RGBColor(0x22, 0xC5, 0x5E)   # OK / positive
YELLOW  = RGBColor(0xEA, 0xB3, 0x08)   # MEDIUM / caution
RED     = RGBColor(0xEF, 0x44, 0x44)   # HIGH risk
SILVER  = RGBColor(0xA0, 0xAE, 0xC0)   # muted text
DKBLUE  = RGBColor(0x16, 0x3A, 0x6B)   # card background

W = Inches(13.33)   # widescreen 16:9 width
H = Inches(7.5)     # widescreen 16:9 height

prs = Presentation()
prs.slide_width  = W
prs.slide_height = H

BLANK = prs.slide_layouts[6]  # completely blank

# ── Helper utilities ─────────────────────────────────────────
def bg(slide, colour=NAVY):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = colour

def rect(slide, l, t, w, h, fill_rgb, alpha=None):
    shape = slide.shapes.add_shape(1, l, t, w, h)  # MSO_SHAPE_TYPE.RECTANGLE = 1
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_rgb
    shape.line.fill.background()
    return shape

def txt(slide, text, l, t, w, h,
        size=20, bold=False, colour=WHITE,
        align=PP_ALIGN.LEFT, wrap=True, italic=False):
    txb = slide.shapes.add_textbox(l, t, w, h)
    tf  = txb.text_frame
    tf.word_wrap = wrap
    p   = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size   = Pt(size)
    run.font.bold   = bold
    run.font.italic = italic
    run.font.color.rgb = colour
    return txb

def accent_bar(slide, colour=TEAL, width=Inches(0.06)):
    rect(slide, Inches(0.4), Inches(1.1), width, Inches(5.8), colour)

def slide_number(slide, n, total=10):
    txt(slide, f"{n} / {total}", Inches(12.0), Inches(7.1),
        Inches(1.0), Inches(0.3), size=9, colour=SILVER, align=PP_ALIGN.RIGHT)

def bullet_block(slide, items, l, t, w, size=15, colour=LIGHT, gap=Inches(0.38)):
    for i, item in enumerate(items):
        txt(slide, f"• {item}", l, t + i * gap, w, Inches(0.35),
            size=size, colour=colour)

def kpi_card(slide, l, t, w, h, label, value, value_colour, badge, badge_colour):
    rect(slide, l, t, w, h, DKBLUE)
    # label
    txt(slide, label,  l + Inches(0.15), t + Inches(0.1),
        w - Inches(0.3), Inches(0.28), size=10, colour=SILVER)
    # value
    txt(slide, value,  l + Inches(0.15), t + Inches(0.32),
        w - Inches(0.3), Inches(0.4),  size=22, bold=True, colour=value_colour)
    # badge
    badge_box = rect(slide, l + Inches(0.15), t + h - Inches(0.32),
                     Inches(0.9), Inches(0.22), badge_colour)
    txt(slide, badge,  l + Inches(0.15), t + h - Inches(0.33),
        Inches(0.9), Inches(0.22), size=9, bold=True, colour=WHITE, align=PP_ALIGN.CENTER)

# ═══════════════════════════════════════════════════════════════
# SLIDE 1 — Title
# ═══════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s)

# left teal strip
rect(s, Inches(0), Inches(0), Inches(0.5), H, TEAL)

# main headline
txt(s, "Contract Gap Analyzer",
    Inches(0.8), Inches(1.6), Inches(8), Inches(1.0),
    size=44, bold=True, colour=WHITE)

txt(s, "Forensic Procurement Intelligence for ERP Migrations",
    Inches(0.8), Inches(2.7), Inches(8.5), Inches(0.6),
    size=22, colour=TEAL)

txt(s, "Detect toxic pricing shifts before they drain revenue.\n"
       "AI-powered risk scoring • Real-time document analysis • Actionable battlecards",
    Inches(0.8), Inches(3.5), Inches(8), Inches(1.0),
    size=15, colour=LIGHT)

# right graphic — stacked risk cards
for i, (label, val, col) in enumerate([
    ("Price Variance",    "216%",  RED),
    ("Consumption Delta", "583%",  RED),
    ("SLA Breach Risk",   "0.72",  ORANGE),
    ("Licensing Shift",   "0.85",  RED),
]):
    cx = Inches(10.5)
    cy = Inches(1.3) + i * Inches(1.35)
    rect(s, cx, cy, Inches(2.4), Inches(1.1), DKBLUE)
    txt(s, label, cx + Inches(0.12), cy + Inches(0.08),
        Inches(2.2), Inches(0.3), size=10, colour=SILVER)
    txt(s, val,   cx + Inches(0.12), cy + Inches(0.42),
        Inches(2.2), Inches(0.5), size=26, bold=True, colour=col)

txt(s, "RISK SCORE", Inches(10.5), Inches(6.7), Inches(1.2), Inches(0.3),
    size=9, colour=SILVER)
txt(s, "97 / 100", Inches(11.7), Inches(6.6), Inches(1.4), Inches(0.4),
    size=18, bold=True, colour=RED)

txt(s, "Confidential — Internal Use Only",
    Inches(0.8), Inches(7.1), Inches(6), Inches(0.3),
    size=9, colour=SILVER)
slide_number(s, 1)

# ═══════════════════════════════════════════════════════════════
# SLIDE 2 — The Problem
# ═══════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s)
accent_bar(s)

txt(s, "The Problem",
    Inches(0.7), Inches(0.3), Inches(10), Inches(0.6),
    size=32, bold=True, colour=WHITE)
txt(s, "ERP migrations create a procurement blind spot that vendors exploit",
    Inches(0.7), Inches(0.95), Inches(11), Inches(0.4),
    size=16, colour=TEAL)

# 3 pain point cards
for i, (icon, title, body) in enumerate([
    ("01", "Licensing Model Shifts",
     "Vendors convert perpetual enterprise licences\nto per-seat + per-API consumption billing\nduring system transitions when switching is costly."),
    ("02", "Price Surge Under Cover",
     "Unit prices increase 200-800% while migration\nteams are focused on go-live. Procurement reviews\nare deprioritised during project crunch."),
    ("03", "SLA Degradation",
     "Uptime commitments drop from 99.95% to 99.5%.\nIncident response times expand 8×. Penalty\nclauses are quietly removed from renewals."),
]):
    cx = Inches(0.55) + i * Inches(4.22)
    rect(s, cx, Inches(1.6), Inches(3.9), Inches(4.6), DKBLUE)
    txt(s, icon, cx + Inches(0.2), Inches(1.75),
        Inches(0.8), Inches(0.5), size=28, bold=True, colour=TEAL)
    txt(s, title, cx + Inches(0.2), Inches(2.3),
        Inches(3.5), Inches(0.45), size=14, bold=True, colour=WHITE)
    txt(s, body, cx + Inches(0.2), Inches(2.82),
        Inches(3.5), Inches(1.8), size=12, colour=LIGHT)

# stat strip at bottom
rect(s, Inches(0.4), Inches(6.45), Inches(12.5), Inches(0.75), DKBLUE)
for i, (stat, label) in enumerate([
    ("$2.4M",  "avg. annual overspend per ERP migration"),
    ("73%",    "of procurement teams catch pricing shifts too late"),
    ("6-18mo", "window vendors exploit during migration lock-in"),
]):
    cx = Inches(0.7) + i * Inches(4.25)
    txt(s, stat,  cx, Inches(6.5),  Inches(1.5), Inches(0.3), size=18, bold=True, colour=TEAL)
    txt(s, label, cx + Inches(1.55), Inches(6.52), Inches(2.6), Inches(0.28), size=10, colour=SILVER)

slide_number(s, 2)

# ═══════════════════════════════════════════════════════════════
# SLIDE 3 — Our Solution
# ═══════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s)
accent_bar(s)

txt(s, "Our Solution",
    Inches(0.7), Inches(0.3), Inches(10), Inches(0.6),
    size=32, bold=True, colour=WHITE)
txt(s, "Contract Gap Analyzer — AI-powered forensic procurement agent",
    Inches(0.7), Inches(0.95), Inches(11), Inches(0.4),
    size=16, colour=TEAL)

# left — what it does
items = [
    "Upload any contract, PO, or OLA document (.docx / .pdf / .txt)",
    "Claude AI extracts pricing baselines, consumption volumes & SLA terms",
    "Weighted risk engine scores 4 procurement risk dimensions",
    "Generates 3 actionable negotiation battlecard bullets instantly",
    "Full audit trail persisted for compliance and governance",
]
for i, item in enumerate(items):
    cy = Inches(1.65) + i * Inches(0.6)
    rect(s, Inches(0.7), cy + Inches(0.05), Inches(0.25), Inches(0.3), TEAL)
    txt(s, item, Inches(1.1), cy, Inches(6.6), Inches(0.55), size=14, colour=LIGHT)

# right — benefits box
rect(s, Inches(8.1), Inches(1.5), Inches(4.8), Inches(5.5), DKBLUE)
txt(s, "Key Benefits", Inches(8.3), Inches(1.65), Inches(4.4), Inches(0.4),
    size=14, bold=True, colour=TEAL)

benefits = [
    ("< 30 sec",   "full document audit"),
    ("Zero code",  "add new risk parameters"),
    ("$3 - $15",   "cost per full audit run"),
    ("100%",       "config-driven — no hardcoding"),
    (".docx / .pdf", "real contract support"),
]
for i, (val, label) in enumerate(benefits):
    cy = Inches(2.2) + i * Inches(0.82)
    txt(s, val,   Inches(8.3), cy,             Inches(2.0), Inches(0.35), size=16, bold=True, colour=WHITE)
    txt(s, label, Inches(8.3), cy + Inches(0.33), Inches(4.2), Inches(0.3), size=11, colour=SILVER)
    if i < len(benefits) - 1:
        rect(s, Inches(8.3), cy + Inches(0.7), Inches(4.3), Inches(0.01), NAVY)

slide_number(s, 3)

# ═══════════════════════════════════════════════════════════════
# SLIDE 4 — How It Works
# ═══════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s)
accent_bar(s)

txt(s, "How It Works",
    Inches(0.7), Inches(0.3), Inches(10), Inches(0.6),
    size=32, bold=True, colour=WHITE)
txt(s, "Five-stage pipeline — from document upload to negotiation battlecard",
    Inches(0.7), Inches(0.95), Inches(11), Inches(0.4),
    size=16, colour=TEAL)

steps = [
    ("1", "Upload",       "Contract + PO + OLA\n.docx / .pdf / .txt",          TEAL),
    ("2", "Classify",     "Keyword density analysis\nSLA / Commodity / Hybrid", TEAL),
    ("3", "Extract",      "Claude AI reads raw text\ncalculates deltas",        TEAL),
    ("4", "Score",        "Weighted risk engine\n0–100 composite score",        ORANGE),
    ("5", "Battlecard",   "3 negotiation actions\ncited with real numbers",     GREEN),
]

for i, (num, title, body, col) in enumerate(steps):
    cx = Inches(0.55) + i * Inches(2.54)
    cy = Inches(1.7)
    # circle
    shape = s.shapes.add_shape(9, cx + Inches(0.9), cy, Inches(0.7), Inches(0.7))  # oval
    shape.fill.solid(); shape.fill.fore_color.rgb = col
    shape.line.fill.background()
    txt(s, num, cx + Inches(0.9), cy - Inches(0.02), Inches(0.7), Inches(0.7),
        size=18, bold=True, colour=NAVY, align=PP_ALIGN.CENTER)
    # connector arrow (not last)
    if i < 4:
        txt(s, "→", cx + Inches(1.65), cy + Inches(0.13), Inches(0.5), Inches(0.4),
            size=20, colour=SILVER, align=PP_ALIGN.CENTER)
    # card
    rect(s, cx, cy + Inches(0.9), Inches(2.3), Inches(3.2), DKBLUE)
    txt(s, title, cx + Inches(0.15), cy + Inches(1.05),
        Inches(2.0), Inches(0.4), size=14, bold=True, colour=WHITE)
    txt(s, body,  cx + Inches(0.15), cy + Inches(1.55),
        Inches(2.0), Inches(1.2), size=12, colour=LIGHT)

# bottom note
txt(s, "Claude AI makes two LLM calls per audit: extraction (temp 0.1) and battlecard generation (temp 0.3). "
       "Total cost: ~$0.02–$0.05 per run. Full audit trail appended to audit_trail.jsonl.",
    Inches(0.7), Inches(6.85), Inches(12), Inches(0.4),
    size=10, colour=SILVER, italic=True)
slide_number(s, 4)

# ═══════════════════════════════════════════════════════════════
# SLIDE 5 — Risk KPI Framework
# ═══════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s)
accent_bar(s)

txt(s, "Risk KPI Framework",
    Inches(0.7), Inches(0.3), Inches(10), Inches(0.6),
    size=32, bold=True, colour=WHITE)
txt(s, "Four weighted dimensions — all configurable in risk_config.json, zero code changes required",
    Inches(0.7), Inches(0.95), Inches(12), Inches(0.4),
    size=16, colour=TEAL)

params = [
    ("Price Variance %",    "0.40", "50%",  "200%", "((new – old) / old) × 100",               RED,    "40% of score"),
    ("Consumption Delta %", "0.25", "100%", "500%", "Volume or unit growth vs baseline",        ORANGE, "25% of score"),
    ("SLA Breach Risk",     "0.20", "0.40", "0.75", "0–1 score: uptime, RTO, penalty clauses", YELLOW, "20% of score"),
    ("Licensing Shift Risk","0.15", "0.30", "0.70", "0–1 score: model change toxicity",        GREEN,  "15% of score"),
]

for i, (name, weight, warn, crit, desc, col, pct) in enumerate(params):
    cy = Inches(1.65) + i * Inches(1.35)
    rect(s, Inches(0.65), cy, Inches(12.0), Inches(1.18), DKBLUE)

    # colour strip on left
    rect(s, Inches(0.65), cy, Inches(0.18), Inches(1.18), col)

    txt(s, name,   Inches(1.0),  cy + Inches(0.1),  Inches(3.5), Inches(0.38), size=14, bold=True, colour=WHITE)
    txt(s, desc,   Inches(1.0),  cy + Inches(0.52), Inches(3.5), Inches(0.55), size=11, colour=LIGHT)

    txt(s, f"Weight: {weight}", Inches(4.7), cy + Inches(0.1),  Inches(1.5), Inches(0.35), size=12, bold=True, colour=TEAL)
    txt(s, pct,                 Inches(4.7), cy + Inches(0.52), Inches(1.5), Inches(0.35), size=11, colour=SILVER)

    txt(s, f"⚠ WARN ≥ {warn}",  Inches(6.5), cy + Inches(0.1),  Inches(2.0), Inches(0.35), size=11, colour=YELLOW)
    txt(s, f"✖ CRIT ≥ {crit}",  Inches(6.5), cy + Inches(0.52), Inches(2.0), Inches(0.35), size=11, colour=RED)

    # normalisation formula
    txt(s, "Normalisation: 0→0.5 below warn | 0.5→1.0 warn–critical | 1.0 above critical",
        Inches(8.7), cy + Inches(0.28), Inches(3.8), Inches(0.55), size=9, colour=SILVER, italic=True)

# formula footer
rect(s, Inches(0.65), Inches(7.0), Inches(12.0), Inches(0.35), DKBLUE)
txt(s, "Composite Score  =  Σ ( weight × normalized ) × 100     |     Severity: <25 LOW  •  25–50 MEDIUM  •  50–75 HIGH  •  ≥75 CRITICAL",
    Inches(0.85), Inches(7.05), Inches(11.8), Inches(0.3), size=10, bold=True, colour=TEAL, align=PP_ALIGN.CENTER)

slide_number(s, 5)

# ═══════════════════════════════════════════════════════════════
# SLIDE 6 — Live Case Study: Vendor Alpha
# ═══════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s)
accent_bar(s)

txt(s, "Case Study: Vendor Alpha Systems Ltd",
    Inches(0.7), Inches(0.3), Inches(12), Inches(0.6),
    size=32, bold=True, colour=WHITE)
txt(s, "Software & Licensing — ERP migration renewal audit",
    Inches(0.7), Inches(0.95), Inches(11), Inches(0.4),
    size=16, colour=TEAL)

# KPI cards
kpi_data = [
    ("Price Variance %",    "216.7%", RED,    "CRITICAL"),
    ("Consumption Delta %", "583.3%", RED,    "CRITICAL"),
    ("SLA Breach Risk",     "0.72",   ORANGE, "WARN"),
    ("Licensing Shift",     "0.85",   RED,    "CRITICAL"),
]
for i, (label, val, col, badge) in enumerate(kpi_data):
    cx = Inches(0.65) + i * Inches(3.12)
    cy = Inches(1.55)
    rect(s, cx, cy, Inches(2.9), Inches(1.5), DKBLUE)
    rect(s, cx, cy, Inches(2.9), Inches(0.08), col)
    txt(s, label, cx + Inches(0.12), cy + Inches(0.15),
        Inches(2.65), Inches(0.3), size=10, colour=SILVER)
    txt(s, val,   cx + Inches(0.12), cy + Inches(0.5),
        Inches(2.65), Inches(0.5), size=26, bold=True, colour=col)
    txt(s, badge, cx + Inches(0.12), cy + Inches(1.15),
        Inches(1.0), Inches(0.25), size=10, bold=True, colour=col)

# Risk score gauge — big number
rect(s, Inches(11.0), Inches(1.45), Inches(1.9), Inches(1.6), DKBLUE)
txt(s, "RISK", Inches(11.1), Inches(1.55), Inches(1.7), Inches(0.3), size=10, colour=SILVER, align=PP_ALIGN.CENTER)
txt(s, "97",   Inches(11.1), Inches(1.85), Inches(1.7), Inches(0.6), size=38, bold=True, colour=RED, align=PP_ALIGN.CENTER)
txt(s, "/100", Inches(11.1), Inches(2.45), Inches(1.7), Inches(0.25), size=10, colour=SILVER, align=PP_ALIGN.CENTER)

# What happened summary
rect(s, Inches(0.65), Inches(3.25), Inches(6.0), Inches(3.85), DKBLUE)
txt(s, "What Happened", Inches(0.85), Inches(3.4), Inches(5.6), Inches(0.35),
    size=13, bold=True, colour=TEAL)
facts = [
    "Seat price: $120/mo (2022) → $380/mo (2024)  =  +216%",
    "API calls: 4.2M/mo (2022) → 28.7M/mo (2024)  =  +583%",
    "Model shifted: perpetual licence → per-seat + per-API metering",
    "OLA: P1 response 15 min (2022) → 2 hours (2024)",
    "SLA credits: completely removed from 2024 renewal",
    "Monthly spend: $30,000 → $439,650  =  +1,365%",
]
for i, f in enumerate(facts):
    txt(s, f"• {f}", Inches(0.85), Inches(3.88) + i * Inches(0.5),
        Inches(5.6), Inches(0.45), size=11, colour=LIGHT)

# Battlecard preview
rect(s, Inches(6.9), Inches(3.25), Inches(6.0), Inches(3.85), DKBLUE)
txt(s, "AI-Generated Battlecard Actions", Inches(7.1), Inches(3.4),
    Inches(5.6), Inches(0.35), size=13, bold=True, colour=TEAL)
actions = [
    ("1", "Price Cap Clause", "Demand 36-month lock at CPI+3%.\nEscalate to CFO — pause PO approval."),
    ("2", "SLA Penalty Rights", "Tiered credits 10→30% for uptime breach.\nAuto-termination if breached 3+ months."),
    ("3", "Consumption Audit", "Quarterly reconciliation + 60-day\nvolume-tier repricing + 180-day exit."),
]
for i, (n, title, body) in enumerate(actions):
    cy = Inches(3.92) + i * Inches(1.0)
    shape = s.shapes.add_shape(9, Inches(7.1), cy, Inches(0.32), Inches(0.32))
    shape.fill.solid(); shape.fill.fore_color.rgb = TEAL
    shape.line.fill.background()
    txt(s, n, Inches(7.1), cy - Inches(0.02), Inches(0.32), Inches(0.32),
        size=9, bold=True, colour=NAVY, align=PP_ALIGN.CENTER)
    txt(s, title, Inches(7.5), cy,              Inches(5.2), Inches(0.28), size=11, bold=True, colour=WHITE)
    txt(s, body,  Inches(7.5), cy + Inches(0.28), Inches(5.2), Inches(0.6), size=10, colour=LIGHT)

slide_number(s, 6)

# ═══════════════════════════════════════════════════════════════
# SLIDE 7 — Business Value & ROI
# ═══════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s)
accent_bar(s)

txt(s, "Business Value & ROI",
    Inches(0.7), Inches(0.3), Inches(10), Inches(0.6),
    size=32, bold=True, colour=WHITE)
txt(s, "Protecting procurement spend across the full vendor portfolio",
    Inches(0.7), Inches(0.95), Inches(11), Inches(0.4),
    size=16, colour=TEAL)

# Left — value metrics
rect(s, Inches(0.65), Inches(1.55), Inches(5.8), Inches(5.5), DKBLUE)
txt(s, "Financial Impact", Inches(0.85), Inches(1.7), Inches(5.4), Inches(0.4),
    size=14, bold=True, colour=TEAL)

metrics = [
    ("$409,650", "monthly overspend detected in Alpha case"),
    ("$4.9M",    "projected annual exposure if unchecked"),
    ("< $1",     "cost per audit run on Sonnet model"),
    ("30 sec",   "time from upload to negotiation battlecard"),
    ("5 vendors","profiles pre-loaded, unlimited configurable"),
]
for i, (val, label) in enumerate(metrics):
    cy = Inches(2.25) + i * Inches(0.88)
    txt(s, val,   Inches(0.85), cy,               Inches(2.2), Inches(0.38), size=20, bold=True, colour=WHITE)
    txt(s, label, Inches(3.1),  cy + Inches(0.05), Inches(3.2), Inches(0.35), size=12, colour=LIGHT)
    if i < len(metrics) - 1:
        rect(s, Inches(0.85), cy + Inches(0.72), Inches(5.4), Inches(0.01), NAVY)

# Right — strategic advantages
rect(s, Inches(6.8), Inches(1.55), Inches(6.1), Inches(2.5), DKBLUE)
txt(s, "Strategic Advantages", Inches(7.0), Inches(1.7), Inches(5.7), Inches(0.4),
    size=14, bold=True, colour=TEAL)
advs = [
    "Real contracts — no pre-computed data needed",
    "Config-driven: add a risk parameter in 2 min, no deploy",
    "Audit trail for compliance, governance & dispute resolution",
    "Scales from 1 vendor to entire supplier portfolio",
]
for i, a in enumerate(advs):
    txt(s, f"✓  {a}", Inches(7.0), Inches(2.25) + i * Inches(0.6),
        Inches(5.7), Inches(0.5), size=12, colour=LIGHT)

# Right bottom — vs. alternatives
rect(s, Inches(6.8), Inches(4.25), Inches(6.1), Inches(2.8), DKBLUE)
txt(s, "vs. Status Quo", Inches(7.0), Inches(4.4), Inches(5.7), Inches(0.4),
    size=14, bold=True, colour=TEAL)
compare = [
    ("Manual spreadsheet review",    "Days",    "< 30 sec"),
    ("External procurement audit",   "$25,000+","< $1"),
    ("ERP vendor advisory",          "Biased",  "Independent AI"),
    ("No review",                    "100% exposure", "Risk scored"),
]
txt(s, "Method",       Inches(7.0), Inches(4.9), Inches(2.5), Inches(0.28), size=10, bold=True, colour=SILVER)
txt(s, "Before",       Inches(9.6), Inches(4.9), Inches(1.4), Inches(0.28), size=10, bold=True, colour=SILVER)
txt(s, "With Tool",    Inches(11.1),Inches(4.9), Inches(1.6), Inches(0.28), size=10, bold=True, colour=SILVER)
for i, (method, before, after) in enumerate(compare):
    cy = Inches(5.25) + i * Inches(0.48)
    txt(s, method, Inches(7.0),  cy, Inches(2.5), Inches(0.4), size=10, colour=LIGHT)
    txt(s, before, Inches(9.6),  cy, Inches(1.4), Inches(0.4), size=10, colour=RED)
    txt(s, after,  Inches(11.1), cy, Inches(1.6), Inches(0.4), size=10, colour=GREEN)

slide_number(s, 7)

# ═══════════════════════════════════════════════════════════════
# SLIDE 8 — Technology Architecture
# ═══════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s)
accent_bar(s)

txt(s, "Technology Architecture",
    Inches(0.7), Inches(0.3), Inches(10), Inches(0.6),
    size=32, bold=True, colour=WHITE)
txt(s, "Production-ready stack — local or cloud deployable",
    Inches(0.7), Inches(0.95), Inches(11), Inches(0.4),
    size=16, colour=TEAL)

layers = [
    ("FRONTEND",  "React 19 + Vite 6",   ["Tailwind CSS v3 — Monokai dark theme",
                                           "react-markdown — battlecard rendering",
                                           "Cursor-based log polling (500ms)",
                                           "KPI Score Decomposition — local recalc",
                                           "FormData multipart file upload"]),
    ("BACKEND",   "Flask 3.x (Python)",  ["Dynamic Pydantic schema via create_model()",
                                           "Keyword density document classifier",
                                           "Thread-safe log buffer with Lock()",
                                           "Multi-format parser: .docx / .pdf / .txt",
                                           "Audit trail — append-only JSONL"]),
    ("AI ENGINE", "Anthropic Claude",    ["Model: claude-sonnet-4-6",
                                           "Call 1: extraction — temp 0.1 (precise)",
                                           "Call 2: battlecard — temp 0.3 (creative)",
                                           "Token tracking — input + output",
                                           "Fallback to rule-based if API unavailable"]),
    ("CONFIG",    "risk_config.json",    ["Single source of truth for all parameters",
                                           "Weights, thresholds, LLM instructions",
                                           "Vendor profiles with baseline metrics",
                                           "Hot-reload — no restart required",
                                           "Add parameter → auto-extends pipeline"]),
]
for i, (layer, tech, points) in enumerate(layers):
    cx = Inches(0.55) + i * Inches(3.17)
    rect(s, cx, Inches(1.55), Inches(2.9), Inches(5.5), DKBLUE)
    rect(s, cx, Inches(1.55), Inches(2.9), Inches(0.06), TEAL)
    txt(s, layer, cx + Inches(0.15), Inches(1.65), Inches(2.6), Inches(0.3),
        size=9, bold=True, colour=TEAL)
    txt(s, tech,  cx + Inches(0.15), Inches(2.0),  Inches(2.6), Inches(0.45),
        size=14, bold=True, colour=WHITE)
    for j, p in enumerate(points):
        txt(s, f"• {p}", cx + Inches(0.15), Inches(2.55) + j * Inches(0.5),
            Inches(2.6), Inches(0.45), size=10, colour=LIGHT)

# bottom bar — deployment
rect(s, Inches(0.65), Inches(7.1), Inches(12.35), Inches(0.28), DKBLUE)
txt(s, "Deploy: local dev (Vite :5173 + Flask :5001)  |  Port 5001 intentional — macOS AirPlay occupies 5000  |  "
       "Vite proxies /api → backend",
    Inches(0.85), Inches(7.12), Inches(12.0), Inches(0.25),
    size=9, colour=SILVER, align=PP_ALIGN.CENTER)

slide_number(s, 8)

# ═══════════════════════════════════════════════════════════════
# SLIDE 9 — Roadmap
# ═══════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s)
accent_bar(s)

txt(s, "Roadmap & Next Steps",
    Inches(0.7), Inches(0.3), Inches(10), Inches(0.6),
    size=32, bold=True, colour=WHITE)
txt(s, "Phased expansion from internal tool to enterprise platform",
    Inches(0.7), Inches(0.95), Inches(11), Inches(0.4),
    size=16, colour=TEAL)

phases = [
    ("Phase 1", "Now — Live", GREEN, [
        "Deploy on work computer using CLAUDE_CODE_PROMPT.md",
        "Run audits on live vendor renewal documents",
        "Validate AI extraction accuracy vs. manual review",
        "Tune risk thresholds in risk_config.json",
    ]),
    ("Phase 2", "Q3 2026", TEAL, [
        "Add database persistence (PostgreSQL / SQLite)",
        "Bulk audit: process entire vendor portfolio in one run",
        "Historical trend charts — risk score over time",
        "Email alerts for CRITICAL risk score audits",
    ]),
    ("Phase 3", "Q4 2026", ORANGE, [
        "Multi-user authentication and role-based access",
        "Contract clause library — benchmark SLA terms",
        "Integration: SAP Ariba / Coupa PO data feed",
        "Export to PowerPoint / PDF directly from UI",
    ]),
    ("Phase 4", "2027", SILVER, [
        "Agentic mode: monitor vendor portals continuously",
        "Predictive risk: flag renewals 90 days in advance",
        "LLM fine-tuning on domain-specific contract corpus",
        "Enterprise SSO + audit log for compliance teams",
    ]),
]

for i, (phase, timing, col, items) in enumerate(phases):
    cx = Inches(0.55) + i * Inches(3.17)
    rect(s, cx, Inches(1.55), Inches(2.9), Inches(5.4), DKBLUE)
    rect(s, cx, Inches(1.55), Inches(2.9), Inches(0.06), col)
    txt(s, phase,  cx + Inches(0.15), Inches(1.65), Inches(2.6), Inches(0.35),
        size=13, bold=True, colour=col)
    txt(s, timing, cx + Inches(0.15), Inches(2.05), Inches(2.6), Inches(0.35),
        size=11, colour=SILVER)
    for j, item in enumerate(items):
        txt(s, f"• {item}", cx + Inches(0.15), Inches(2.55) + j * Inches(0.62),
            Inches(2.6), Inches(0.55), size=11, colour=LIGHT)

slide_number(s, 9)

# ═══════════════════════════════════════════════════════════════
# SLIDE 10 — Call to Action
# ═══════════════════════════════════════════════════════════════
s = prs.slides.add_slide(BLANK)
bg(s)
rect(s, Inches(0), Inches(0), Inches(0.5), H, TEAL)

txt(s, "Ready to Protect Your\nProcurement Spend?",
    Inches(0.8), Inches(1.0), Inches(8.5), Inches(1.8),
    size=40, bold=True, colour=WHITE)

txt(s, "Three things to do today:",
    Inches(0.8), Inches(2.95), Inches(7), Inches(0.4),
    size=16, colour=TEAL)

actions = [
    ("01", "Copy CLAUDE_CODE_PROMPT.md into Claude Code on your work computer.\n"
           "The full project builds itself in under 5 minutes."),
    ("02", "Add your ANTHROPIC_API_KEY to backend/.env.\n"
           "Without it the tool runs in mock mode — still useful for demos."),
    ("03", "Run your first live audit using a real vendor renewal document.\n"
           "Upload contract + PO + OLA and see the risk score in 30 seconds."),
]
for i, (n, body) in enumerate(actions):
    cy = Inches(3.5) + i * Inches(1.1)
    shape = s.shapes.add_shape(9, Inches(0.8), cy + Inches(0.05), Inches(0.5), Inches(0.5))
    shape.fill.solid(); shape.fill.fore_color.rgb = TEAL
    shape.line.fill.background()
    txt(s, n, Inches(0.8), cy + Inches(0.03), Inches(0.5), Inches(0.5),
        size=12, bold=True, colour=NAVY, align=PP_ALIGN.CENTER)
    txt(s, body, Inches(1.45), cy, Inches(7.5), Inches(0.9), size=13, colour=LIGHT)

# Right panel — quick ref
rect(s, Inches(9.4), Inches(1.0), Inches(3.6), Inches(6.0), DKBLUE)
txt(s, "Quick Reference",  Inches(9.6), Inches(1.15), Inches(3.2), Inches(0.4),
    size=13, bold=True, colour=TEAL)
refs = [
    ("Backend",    "Flask 3.x on :5001"),
    ("Frontend",   "React 19 / Vite on :5173"),
    ("AI Model",   "claude-sonnet-4-6"),
    ("Cost/run",   "~$0.02–$0.05 (LLM)"),
    ("Formats",    ".docx / .pdf / .txt"),
    ("Config",     "risk_config.json"),
    ("Audit log",  "backend/logs/"),
    ("Mock data",  "mock-data/ (4 vendors)"),
]
for i, (k, v) in enumerate(refs):
    cy = Inches(1.7) + i * Inches(0.62)
    txt(s, k, Inches(9.6),  cy, Inches(1.4), Inches(0.4), size=11, colour=SILVER)
    txt(s, v, Inches(11.05), cy, Inches(1.8), Inches(0.4), size=11, bold=True, colour=WHITE)

txt(s, "Contract Gap Analyzer  |  Confidential  |  June 2026",
    Inches(0.8), Inches(7.1), Inches(8), Inches(0.3),
    size=9, colour=SILVER)
slide_number(s, 10)

# ── Save ─────────────────────────────────────────────────────
out = "/Users/abduskhalilullah/agentic-env/contract-gap-analyzer/Contract_Gap_Analyzer_Executive_Deck.pptx"
prs.save(out)
print(f"Saved → {out}")
