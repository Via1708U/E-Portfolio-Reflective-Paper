#!/usr/bin/env python3
"""Build the Smoothing symposium deck (7 slides, 16:9, editable)."""
import os
from lxml import etree
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn, nsdecls
from pptx.oxml import parse_xml

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
OUT = "/Users/yuyangpeihua/Desktop/portfolio/Smoothing_Symposium_2026.pptx"

# ---------- palette ----------
BURGUNDY = RGBColor(0x64, 0x1B, 0x3B)
DUSTY = RGBColor(0xDC, 0x82, 0x99)
BLUSH = RGBColor(0xF4, 0xD2, 0xDA)
CREAM = RGBColor(0xFF, 0xFA, 0xF6)
PEACH = RGBColor(0xF8, 0xE5, 0xD8)
BROWN = RGBColor(0x80, 0x51, 0x3F)
INK = RGBColor(0x55, 0x3A, 0x34)
MUTED = RGBColor(0x8E, 0x70, 0x69)
HAIR = RGBColor(0xDF, 0xC3, 0xC6)

SERIF = "Georgia"
BODY = "Arial"

SW, SH = 13.333, 7.5
ML, MR = 0.62, 12.713
CW = MR - ML

prs = Presentation()
prs.slide_width = Inches(SW)
prs.slide_height = Inches(SH)
BLANK = prs.slide_layouts[6]

BG = os.path.join(ASSETS, "bg-cream_16x9.png")


# ---------- primitives ----------
def set_bg(slide, image_path):
    image_part, rId = slide.part.get_or_add_image_part(image_path)
    xml = (
        '<p:bg %s><p:bgPr><a:blipFill rotWithShape="1">'
        '<a:blip r:embed="%s"/><a:stretch><a:fillRect/></a:stretch>'
        '</a:blipFill><a:effectLst/></p:bgPr></p:bg>' % (nsdecls("p", "a", "r"), rId)
    )
    bg = parse_xml(xml)
    slide._element.cSld.insert(0, bg)


def add_slide():
    s = prs.slides.add_slide(BLANK)
    set_bg(s, BG)
    return s


def line(slide, x1, y1, x2, y2, color=HAIR, width=0.75, dash=None):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    if dash:
        c.line.dash_style = dash
    return c


def arrow(slide, x1, y1, x2, y2, color=DUSTY, width=1.25):
    c = line(slide, x1, y1, x2, y2, color, width)
    ln = c.line._get_or_add_ln()
    tail = etree.SubElement(ln, qn("a:tailEnd"))
    tail.set("type", "triangle")
    tail.set("w", "med")
    tail.set("len", "med")
    return c


