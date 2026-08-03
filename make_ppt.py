from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
import copy

# ---------- Theme ----------
NAVY = RGBColor(0x1F, 0x2A, 0x44)
NAVY2 = RGBColor(0x16, 0x20, 0x35)
TEAL = RGBColor(0x2A, 0x9D, 0x8F)
ORANGE = RGBColor(0xE7, 0x6F, 0x51)
LIGHT = RGBColor(0xF4, 0xF6, 0xFB)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREY = RGBColor(0x5A, 0x64, 0x78)
DARK = RGBColor(0x26, 0x2B, 0x33)
ACCENT = RGBColor(0x4F, 0x9D, 0xE9)

FONT = "Segoe UI"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = prs.slide_width, prs.slide_height


def add_slide():
    return prs.slides.add_slide(BLANK)


def rect(slide, x, y, w, h, fill, line=None):
    sp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    sp.fill.solid()
    sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line
        sp.line.width = Pt(1)
    sp.shadow.inherit = False
    return sp


def txt(slide, x, y, w, h, text, size=18, color=DARK, bold=False, align=PP_ALIGN.LEFT,
        anchor=MSO_ANCHOR.TOP, font=FONT, spacing=1.0, line_spacing=None):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = text
    p.alignment = align
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = color
    p.font.name = font
    if line_spacing:
        p.line_spacing = line_spacing
    if spacing != 1.0:
        p.space_after = Pt(spacing)
    return tb


def bullets(slide, x, y, w, h, items, size=16, color=DARK, gap=8, marker="\u25AA", mcolor=TEAL):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    first = True
    for it in items:
        if isinstance(it, tuple):
            text, lvl = it
        else:
            text, lvl = it, 0
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.text = text
        p.space_after = Pt(gap)
        p.line_spacing = 1.05
        p.level = lvl
        for run in p.runs:
            run.font.name = FONT
            run.font.size = Pt(size if lvl == 0 else size - 2)
            run.font.color.rgb = color
        if lvl == 0:
            p._pPr.set('marL', '0')
        else:
            p._pPr.set('marL', '274320')
        p._pPr.set('indent', '0')
    return tb


def marker_bullets(slide, x, y, w, h, items, size=16, color=DARK, gap=8, mcolor=TEAL, marker="\u25AA"):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    first = True
    for text in items:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(gap)
        p.line_spacing = 1.05
        r1 = p.add_run()
        r1.text = marker + "  "
        r1.font.color.rgb = mcolor
        r1.font.name = FONT
        r1.font.size = Pt(size)
        r1.font.bold = True
        r2 = p.add_run()
        r2.text = text
        r2.font.name = FONT
        r2.font.size = Pt(size)
        r2.font.color.rgb = color
    return tb


def header(slide, title, kicker="SMART FAILURE DETECTION", num=None):
    rect(slide, 0, 0, SW, Inches(1.15), NAVY)
    rect(slide, 0, Inches(1.15), SW, Inches(0.06), TEAL)
    txt(slide, Inches(0.6), Inches(0.16), Inches(10), Inches(0.32), kicker,
        size=12, color=TEAL, bold=True)
    txt(slide, Inches(0.6), Inches(0.46), Inches(10.5), Inches(0.6), title,
        size=26, color=WHITE, bold=True)
    if num is not None:
        txt(slide, Inches(12.2), Inches(0.35), Inches(0.9), Inches(0.5), num,
            size=22, color=TEAL, bold=True, align=PP_ALIGN.RIGHT)
    footer(slide)


def footer(slide):
    txt(slide, Inches(0.6), Inches(7.12), Inches(8), Inches(0.3),
        "Smart Failure Detection  |  Django + Machine Learning Project",
        size=10, color=GREY)


def card(slide, x, y, w, h, title, body, tcolor=NAVY, bcolor=DARK, fill=WHITE, bar=TEAL, tsize=15, bsize=12):
    c = rect(slide, x, y, w, h, fill)
    rect(slide, x, y, Inches(0.09), h, bar)
    txt(slide, x + Inches(0.28), y + Inches(0.16), w - Inches(0.5), Inches(0.5), title,
        size=tsize, color=tcolor, bold=True)
    txt(slide, x + Inches(0.28), y + Inches(0.62), w - Inches(0.55), h - Inches(0.8), body,
        size=bsize, color=bcolor, line_spacing=1.05)
    return c


def badge(slide, x, y, text, fill=TEAL, size=13, w=None, color=WHITE):
    w = w or Inches(0.5 + 0.11 * len(text))
    sp = rect(slide, x, y, w, Inches(0.42), fill)
    tf = sp.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = Inches(0.04)
    tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = color
    return sp


def shape_arrow(slide, x, y, w, h, fill=TEAL):
    sp = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, x, y, w, h)
    sp.fill.solid()
    sp.fill.fore_color.rgb = fill
    sp.line.fill.background()
    sp.shadow.inherit = False
    return sp


def chip(slide, x, y, text, fill=NAVY, size=13, color=WHITE):
    w = Inches(0.45 + 0.12 * len(text))
    sp = rect(slide, x, y, w, Inches(0.5), fill)
    tf = sp.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = color
    return sp


# =========================================================
# SLIDE 1 : TITLE
# =========================================================
s = add_slide()
rect(s, 0, 0, SW, SH, NAVY)
rect(s, 0, Inches(4.7), SW, Inches(0.09), TEAL)
rect(s, Inches(0.85), Inches(1.75), Inches(1.4), Inches(0.14), ORANGE)
txt(s, Inches(0.85), Inches(2.1), Inches(11.5), Inches(1.0),
    "Smart Failure Detection", size=54, color=WHITE, bold=True)
txt(s, Inches(0.85), Inches(3.05), Inches(11.6), Inches(0.6),
    "Startup Risk Assessment & Market Intelligence Platform", size=24, color=RGBColor(0xBF, 0xD3, 0xE6))
txt(s, Inches(0.85), Inches(3.95), Inches(11.6), Inches(0.5),
    "AI / ML-driven market analysis  |  Competitor intelligence  |  Automated risk scoring",
    size=17, color=TEAL)
txt(s, Inches(0.85), Inches(5.0), Inches(11.6), Inches(0.45),
    "Presented by  -  The Startup Risk Analyzer Team", size=16, color=WHITE)
txt(s, Inches(0.85), Inches(5.55), Inches(11.6), Inches(0.4),
    "Django 5  |  Scikit-learn  |  PostgreSQL  |  Bootstrap", size=14, color=RGBColor(0x8F, 0xA3, 0xBA))
txt(s, Inches(0.85), Inches(6.75), Inches(11.6), Inches(0.4),
    "Infosys Springboard Project  -  2026", size=13, color=RGBColor(0x8F, 0xA3, 0xBA))