def textbox(slide, x, y, w, h, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    return tf


def para(tf, runs, size=12, color=INK, font=BODY, bold=False, italic=False,
         align=PP_ALIGN.LEFT, space_before=0, space_after=0, line_spacing=1.18,
         first=False, tracking=None):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.space_before = Pt(space_before)
    p.space_after = Pt(space_after)
    p.line_spacing = line_spacing
    if isinstance(runs, str):
        runs = [(runs, {})]
    for text, over in runs:
        r = p.add_run()
        r.text = text
        f = r.font
        f.name = over.get("font", font)
        f.size = Pt(over.get("size", size))
        f.bold = over.get("bold", bold)
        f.italic = over.get("italic", italic)
        f.color.rgb = over.get("color", color)
        spc = over.get("tracking", tracking)
        if spc:
            r._r.get_or_add_rPr().set("spc", str(int(spc * 100)))
    return p


def track(text, size=9, color=DUSTY, spacing=1.6, font=BODY, bold=True, align=PP_ALIGN.LEFT):
    return [(text, {"size": size, "color": color, "tracking": spacing,
                    "font": font, "bold": bold})], align


def alpha_fill(shape, rgb, pct):
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb
    srgb = shape.fill._xPr.find(qn("a:solidFill")).find(qn("a:srgbClr"))
    a = etree.SubElement(srgb, qn("a:alpha"))
    a.set("val", str(int(pct * 1000)))


def shadow(shape, blur=16, dist=5, alpha=16):
    spPr = shape._element.spPr
    eff = etree.SubElement(spPr, qn("a:effectLst"))
    sh = etree.SubElement(eff, qn("a:outerShdw"))
    sh.set("blurRad", str(int(blur * 12700)))
    sh.set("dist", str(int(dist * 12700)))
    sh.set("dir", "5400000")
    sh.set("algn", "ctr")
    sh.set("rotWithShape", "0")
    c = etree.SubElement(sh, qn("a:srgbClr"))
    c.set("val", "7A4A55")
    a = etree.SubElement(c, qn("a:alpha"))
    a.set("val", str(int(alpha * 1000)))


def card(slide, x, y, w, h, fill=CREAM, pct=88, border=None, radius=0.055, sh=True):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.adjustments[0] = radius
    if fill is None:
        s.fill.background()
    else:
        alpha_fill(s, fill, pct)
    if border is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = border
        s.line.width = Pt(0.9)
    if sh:
        shadow(s)
    s.text_frame.word_wrap = True
    return s


def circle(slide, x, y, d, fill=None, border=None, pct=100):
    s = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    if fill is None:
        s.fill.background()
    else:
        alpha_fill(s, fill, pct)
    if border is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = border
        s.line.width = Pt(0.9)
    return s


def pic(slide, path, x, y, h=None, w=None):
    if h is not None:
        return slide.shapes.add_picture(path, Inches(x), Inches(y), height=Inches(h))
    return slide.shapes.add_picture(path, Inches(x), Inches(y), width=Inches(w))


def header(slide, num, label, title, subtitle=None, title_size=30, title_y=0.90,
           title_h=0.60, title_w=11.0, sub_y=1.50):
    line(slide, ML, 0.40, MR, 0.40, HAIR, 0.75)
    line(slide, 0.62, 0.585, 0.94, 0.585, DUSTY, 1.0)
    tf = textbox(slide, 1.04, 0.505, 7.4, 0.24)
    runs, al = track(f"{num} · {label}", 8.5, DUSTY, 1.9)
    para(tf, runs, align=al, first=True)
    tf = textbox(slide, 10.3, 0.505, MR - 10.3, 0.24)
    para(tf, f"{int(num):02d} — 07", size=8.5, color=MUTED, tracking=1.2, align=PP_ALIGN.RIGHT, first=True)
    tf = textbox(slide, ML, title_y, title_w, title_h)
    para(tf, [(title, {"size": title_size, "color": BURGUNDY, "font": SERIF, "bold": True})],
         tracking=1.2, line_spacing=1.0, first=True)
    if subtitle:
        tf = textbox(slide, ML, sub_y, 10.6, 0.34)
        para(tf, [(subtitle, {"size": 13, "color": BROWN})], tracking=0.2, first=True)


def footer(slide):
    line(slide, ML, 7.03, MR, 7.03, HAIR, 0.75)
    tf = textbox(slide, ML, 7.13, 9.0, 0.2)
    para(tf, "SMOOTHING · 2026 XJTLU STUDENT RESEARCH-LED LEARNING SYMPOSIUM",
         size=7.5, color=MUTED, tracking=1.4, first=True)
    tf = textbox(slide, 9.2, 7.13, MR - 9.2, 0.2)
    para(tf, "Track 02 · Social Responsibility", size=7.5, color=MUTED, tracking=0.8,
         align=PP_ALIGN.RIGHT, first=True)


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


PH_HOME = os.path.join(ASSETS, "phone-home_9x16.png")
PH_HRV = os.path.join(ASSETS, "phone-hrv_9x16.png")
PH_MAZE = os.path.join(ASSETS, "phone-maze_9x16.png")
PH_WORRY = os.path.join(ASSETS, "phone-worry_9x16.png")


# =====================================================================
# SLIDE 1 — PRODUCT OVERVIEW
# =====================================================================
s = add_slide()
header(s, 1, "PRODUCT", "Smoothing: Making Emotional\nSelf-Care Tangible", None,
       title_size=32, title_y=0.86, title_h=1.24)
tf = textbox(s, ML, 2.20, 6.7, 0.52)
para(tf, [("Literature-informed design and early user evaluation for student wellbeing",
           {"size": 12.5, "color": BROWN, "italic": True})], first=True)

tf = textbox(s, ML, 2.96, 6.55, 0.60)
para(tf, [("A WeChat Mini Program prototype that makes emotional self-care ",
           {"size": 12.5, "color": INK}),
          ("more tangible, interactive and approachable", {"size": 12.5, "color": BURGUNDY, "bold": True}),
          (" for young people.", {"size": 12.5, "color": INK})], first=True)

# four components, 2 x 2
comps = [
    ("01", "Physiological sensing", "Experimental camera-based pulse feedback."),
    ("02", "Interactive activities", "Four brief, embodied self-care activities."),
    ("03", "Virtual companionship", "Xiaoman, a calm virtual rabbit companion."),
    ("04", "Progress feedback", "Records that connect individual sessions."),
]
for i, (n, name, desc) in enumerate(comps):
    col, row = i % 2, i // 2
    x = 0.62 + col * 3.36
    y = 3.78 + row * 0.98
    tf = textbox(s, x, y, 0.34, 0.26)
    para(tf, [(n, {"size": 9.5, "color": DUSTY, "bold": True, "tracking": 1.0})], first=True)
    tf = textbox(s, x + 0.40, y - 0.02, 2.72, 0.30)
    para(tf, [(name, {"size": 12.5, "color": BURGUNDY, "font": SERIF, "bold": True})],
         tracking=0.4, first=True)
    tf = textbox(s, x + 0.40, y + 0.27, 2.72, 0.46)
    para(tf, [(desc, {"size": 9.5, "color": MUTED})], line_spacing=1.12, first=True)
    line(s, x, y + 0.84, x + 3.02, y + 0.84, HAIR, 0.6)

tf = textbox(s, ML, 5.94, 6.55, 0.56)
para(tf, [("DESIGN INTENTION   ", {"size": 7.8, "color": DUSTY, "bold": True, "tracking": 1.6}),
          ("Accessible, engaging and reflective digital experiences for everyday emotional self-care.",
           {"size": 10.5, "color": BROWN, "italic": True})], line_spacing=1.2, first=True)

# right: phones
line(s, 7.52, 1.30, 7.52, 6.45, HAIR, 0.75)
pic(s, PH_HOME, 8.02, 1.28, h=4.62)
pic(s, PH_HRV, 10.44, 2.10, h=3.80)
tf = textbox(s, 8.02, 6.06, 2.25, 0.22)
para(tf, "XIAOMAN · MINI PROGRAM HOME", size=7.5, color=MUTED, tracking=1.3, first=True)
tf = textbox(s, 10.44, 6.06, 2.20, 0.22)
para(tf, "CAMERA-BASED HRV", size=7.5, color=MUTED, tracking=1.3, first=True)
footer(s)
notes(s, "So this is Smoothing — a WeChat Mini Program prototype designed to make emotional "
         "self-care feel more tangible. Instead of another mood journal, we combine four things: "
         "experimental camera-based pulse feedback, four short interactive activities, a virtual "
         "rabbit called Xiaoman who accompanies you, and progress records that connect sessions "
         "over time. Our intention was simple: create something accessible, engaging and reflective "
         "enough to fit into everyday student life.")

# =====================================================================
# SLIDE 2 — FOUR KEY FEATURES
# =====================================================================
s = add_slide()
header(s, 2, "PRODUCT FEATURES", "Four Interactive Self-Care Components",
       "Different forms of interaction within one WeChat experience.", sub_y=1.49)

features = [
    ("01", "Maze Rabbit", "Turn and walk to navigate a maze.", "Movement-based interaction and feedback.", PH_MAZE, True),
    ("02", "Worry Toss", "Enter a worry, shake, then throw.", "Symbolic expression through physical interaction.", PH_WORRY, True),
    ("03", "Guided Breathing", "Follow timed visual breathing cues.", "Guided, structured and paced interaction.", None, False),
    ("04", "Stroop Challenge", "Respond to colour, ignore the word.", "Short, focused cognitive interaction.", None, False),
]
CW4, GAP4 = 2.86, 0.185
for i, (n, name, l1, l2, img, focus) in enumerate(features):
    x = 0.657 + i * (CW4 + GAP4)
    y, h = 2.10, 4.57
    if focus:
        card(s, x, y, CW4, h, BLUSH, 62, None)
    else:
        card(s, x, y, CW4, h, CREAM, 55, RGBColor(0xEC, 0xD5, 0xD5))
    if img:
        ph = pic(s, img, x + (CW4 - 1.573) / 2, y + 0.16, h=3.18)
    else:
        ph = card(s, x + (CW4 - 1.573) / 2, y + 0.16, 1.573, 3.18, None, 0, DUSTY, 0.03, False)
        ph.line.dash_style = 4  # dash
        ph.line.width = Pt(0.8)
        tf = ph.text_frame
        tf.margin_left = Inches(0.10)
        tf.margin_right = Inches(0.10)
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        para(tf, [("IMAGE\nPLACEHOLDER", {"size": 7.5, "color": DUSTY, "bold": True, "tracking": 1.2})],
             align=PP_ALIGN.CENTER, line_spacing=1.3, first=True)
        para(tf, [(f"[ INSERT REAL\nSCREENSHOT:\n{name.upper()} ]", {"size": 7, "color": MUTED})],
             align=PP_ALIGN.CENTER, space_before=4, line_spacing=1.3)
    tf = textbox(s, x + 0.22, y + 3.47, CW4 - 0.36, 0.26)
    para(tf, [(n + "   ", {"size": 8.5, "color": DUSTY, "bold": True, "tracking": 1.0}),
              (name, {"size": 14.5, "color": BURGUNDY, "font": SERIF, "bold": True})],
         tracking=0.3, first=True)
    tf = textbox(s, x + 0.22, y + 3.80, CW4 - 0.40, 0.52)
    para(tf, [(l1, {"size": 10, "color": INK})], line_spacing=1.12, first=True)
    para(tf, [(l2, {"size": 9, "color": MUTED})], line_spacing=1.10, space_before=2)
    if focus:
        tf = textbox(s, x + 0.22, y + 4.32, CW4 - 0.40, 0.18)
        para(tf, "PILOT FOCUS", size=7.2, color=BURGUNDY, tracking=1.7, first=True)
footer(s)
notes(s, "There are four self-care activities, each using a different form of interaction. In Maze "
         "Rabbit, you turn and walk to move through the maze, so your body drives the game. Worry "
         "Toss lets you type a worry, shake the phone to crumple it, and throw it away. Guided "
         "Breathing follows timed visual cues, and the Stroop Challenge asks you to respond to "
         "colour while ignoring the word. Maze Rabbit and Worry Toss are the focus of our pilot "
         "analysis.")

# =====================================================================
# SLIDE 3 — RESEARCH FOCUS
# =====================================================================
s = add_slide()
header(s, 3, "RESEARCH METHODOLOGY", "From Design Priorities to Research Questions",
       "Design decisions were appraised against the literature before evaluation.", sub_y=1.49)

rqs = [
    ("RQ1", "Design alignment",
     "How do the prototype's features address usability, personal relevance and information transparency?"),
    ("RQ2", "Early user experience",
     "What strengths and refinement needs emerge from early use?"),
]
for i, (tag, name, q) in enumerate(rqs):
    x = 0.62 + i * 6.19
    card(s, x, 2.10, 5.90, 1.40, CREAM, 72, RGBColor(0xEA, 0xD2, 0xD3))
    tf = textbox(s, x + 0.30, 2.26, 0.80, 0.40)
    para(tf, [(tag, {"size": 18, "color": DUSTY, "font": SERIF, "bold": True})], first=True)
    tf = textbox(s, x + 1.12, 2.24, 4.55, 0.24)
    para(tf, name.upper(), size=8, color=BROWN, tracking=1.7, first=True)
    tf = textbox(s, x + 1.12, 2.52, 4.55, 0.82)
    para(tf, [(q, {"size": 11.3, "color": INK})], line_spacing=1.22, first=True)

# connector label
line(s, 3.0, 3.78, 10.33, 3.78, HAIR, 0.75)
tf = textbox(s, 5.42, 3.63, 2.50, 0.24)
para(tf, "EVALUATED AGAINST", size=7.5, color=DUSTY, tracking=1.8, align=PP_ALIGN.CENTER, first=True)
for cx in (3.0, 10.33):
    circle(s, cx - 0.035, 3.745, 0.07, DUSTY, None)

prio = [
    ("01", "Usability", "Understandable controls and clear system responses."),
    ("02", "Personal relevance", "Activities and interactions that users can relate to."),
    ("03", "Information transparency", "Clear explanations of feedback, data use and limitations."),
]
for i, (n, name, desc) in enumerate(prio):
    x = 0.635 + i * 4.11
    card(s, x, 4.02, 3.84, 1.55, BLUSH if i == 1 else CREAM, 58 if i == 1 else 76,
         None if i == 1 else RGBColor(0xEC, 0xD6, 0xD4))
    tf = textbox(s, x + 0.26, 4.16, 0.60, 0.24)
    para(tf, n, size=9, color=DUSTY, tracking=1.3, first=True)
    tf = textbox(s, x + 0.26, 4.40, 3.30, 0.30)
    para(tf, [(name, {"size": 14, "color": BURGUNDY, "font": SERIF, "bold": True})], tracking=0.3, first=True)
    tf = textbox(s, x + 0.26, 4.76, 3.30, 0.62)
    para(tf, [(desc, {"size": 10, "color": INK})], line_spacing=1.18, first=True)

bar = card(s, 0.62, 5.92, 12.09, 0.74, CREAM, 65, RGBColor(0xEA, 0xD3, 0xD3))
tf = textbox(s, 0.92, 6.04, 11.55, 0.52)
para(tf, [("METHOD   ", {"size": 7.8, "color": DUSTY, "bold": True, "tracking": 1.6}),
          ("Literature–design appraisal — relevant literature and prototype features were mapped to the three design priorities.",
           {"size": 10.8, "color": INK})], first=True)
footer(s)
notes(s, "These features were not chosen at random. We started from three design priorities "
         "identified through a literature-informed appraisal: usability, personal relevance and "
         "information transparency. That led to two research questions. First, how do the features "
         "address those priorities? Second, what strengths and refinement needs emerge when people "
         "actually use the prototype?")

# =====================================================================
# SLIDE 4 — TWO PILOT EVALUATIONS
# =====================================================================
s = add_slide()
header(s, 4, "PILOT TEST DESIGN", "Two Early User Evaluations",
       "Two separate rounds of exploratory evaluation, with no participant overlap.", sub_y=1.49)

stages = [
    ("1", "08", "n = 8", "Stage 1 — Earlier maze evaluation",
     ["Undergraduate students.", "Convenience sampling.", "Exploratory feedback.",
      "Focus on Maze Rabbit interaction."], False),
    ("2", "16", "n = 16", "Stage 2 — Updated prototype evaluation",
     ["Undergraduate and postgraduate students.", "Participants aged 18–27.",
      "Convenience sampling.", "Researcher-assisted prototype experience."], True),
]
for i, (tag, big, n, title, bullets, updated) in enumerate(stages):
    x = 0.62 + i * 6.54
    card(s, x, 2.10, 5.55, 3.58, BLUSH if updated else CREAM, 55 if updated else 68,
         None if updated else RGBColor(0xEA, 0xD3, 0xD3))
    tf = textbox(s, x + 0.32, 2.24, 1.70, 1.10)
    para(tf, [(big, {"size": 60, "color": DUSTY if not updated else BURGUNDY,
                     "font": SERIF, "bold": True})], line_spacing=0.9, first=True)
    tf = textbox(s, x + 1.95, 2.34, 3.30, 0.22)
    para(tf, "EARLIER ROUND" if not updated else "UPDATED PROTOTYPE",
         size=7.5, color=DUSTY if not updated else BURGUNDY, tracking=1.5, first=True)
    tf = textbox(s, x + 1.95, 2.58, 3.35, 0.26)
    para(tf, n, size=12, color=BROWN, tracking=0.8, first=True)
    tf = textbox(s, x + 0.32, 3.38, 4.95, 0.32)
    para(tf, [(title, {"size": 13, "color": BURGUNDY, "font": SERIF, "bold": True})],
         tracking=0.3, first=True)
    tf = textbox(s, x + 0.32, 3.82, 4.85, 1.50)
    for j, b in enumerate(bullets):
        para(tf, [("—  ", {"size": 10.5, "color": DUSTY, "bold": True}), (b, {"size": 10.8, "color": INK})],
             line_spacing=1.18, space_before=0 if j == 0 else 4, first=(j == 0))

line(s, 6.28, 3.95, 6.92, 3.95, DUSTY, 1.1)
tri = s.shapes.add_shape(MSO_SHAPE.ISOSCELES_TRIANGLE, Inches(6.92), Inches(3.88), Inches(0.14), Inches(0.14))
tri.rotation = 90
alpha_fill(tri, DUSTY, 100)
tri.line.fill.background()
tf = textbox(s, 6.20, 3.60, 0.90, 0.20)
para(tf, "UPDATED", size=6.8, color=MUTED, tracking=1.2, align=PP_ALIGN.CENTER, first=True)

card(s, 0.62, 5.86, 12.09, 0.56, CREAM, 72, RGBColor(0xEA, 0xD3, 0xD3), 0.10, False)
tf = textbox(s, 0.90, 5.97, 11.5, 0.34)
para(tf, [("STAGE 2 EVALUATION FOCUS    ", {"size": 7.8, "color": DUSTY, "bold": True, "tracking": 1.5}),
          ("Maze Rabbit   ·   Worry Toss   ·   Overall Mini Program Experience",
           {"size": 11.5, "color": BURGUNDY, "font": SERIF, "bold": True})], first=True)
tf = textbox(s, 0.62, 6.56, 12.0, 0.24)
para(tf, "The two evaluation groups are separate, with no participant overlap. Stage 1 was an "
         "earlier exploratory round; Stage 2 evaluated the updated prototype.",
     size=9.5, color=MUTED, italic=True, first=True)
footer(s)
notes(s, "We ran two separate exploratory evaluations. The first was an earlier round with eight "
         "undergraduates, focused mainly on the Maze Rabbit interaction. The second evaluated the "
         "updated prototype with sixteen undergraduate and postgraduate students, aged eighteen to "
         "twenty-seven. Both used convenience sampling, and the second was researcher-assisted. The "
         "groups are completely separate — there is no participant overlap.")

# =====================================================================
# SLIDE 5 — PILOT TEST PROCEDURE
# =====================================================================
s = add_slide()
header(s, 5, "RESEARCH PROCEDURES", "How Did Participants Experience the Prototype?",
       "Stage 2 · researcher-assisted evaluation, following one fixed sequence.", sub_y=1.49)

steps = [
    ("01", "Introduction", "Introduce the Mini Program."),
    ("02", "Rule explanation", "The researcher explains the game instructions."),
    ("03", "Maze Rabbit", "Participants complete one full game round."),
    ("04", "Worry Toss", "Participants complete one full activity round."),
    ("05", "Other components", "Participants also experience the other available functions."),
    ("06", "Questionnaire", "Rating items and open-ended questions."),
    ("07", "Documentation", "Researcher observation and interaction notes."),
]
for i in range(6):
    y0 = 2.10 + i * 0.585 + 0.35
    line(s, 0.775, y0, 0.775, y0 + 0.22, RGBColor(0xE7, 0xCE, 0xD1), 1.0)
for i, (n, name, desc) in enumerate(steps):
    y = 2.10 + i * 0.585
    emph = name in ("Maze Rabbit", "Worry Toss")
    if emph:
        card(s, 0.98, y - 0.06, 6.48, 0.48, BLUSH, 70, None, 0.14, False)
    circle(s, 0.62, y + 0.03, 0.31, BURGUNDY if emph else CREAM, None if emph else RGBColor(0xD9, 0xBC, 0xBE))
    tf = textbox(s, 0.62, y + 0.085, 0.31, 0.18)
    para(tf, n, size=7, color=CREAM if emph else BURGUNDY, bold=True, align=PP_ALIGN.CENTER, first=True)
    tf = textbox(s, 1.14, y + 0.02, 6.30, 0.28)
    para(tf, [(name, {"size": 10.8, "color": BURGUNDY, "bold": True}),
              ("   " + desc, {"size": 9.8, "color": INK})], first=True)

tf = textbox(s, 0.62, 6.28, 6.75, 0.50)
para(tf, [("One complete round per activity, from beginning to completion.", {"size": 9.3, "color": MUTED, "italic": True})],
     first=True)
para(tf, [("Participants experienced all available components — not only the two focus activities.",
           {"size": 9.3, "color": MUTED, "italic": True})], space_before=2)

# right screenshots
pic(s, PH_MAZE, 7.98, 1.62, h=3.70)
pic(s, PH_WORRY, 10.18, 2.28, h=3.04)
tf = textbox(s, 7.98, 5.42, 2.05, 0.20)
para(tf, "MAZE RABBIT", size=7.5, color=MUTED, tracking=1.4, first=True)
tf = textbox(s, 10.18, 5.42, 2.05, 0.20)
para(tf, "WORRY TOSS", size=7.5, color=MUTED, tracking=1.4, first=True)

tf = textbox(s, 7.98, 6.02, 4.25, 0.60)
para(tf, "ANALYSIS FOCUS", size=7.8, color=DUSTY, tracking=1.6, first=True)
para(tf, [("Maze Rabbit  ·  Worry Toss  ·  Overall experience", {"size": 11, "color": BURGUNDY, "font": SERIF, "bold": True})],
     space_before=2)
footer(s)
notes(s, "In Stage Two, every participant followed the same sequence. We introduced the Mini Program "
         "and explained the rules, then each person completed one full round of Maze Rabbit and one "
         "full round of Worry Toss. They also tried the other components, filled in a questionnaire "
         "with rating items and open questions, and we documented the sessions through observation "
         "notes. The fixed order is a limitation, but it kept the experience consistent.")

# =====================================================================
# SLIDE 6 — EVALUATION MEASURES
# =====================================================================
s = add_slide()
header(s, 6, "PILOT TEST MEASURES", "What Did We Evaluate?",
       "Exploring interaction quality and the overall user experience.", sub_y=1.49)

areas = [
    ("01", "Ease of operation", "Understanding instructions and completing the activities."),
    ("02", "Movement feedback", "Perceived consistency between physical actions and game responses."),
    ("03", "Personal experience", "Interaction experience and perceived virtual companionship."),
    ("04", "Overall experience & information needs", "Overall impressions, suggestions and requested explanations."),
]
for i, (n, name, desc) in enumerate(areas):
    col, row = i % 2, i // 2
    x = 0.62 + col * 6.15
    y = 2.08 + row * 1.70
    card(s, x, y, 5.90, 1.52, BLUSH if i in (1, 2) else CREAM, 46 if i in (1, 2) else 71,
         None if i in (1, 2) else RGBColor(0xEC, 0xD6, 0xD4))
    tf = textbox(s, x + 0.30, y + 0.24, 0.55, 0.30)
    para(tf, n, size=9.5, color=DUSTY, tracking=1.4, first=True)
    tf = textbox(s, x + 0.86, y + 0.20, 4.75, 0.28)
    para(tf, [(name, {"size": 13.5, "color": BURGUNDY, "font": SERIF, "bold": True})],
         tracking=0.3, first=True)
    tf = textbox(s, x + 0.86, y + 0.58, 4.70, 0.66)
    para(tf, [(desc, {"size": 10.2, "color": INK})], line_spacing=1.18, first=True)

tf = textbox(s, 0.62, 5.58, 4.0, 0.22)
para(tf, "DATA SOURCES", size=7.8, color=DUSTY, tracking=1.7, first=True)
sources = ["Questionnaire rating items", "Open-ended responses", "Interaction records", "Researcher observation notes"]
xs = [0.62, 3.70, 6.78, 9.70]
ws = [3.00, 3.00, 2.85, 3.05]
for x, w, src in zip(xs, ws, sources):
    tf = textbox(s, x, 5.80, w, 0.44)
    para(tf, [(src, {"size": 10, "color": BURGUNDY, "bold": True})], first=True)
line(s, 0.62, 5.76, 12.71, 5.76, HAIR, 0.6)
tf = textbox(s, 0.62, 6.42, 12.0, 0.34)
para(tf, "Exploratory, self-developed evaluation dimensions — not validated psychometric scales. "
         "No questionnaire scales or measurement scores are claimed.",
     size=9.3, color=MUTED, italic=True, first=True)
footer(s)
notes(s, "We looked at four exploratory areas: ease of operation, movement feedback, personal "
         "experience and companionship, and overall experience with information needs. Evidence came "
         "from four sources — questionnaire ratings, open-ended responses, interaction records and our "
         "observation notes. These are self-developed exploratory dimensions, not validated "
         "psychometric scales.")

# =====================================================================
# SLIDE 7 — ANALYSIS AND RESEARCH BOUNDARIES
# =====================================================================
s = add_slide()
header(s, 7, "ANALYSIS AND LIMITATIONS", "What Can This Pilot Tell Us?",
       "Exploratory user-experience evidence, reported stage by stage.", sub_y=1.49)

card(s, 0.62, 2.08, 5.90, 3.30, BLUSH, 62, None)
card(s, 6.81, 2.08, 5.90, 3.30, PEACH, 62, None)
tf = textbox(s, 0.94, 2.26, 5.30, 0.26)
para(tf, "WHAT WE CAN EXPLORE", size=7.8, color=BURGUNDY, tracking=1.7, first=True)
tf = textbox(s, 0.94, 2.54, 5.30, 0.32)
para(tf, [("Perceived experience, in this sample", {"size": 13, "color": BURGUNDY, "font": SERIF, "bold": True})],
     tracking=0.2, first=True)
can = ["Perceived usability", "Movement feedback", "Worry Toss experience",
       "Virtual companionship", "Overall Mini Program experience", "Suggestions and information needs"]
tf = textbox(s, 0.94, 3.02, 5.30, 2.20)
for j, b in enumerate(can):
    para(tf, [("—  ", {"size": 10.5, "color": DUSTY, "bold": True}), (b, {"size": 11, "color": INK})],
         line_spacing=1.15, space_before=0 if j == 0 else 5, first=(j == 0))

tf = textbox(s, 7.13, 2.26, 5.30, 0.26)
para(tf, "WHAT REMAINS UNVERIFIED", size=7.8, color=BROWN, tracking=1.7, first=True)
tf = textbox(s, 7.13, 2.54, 5.30, 0.32)
para(tf, [("Outside the scope of this pilot", {"size": 13, "color": BROWN, "font": SERIF, "bold": True})],
     tracking=0.2, first=True)
cannot = ["Clinical effectiveness", "Pulse-derived validity against ECG", "Actual stress reduction",
          "Long-term engagement", "Generalisability"]
tf = textbox(s, 7.13, 3.02, 5.30, 2.20)
for j, b in enumerate(cannot):
    para(tf, [("—  ", {"size": 10.5, "color": RGBColor(0xC0, 0x8E, 0x76), "bold": True}),
              (b, {"size": 11, "color": INK})],
         line_spacing=1.15, space_before=0 if j == 0 else 5, first=(j == 0))

card(s, 0.62, 5.54, 12.09, 0.62, CREAM, 64, RGBColor(0xEA, 0xD3, 0xD3), 0.10, False)
tf = textbox(s, 0.90, 5.66, 11.55, 0.40)
para(tf, [("ANALYSIS APPROACH   ", {"size": 7.8, "color": DUSTY, "bold": True, "tracking": 1.5}),
          ("Descriptive summaries of questionnaire ratings, open-ended responses and observation notes; the two stages are reported separately.",
           {"size": 10.6, "color": INK})], first=True)

bar = card(s, 0.62, 6.30, 12.09, 0.58, BURGUNDY, 100, None, 0.10, True)
tf = textbox(s, 0.92, 6.39, 11.5, 0.42)
para(tf, [("TAKEAWAY   ", {"size": 7.8, "color": BLUSH, "bold": True, "tracking": 1.6}),
          ("Exploratory user-experience evidence to guide design refinement — not evidence of clinical effectiveness.",
           {"size": 11, "color": CREAM, "font": SERIF, "bold": True})], first=True)
footer(s)
notes(s, "So what can this pilot tell us? It can tell us about perceived usability, movement feedback, "
         "the Worry Toss experience, companionship and what information users want. It cannot tell us "
         "about clinical effectiveness, whether pulse estimates match ECG, actual stress reduction, "
         "long-term engagement or generalisability. We report the two stages separately, and we treat "
         "this as user-experience evidence to guide design refinement — not proof of clinical benefit. "
         "Thank you — I'll hand over to my teammate for results and feasibility.")

prs.save(OUT)
print("saved", OUT)