# =========================================================
# SLIDE 2 : AGENDA
# =========================================================
s = add_slide()
header(s, "Agenda", num="02")
agenda = [
    ("Problem Statement", "Why startups fail - and the gap in existing tools"),
    ("Our Solution", "An intelligent platform for startup risk analysis"),
    ("Core Features", "Dashboard, ML predictions, risk engine, recommendations"),
    ("System Architecture", "How the components connect together"),
    ("ML Models & Pipeline", "Data generation, training, and prediction flow"),
    ("Risk Assessment Engine", "How risk scores & recommendations are computed"),
    ("Technology Stack", "Frameworks, libraries, and database used"),
    ("Application Pages", "End-to-end user journey"),
    ("Future Scope", "What can be built next"),
]
y = Inches(1.5)
for i, (t, d) in enumerate(agenda):
    rect(s, Inches(0.7), y, Inches(0.55), Inches(0.55), TEAL if i % 2 == 0 else NAVY)
    txt(s, Inches(0.7), y + Inches(0.08), Inches(0.55), Inches(0.4), f"{i+1:02d}",
        size=18, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    txt(s, Inches(1.5), y + Inches(0.02), Inches(4.3), Inches(0.5), t, size=17, color=NAVY, bold=True)
    txt(s, Inches(6.0), y + Inches(0.08), Inches(6.7), Inches(0.5), d, size=13, color=GREY)
    y += Inches(0.62)

# =========================================================
# SLIDE 3 : PROBLEM STATEMENT
# =========================================================
s = add_slide()
header(s, "Problem Statement", num="03")
txt(s, Inches(0.7), Inches(1.5), Inches(12), Inches(0.9),
    "Startups fail for predictable reasons - yet founders make decisions without data.",
    size=20, color=NAVY, bold=True)
problems = [
    ("Market blind spots", "No structured way to size TAM / SAM / SOM or validate demand before building."),
    ("Competitor unknowns", "Rival funding, market share and positioning are scattered and hard to compare."),
    ("Subjective risk calls", "Risk is judged on gut feel; no repeatable, data-driven scoring exists."),
    ("Slow to act", "Recommendations come too late, after capital has already been spent."),
]
x0, y0 = Inches(0.7), Inches(2.5)
cw, ch = Inches(5.85), Inches(1.7)
for i, (t, d) in enumerate(problems):
    col = i % 2
    row = i // 2
    x = x0 + col * Inches(6.15)
    y = y0 + row * Inches(1.95)
    card(s, x, y, cw, ch, t, d, bar=ORANGE if i % 2 == 0 else ACCENT)
txt(s, Inches(0.7), Inches(6.35), Inches(12), Inches(0.5),
    "Result:  ~90% of startups fail, and poor market/product decisions are among the top causes.",
    size=15, color=GREY)

# =========================================================
# SLIDE 4 : PROPOSED SOLUTION
# =========================================================
s = add_slide()
header(s, "Proposed Solution", num="04")
txt(s, Inches(0.7), Inches(1.45), Inches(12), Inches(0.9),
    "An end-to-end platform that turns a founder's project idea into data-driven intelligence.",
    size=20, color=NAVY, bold=True)
steps = [
    ("1. Input", "Founder enters project details: industry, business model, target market, budget & description."),
    ("2. Predict", "ML models predict market size (TAM/SAM/SOM), growth rate and the competitive landscape."),
    ("3. Score", "A rule-based risk engine computes market, financial, competitive & operational risk scores."),
    ("4. Act", "Prioritized recommendations guide the founder on what to fix and how."),
]
x = Inches(0.7)
for i, (t, d) in enumerate(steps):
    sp = rect(s, x, Inches(2.55), Inches(2.95), Inches(2.6), LIGHT)
    rect(s, x, Inches(2.55), Inches(2.95), Inches(0.12), TEAL)
    circ = slide_shapes = s.shapes.add_shape(MSO_SHAPE.OVAL, x + Inches(1.15), Inches(2.85), Inches(0.65), Inches(0.65))
    circ.fill.solid(); circ.fill.fore_color.rgb = TEAL; circ.line.fill.background(); circ.shadow.inherit = False
    tf = circ.text_frame
    tf.margin_left = tf.margin_right = 0; tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = str(i + 1); r.font.size = Pt(22); r.font.bold = True; r.font.color.rgb = WHITE; r.font.name = FONT
    txt(s, x + Inches(0.2), Inches(3.65), Inches(2.55), Inches(0.45), t, size=16, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
    txt(s, x + Inches(0.22), Inches(4.15), Inches(2.5), Inches(1.0), d, size=12, color=GREY, align=PP_ALIGN.CENTER)
    if i < 3:
        shape_arrow(s, x + Inches(2.95), Inches(3.6), Inches(0.32), Inches(0.5), NAVY)
    x += Inches(3.1)

# =========================================================
# SLIDE 5 : CORE FEATURES
# =========================================================
s = add_slide()
header(s, "Core Features", num="05")
features = [
    ("Interactive Dashboard", "Portfolio view of all projects with total budget, count and risk summaries."),
    ("Live Market Intelligence", "Real-time industry data pulled from Wikipedia & World Bank APIs when online."),
    ("ML Market Predictions", "Gradient Boosting models estimate TAM, SAM, SOM and growth from project inputs."),
    ("Competitor Intelligence", "Auto-generated competitor lists with market share, funding, and positioning."),
    ("Risk Assessment Engine", "0-100 scores across market, financial, competitive & operational dimensions."),
    ("Actionable Recommendations", "Prioritized (High/Medium/Low) suggestions per risk category with industry-specific advice."),
    ("Multi-currency Support", "9 currencies with smart formatting for budgets and market values."),
    ("Project Management", "Create, edit, regenerate, recalculate and delete projects with session-based flow."),
]
x0, y0 = Inches(0.7), Inches(1.55)
cw, ch = Inches(5.85), Inches(1.28)
for i, (t, d) in enumerate(features):
    col = i % 2
    row = i // 2
    x = x0 + col * Inches(6.15)
    y = y0 + row * Inches(1.45)
    card(s, x, y, cw, ch, t, d, bar=TEAL if i % 2 == 0 else ACCENT, tsize=14, bsize=11.5)

# =========================================================
# SLIDE 6 : SYSTEM ARCHITECTURE
# =========================================================
s = add_slide()
header(s, "System Architecture", num="06")
layers = [
    ("Presentation Layer", "Django Templates + Bootstrap", "dashboard, project-input, risk-assessment, recommendations pages", TEAL),
    ("Application Layer", "Django Views & URL Routing", "forms validation, session flow, messages, CRUD operations", NAVY),
    ("ML / Intelligence Layer", "Scikit-learn Pipelines", "market & competitor models, real-time API integration, trend generation", ORANGE),
    ("Data Layer", "PostgreSQL + JSONField", "Project, MarketAnalysis, Competitor, RiskAssessment models", ACCENT),
]
y = Inches(1.5)
for i, (t, sub, d, color) in enumerate(layers):
    rect(s, Inches(0.7), y, Inches(11.9), Inches(1.15), LIGHT)
    rect(s, Inches(0.7), y, Inches(0.14), Inches(1.15), color)
    badge(s, Inches(1.05), y + Inches(0.12), t, fill=color, size=14)
    txt(s, Inches(1.05), y + Inches(0.62), Inches(4.3), Inches(0.4), sub, size=14, color=DARK, bold=True)
    txt(s, Inches(5.3), y + Inches(0.30), Inches(7.1), Inches(0.7), d, size=13, color=GREY)
    if i < 3:
        shape_arrow(s, Inches(6.3), y + Inches(1.18), Inches(0.4), Inches(0.26), TEAL)
    y += Inches(1.32)

# =========================================================
# SLIDE 7 : ML MODELS & PIPELINE
# =========================================================
s = add_slide()
header(s, "ML Models & Prediction Pipeline", num="07")
txt(s, Inches(0.7), Inches(1.45), Inches(12), Inches(0.5),
    "Synthetic data  ->  Train Gradient Boosting models  ->  Predict on live project input",
    size=17, color=NAVY, bold=True)
colw = Inches(3.85)
txt(s, Inches(0.7), Inches(2.15), colw, Inches(0.4), "Data Generation", size=16, color=TEAL, bold=True)
marker_bullets(s, Inches(0.7), Inches(2.55), colw, Inches(2.0), [
    "2000 synthetic records across 20 industries & 17 business models",
    "Industry-specific TAM ranges, SAM/SOM ratios, growth & funding distributions",
    "Dirichlet-distributed market shares & competitor profiles",
    "Exported to training_data.csv for model training",
], size=12, gap=6)
txt(s, Inches(4.85), Inches(2.15), colw, Inches(0.4), "Market Models", size=16, color=TEAL, bold=True)
marker_bullets(s, Inches(4.85), Inches(2.55), colw, Inches(2.0), [
    "GradientBoostingRegressor pipelines (n_estimators=200)",
    "Predict TAM, SAM, SOM & annual growth rate",
    "OneHotEncoder + StandardScaler preprocessing",
    "R² / MAE evaluation on a 20% test split",
], size=12, gap=6)
txt(s, Inches(9.0), Inches(2.15), colw, Inches(0.4), "Competitor Models", size=16, color=TEAL, bold=True)
marker_bullets(s, Inches(9.0), Inches(2.55), colw, Inches(2.0), [
    "Predict competitor count, average funding, leader & challenger counts",
    "Realistic competitor profiles with market share & positioning",
    "Fallback heuristics when models are unavailable",
    "joblib-serialized for fast reload at runtime",
], size=12, gap=6)
# pipeline strip
y = Inches(5.0)
chip(s, Inches(0.7), y, "Project Input")
shape_arrow(s, Inches(2.15), y + Inches(0.12), Inches(0.35), Inches(0.28), GREY)
chip(s, Inches(2.75), y, "Live APIs?", NAVY)
shape_arrow(s, Inches(4.35), y + Inches(0.12), Inches(0.35), Inches(0.28), GREY)
chip(s, Inches(4.95), y, "ML Models", ORANGE)
shape_arrow(s, Inches(6.45), y + Inches(0.12), Inches(0.35), Inches(0.28), GREY)
chip(s, Inches(7.05), y, "Trend Series", TEAL)
shape_arrow(s, Inches(8.65), y + Inches(0.12), Inches(0.35), Inches(0.28), GREY)
chip(s, Inches(9.25), y, "Risk Engine", NAVY)
txt(s, Inches(0.7), y + Inches(0.62), Inches(12), Inches(0.5),
    "Online mode: Wikipedia + World Bank APIs enrich predictions with live industry & macro data; offline mode uses the trained models.",
    size=12, color=GREY)

# =========================================================
# SLIDE 8 : RISK ASSESSMENT ENGINE
# =========================================================
s = add_slide()
header(s, "Risk Assessment Engine", num="08")
dims = [
    ("Market Risk", "SOM/SAM ratio, growth rate, TAM size, SAM/TAM ratio"),
    ("Financial Risk", "Budget levels, budget-to-competitor-funding ratio, funding share"),
    ("Competitive Risk", "Leader/challenger count, market concentration, competitor funding"),
    ("Operational Risk", "Description depth, target-market clarity, industry & model risk weights"),
]
x0, y0 = Inches(0.7), Inches(1.55)
cw, ch = Inches(5.85), Inches(1.32)
for i, (t, d) in enumerate(dims):
    col = i % 2
    row = i // 2
    x = x0 + col * Inches(6.15)
    y = y0 + row * Inches(1.5)
    card(s, x, y, cw, ch, t, d, bar=ORANGE if i % 2 == 0 else TEAL, tsize=15, bsize=11.5)
rect(s, Inches(0.7), Inches(4.65), Inches(11.9), Inches(1.5), LIGHT)
rect(s, Inches(0.7), Inches(4.65), Inches(0.14), Inches(1.5), NAVY)
txt(s, Inches(1.05), Inches(4.8), Inches(11.3), Inches(0.4),
    "Overall Score & Risk Level", size=16, color=NAVY, bold=True)
levels = ["Low  (0-25)", "Medium  (25-50)", "High  (50-75)", "Critical  (75-100)"]
cols = [RGBColor(0x2E, 0xA0, 0x69), RGBColor(0xE7, 0x9C, 0x1B), RGBColor(0xE7, 0x6F, 0x51), RGBColor(0xC0, 0x39, 0x2B)]
x = Inches(1.1)
for lv, cc in zip(levels, cols):
    badge(s, x, Inches(5.3), lv, fill=cc, size=13)
    x += Inches(2.9)
txt(s, Inches(0.7), Inches(6.35), Inches(12), Inches(0.5),
    "Recommendations auto-generate per risk dimension with High/Medium/Low priority + industry-specific advice (AI, FinTech, HealthTech).",
    size=13, color=GREY)

# =========================================================
# SLIDE 9 : TECHNOLOGY STACK
# =========================================================
s = add_slide()
header(s, "Technology Stack", num="09")
stack = [
    ("Backend", ["Django 5.2", "Python 3.11", "DRF-style APIs (JSON)"], TEAL),
    ("Machine Learning", ["Scikit-learn", "Gradient Boosting", "joblib serialization"], ORANGE),
    ("Data", ["PostgreSQL", "Django ORM", "JSONField for trends"], NAVY),
    ("Frontend", ["Django Templates", "Bootstrap", "Chart.js visualizations"], ACCENT),
    ("External APIs", ["Wikipedia REST", "World Bank Open Data", "requests library"], RGBColor(0x8E, 0x44, 0xAD)),
    ("Tooling", ["Git & GitHub", "Management commands", "Synthetic data pipeline"], RGBColor(0x2E, 0xA0, 0x69)),
]
cw, ch = Inches(3.85), Inches(2.15)
for i, (t, items, color) in enumerate(stack):
    col = i % 3
    row = i // 3
    x = Inches(0.7) + col * Inches(4.15)
    y = Inches(1.55) + row * Inches(2.5)
    rect(s, x, y, cw, ch, LIGHT)
    rect(s, x, y, cw, Inches(0.5), color)
    txt(s, x + Inches(0.2), y + Inches(0.08), cw - Inches(0.4), Inches(0.4), t, size=16, color=WHITE, bold=True)
    marker_bullets(s, x + Inches(0.22), y + Inches(0.68), cw - Inches(0.45), ch - Inches(0.9), items, size=12.5, gap=5, mcolor=color)

# =========================================================
# SLIDE 10 : DATABASE MODELS
# =========================================================
s = add_slide()
header(s, "Data Models", num="10")
models = [
    ("Project", ["name, industry, business_model", "currency (9 options)", "target_market, budget, description", "timestamps"], TEAL),
    ("MarketAnalysis", ["OneToOne to Project", "tam, sam, som", "trend_data (JSON monthly)", "growth_rate"], ORANGE),
    ("Competitor", ["FK to Project", "market_share, position", "funding, founded_year", "strength, weakness, website"], NAVY),
    ("RiskAssessment", ["OneToOne to Project", "overall_score (0-100)", "4 dimension scores", "recommendations (JSON)"], ACCENT),
]
cw, ch = Inches(5.85), Inches(1.85)
for i, (t, items, color) in enumerate(models):
    col = i % 2
    row = i // 2
    x = Inches(0.7) + col * Inches(6.15)
    y = Inches(1.5) + row * Inches(2.15)
    rect(s, x, y, cw, ch, LIGHT)
    rect(s, x, y, cw, Inches(0.45), color)
    txt(s, x + Inches(0.2), y + Inches(0.06), cw - Inches(0.4), Inches(0.4), t, size=16, color=WHITE, bold=True)
    marker_bullets(s, x + Inches(0.22), y + Inches(0.6), cw - Inches(0.45), ch - Inches(0.8), items, size=12.5, gap=5, mcolor=color)
txt(s, Inches(0.7), Inches(5.9), Inches(12), Inches(0.8),
    "Relationships:  Project 1-1 MarketAnalysis   |   Project 1-N Competitors   |   Project 1-1 RiskAssessment",
    size=14, color=NAVY, bold=True)

# =========================================================
# SLIDE 11 : APPLICATION PAGES
# =========================================================
s = add_slide()
header(s, "Application Pages & User Journey", num="11")
pages = [
    ("Dashboard", "Lists all projects with total budget, count & risk status; quick navigation."),
    ("Project Input", "Form to create/edit projects; runs ML predictions & shows market + competitor results."),
    ("Risk Assessment", "Radar-style breakdown of 4 risk scores with overall level & per-dimension drivers."),
    ("Recommendations", "Prioritized action plan generated from risk scores with category tags."),
]
x0, y0 = Inches(0.7), Inches(1.6)
cw, ch = Inches(5.85), Inches(1.5)
for i, (t, d) in enumerate(pages):
    col = i % 2
    row = i // 2
    x = x0 + col * Inches(6.15)
    y = y0 + row * Inches(1.75)
    card(s, x, y, cw, ch, t, d, bar=TEAL if i % 2 == 0 else ORANGE, tsize=15, bsize=12)
# journey strip
y = Inches(5.25)
step_labels = ["Create Project", "ML Predicts Market & Competitors", "Risk Engine Scores", "Recommendations", "Regenerate / Recalculate"]
x = Inches(0.7)
for i, st in enumerate(step_labels):
    chip(s, x, y, st, fill=NAVY, size=11)
    x += Inches(0.45 + 0.12 * len(st)) + Inches(0.15)
    if i < 4:
        shape_arrow(s, x - Inches(0.18), y + Inches(0.12), Inches(0.2), Inches(0.26), GREY)
txt(s, Inches(0.7), y + Inches(0.75), Inches(12), Inches(0.5),
    "Session-based flow remembers the current project across pages; one-click regeneration refreshes predictions with live web data.",
    size=12.5, color=GREY)

# =========================================================
# SLIDE 12 : KEY METRICS / HIGHLIGHTS
# =========================================================
s = add_slide()
header(s, "Highlights & Impact", num="12")
kpis = [
    ("20", "industries covered"),
    ("17", "business models supported"),
    ("8", "ML models deployed"),
    ("2000", "synthetic training records"),
    ("4", "risk dimensions scored"),
    ("9", "currencies supported"),
]
x0, y0 = Inches(0.7), Inches(1.7)
for i, (num, lab) in enumerate(kpis):
    col = i % 3
    row = i // 3
    x = x0 + col * Inches(4.15)
    y = y0 + row * Inches(1.9)
    rect(s, x, y, Inches(3.85), Inches(1.55), LIGHT)
    rect(s, x, y, Inches(3.85), Inches(0.1), TEAL)
    txt(s, x, y + Inches(0.2), Inches(3.85), Inches(0.8), num, size=40, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
    txt(s, x, y + Inches(1.0), Inches(3.85), Inches(0.4), lab, size=14, color=GREY, align=PP_ALIGN.CENTER)
txt(s, Inches(0.7), Inches(5.6), Inches(12), Inches(0.5),
    "One data-driven flow:  input  ->  ML insight  ->  risk score  ->  prioritized action plan.",
    size=16, color=NAVY, bold=True)
txt(s, Inches(0.7), Inches(6.2), Inches(12), Inches(0.6),
    "Built to answer three questions founders face daily:  Is the market real?  Who is the competition?  Where should we focus?",
    size=14, color=GREY)

# =========================================================
# SLIDE 13 : FUTURE SCOPE
# =========================================================
s = add_slide()
header(s, "Future Scope", num="13")
future = [
    ("Financial Forecasting", "Add revenue projections, burn-rate runway & break-even modelling."),
    ("Real Competitor Feeds", "Integrate Crunchbase / news APIs for actual competitor intelligence."),
    ("Explainable AI", "SHAP / LIME feature attributions to explain every risk score."),
    ("Authentication", "Multi-user accounts with role-based project access & sharing."),
    ("Historical Tracking", "Score snapshots over time to visualize risk trends."),
    ("Deployment", "Containerize with Docker and deploy to the cloud with CI/CD."),
]
x0, y0 = Inches(0.7), Inches(1.55)
cw, ch = Inches(3.85), Inches(1.9)
for i, (t, d) in enumerate(future):
    col = i % 3
    row = i // 3
    x = x0 + col * Inches(4.15)
    y = y0 + row * Inches(2.25)
    card(s, x, y, cw, ch, t, d, bar=ORANGE if i % 2 == 0 else ACCENT, tsize=15, bsize=12)

# =========================================================
# SLIDE 14 : THANK YOU
# =========================================================
s = add_slide()
rect(s, 0, 0, SW, SH, NAVY)
rect(s, 0, Inches(4.6), SW, Inches(0.09), TEAL)
txt(s, Inches(0.85), Inches(2.4), Inches(11.6), Inches(1.0), "Thank You", size=54, color=WHITE, bold=True)
txt(s, Inches(0.85), Inches(3.45), Inches(11.6), Inches(0.6),
    "Smart Failure Detection  -  Data-driven decisions for every startup",
    size=22, color=TEAL)
txt(s, Inches(0.85), Inches(4.95), Inches(11.6), Inches(0.5),
    "Questions & discussion welcome", size=18, color=RGBColor(0xBF, 0xD3, 0xE6))

out = "Smart_Failure_Detection_Presentation.pptx"
prs.save(out)
print("Saved:", out, "| slides:", len(prs.slides._sldIdLst))
