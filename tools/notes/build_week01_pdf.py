# Builds the printable Week 1 revision notes (A4 PDF).
# Run from the repo root:  python3 -I tools/notes/build_week01_pdf.py
# Output: semester-1/week-01-ai-introduction/Week01_AI_Introduction_Revision.pdf

import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table,
                                TableStyle, PageBreak, KeepTogether, Flowable, CondPageBreak)
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon, Circle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "semester-1", "week-01-ai-introduction", "Week01_AI_Introduction_Revision.pdf")

# ---------------------------------------------------------------- fonts
LIB = "/usr/share/fonts/truetype/liberation/"
DJV = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("Body", LIB + "LiberationSans-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Body-B", LIB + "LiberationSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Body-I", LIB + "LiberationSans-Italic.ttf"))
pdfmetrics.registerFont(TTFont("Body-BI", LIB + "LiberationSans-BoldItalic.ttf"))
pdfmetrics.registerFont(TTFont("Sym", DJV + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("Sym-B", DJV + "DejaVuSans-Bold.ttf"))
addMapping("Body", 0, 0, "Body"); addMapping("Body", 1, 0, "Body-B")
addMapping("Body", 0, 1, "Body-I"); addMapping("Body", 1, 1, "Body-BI")

def sym(c, bold=False):
    return f'<font name="{"Sym-B" if bold else "Sym"}">{c}</font>'
TICK, CROSS, STAR, BOX, IMPL = sym("✓"), sym("✗"), sym("★"), sym("☐"), sym("⇒")

# ---------------------------------------------------------------- palette (light fills print well, dark text stays legible in greyscale)
NAVY = HexColor("#1F3A5F"); TEAL = HexColor("#1B7F79"); AMBER = HexColor("#B7791F")
RED = HexColor("#B03A2E"); PURPLE = HexColor("#6B46C1"); ORANGE = HexColor("#C05621")
GREY = HexColor("#5A6270"); PINK = HexColor("#B83280"); LIGHT = HexColor("#EEF3F8"); RULE = HexColor("#C9D3DF")
EASY = HexColor("#E2F3DF"); HARD = HexColor("#FDE3CF"); DEBATE = HexColor("#FFF3B8")
KIND = {
    "def":    (NAVY,   HexColor("#EAF1FB"), "DEFINITION"),
    "lect":   (RED,    HexColor("#FCEDEB"), "LECTURER'S EMPHASIS"),
    "tip":    (AMBER,  HexColor("#FFF5DD"), "TIP"),
    "warn":   (ORANGE, HexColor("#FDEBDD"), "WATCH OUT: ERROR IN THE SLIDES"),
    "beyond": (PURPLE, HexColor("#F2EDFB"), "BEYOND THE SLIDES"),
    "deeper": (PINK, HexColor("#FCE8F3"), "GO DEEPER: THE LOGIC BEHIND IT"),
    "exam":   (TEAL,   HexColor("#E6F4F2"), "EXAM FOCUS"),
}

W = A4[0] - 32 * mm   # frame width

# ---------------------------------------------------------------- styles
def st(name, **kw):
    base = dict(fontName="Body", bulletFontName="Body", fontSize=9.6, leading=13.2, textColor=colors.black, spaceAfter=4)
    base.update(kw); return ParagraphStyle(name, **base)
BODY = st("body")
SMALL = st("small", fontSize=8.4, leading=11)
TINY = st("tiny", fontSize=7.6, leading=9.6, textColor=GREY)
H2 = st("h2", fontName="Body-B", fontSize=12, leading=15, textColor=TEAL, spaceBefore=8, spaceAfter=4)
H3 = st("h3", fontName="Body-B", fontSize=10.2, leading=13, textColor=NAVY, spaceBefore=4, spaceAfter=2)
BUL = st("bul", leftIndent=12, bulletIndent=2, spaceAfter=2)
CELL = st("cell", fontSize=8.6, leading=11, spaceAfter=0)
CELLB = st("cellb", fontName="Body-B", fontSize=8.6, leading=11, spaceAfter=0)
CELLC = st("cellc", fontSize=8.2, leading=10, spaceAfter=0, alignment=TA_CENTER)
HEAD = st("head", fontName="Body-B", fontSize=8.6, leading=11, textColor=colors.white, spaceAfter=0)
CAP = st("cap", fontName="Body-I", fontSize=8, leading=10, textColor=GREY, alignment=TA_CENTER, spaceBefore=2, spaceAfter=8)

def P(t, s=BODY): return Paragraph(t, s)
def bullets(items, s=BUL):
    return [Paragraph(t, s, bulletText="•") for t in items]

def box(kind, title, content):
    accent, fill, label = KIND[kind]
    flow = [Paragraph(f'<font name="Body-B" color="{accent.hexval()}" size="8">{label}</font>'
                      + (f'<font name="Body-B" size="10">  {title}</font>' if title else ""), st("bt", spaceAfter=3))]
    for c in (content if isinstance(content, list) else [content]):
        flow.append(Paragraph(c, BODY) if isinstance(c, str) else c)
    t = Table([[flow]], colWidths=[W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), fill), ("LINEBEFORE", (0, 0), (0, -1), 4, accent),
                           ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    return KeepTogether([t, Spacer(1, 7)])

def table(rows, widths, head_color=NAVY, zebra=True, extra=None, head=True):
    data = [[c if not isinstance(c, str) else Paragraph(c, HEAD if (head and i == 0) else CELL) for c in r]
            for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1 if head else 0)
    style = [("GRID", (0, 0), (-1, -1), 0.5, RULE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
             ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if head: style.append(("BACKGROUND", (0, 0), (-1, 0), head_color))
    if zebra:
        for i in range(1 if head else 0, len(rows)):
            if i % 2 == 0: style.append(("BACKGROUND", (0, i), (-1, i), HexColor("#F6F8FB")))
    t.setStyle(TableStyle(style + (extra or [])))
    return t

class Section(Flowable):
    def __init__(self, num, title, sub=""):
        super().__init__(); self.num, self.title, self.sub = num, title, sub
    def wrap(self, aw, ah): self.w = aw; return aw, 30
    def draw(self):
        c = self.canv
        c.setFillColor(LIGHT); c.roundRect(0, 2, self.w, 26, 4, stroke=0, fill=1)
        c.setFillColor(NAVY); c.roundRect(0, 2, 30, 26, 4, stroke=0, fill=1)
        c.setFillColor(colors.white); c.setFont("Body-B", 14); c.drawCentredString(15, 10, str(self.num))
        c.setFillColor(NAVY); c.setFont("Body-B", 14.5); c.drawString(40, 10, self.title)
        if self.sub:
            c.setFillColor(GREY); c.setFont("Body-I", 8.5); c.drawRightString(self.w - 8, 11, self.sub)

def section(num, title, sub=""):
    return [CondPageBreak(230), Spacer(1, 4), Section(num, title, sub), Spacer(1, 6)]

# ---------------------------------------------------------------- drawing helpers
def arrow(d, x1, y1, x2, y2, col=GREY, w=1.4, head=6):
    d.add(Line(x1, y1, x2, y2, strokeColor=col, strokeWidth=w))
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - head * math.cos(a - 0.4), y2 - head * math.sin(a - 0.4))
    p2 = (x2 - head * math.cos(a + 0.4), y2 - head * math.sin(a + 0.4))
    d.add(Polygon([x2, y2, p1[0], p1[1], p2[0], p2[1]], fillColor=col, strokeColor=col, strokeWidth=0.5))

def rbox(d, x, y, w, h, fill, stroke, lines, size=8.5, bold_first=True, col=colors.black, r=5):
    d.add(Rect(x, y, w, h, rx=r, ry=r, fillColor=fill, strokeColor=stroke, strokeWidth=1.1))
    n = len(lines); lh = size + 2.6
    top = y + h / 2 + (n - 1) * lh / 2 - size / 3
    for i, t in enumerate(lines):
        f = "Body-B" if (bold_first and i == 0) else "Body"
        d.add(String(x + w / 2, top - i * lh, t, fontName=f, fontSize=size, fillColor=col, textAnchor="middle"))

def aima_grid():
    d = Drawing(W, 176)
    lx, top, cw, ch, hh = 78, 162, (W - 86) / 2, 62, 22
    hum, rat = HexColor("#EFE8FA"), HexColor("#E3F2EF")
    d.add(String(lx + cw / 2, top, "HUMANLY  (human-like)", fontName="Body-B", fontSize=9.5, fillColor=PURPLE, textAnchor="middle"))
    d.add(String(lx + cw + 8 + cw / 2, top, "RATIONALLY  (optimal / ideal)", fontName="Body-B", fontSize=9.5, fillColor=TEAL, textAnchor="middle"))
    rows = [("THINKING", [("Cognitive modelling", "Model how humans actually think:", "cognitive science, psychology"),
                          ("Laws of thought", "Reason correctly with logic", "(Aristotle's syllogisms)")]),
            ("ACTING", [("Turing test", "Behave so that a judge cannot tell", "the machine from a person"),
                        ("Rational agent  ★", "Do the right thing: act to get the", "best (expected) outcome")])]
    for r, (lab, cells) in enumerate(rows):
        y = 88 - r * (ch + 8)
        d.add(String(lx - 8, y + ch / 2 - 3, lab, fontName="Body-B", fontSize=9.5, fillColor=NAVY, textAnchor="end"))
        for c_, txt in enumerate(cells):
            x = lx + c_ * (cw + 8)
            stroke = TEAL if (r == 1 and c_ == 1) else RULE
            rbox(d, x, y, cw, ch, hum if c_ == 0 else rat, stroke, list(txt), size=8.6)
            if r == 1 and c_ == 1:
                d.add(Rect(x, y, cw, ch, rx=5, ry=5, fillColor=None, strokeColor=TEAL, strokeWidth=2.2))
    for s in d.contents:
        if isinstance(s, String) and s.text.startswith("Rational agent"):
            s.fontName = "Sym-B"
    d.add(String(W / 2, 3, "★ = the approach AIMA (and most of this module) takes: build agents that act rationally",
                 fontName="Sym", fontSize=8, fillColor=GREY, textAnchor="middle"))
    return d

def turing_test():
    d = Drawing(W, 118)
    rbox(d, 10, 36, 120, 52, HexColor("#EAF1FB"), NAVY, ["Interrogator (judge)", "types questions,", "reads the replies"], size=8.4)
    d.add(Line(190, 10, 190, 112, strokeColor=GREY, strokeWidth=3, strokeDashArray=[5, 3]))
    d.add(String(190, 2, "wall: text only", fontName="Body-I", fontSize=7.5, fillColor=GREY, textAnchor="middle"))
    rbox(d, 250, 66, 120, 40, HexColor("#EFE8FA"), PURPLE, ["Room A: a human"], size=8.6)
    rbox(d, 250, 14, 120, 40, HexColor("#E3F2EF"), TEAL, ["Room B: a machine"], size=8.6)
    arrow(d, 132, 70, 246, 86, NAVY); arrow(d, 132, 54, 246, 34, NAVY)
    d.add(String(W - 4, 84, "Passes if the judge cannot", fontName="Body-B", fontSize=8.4, fillColor=NAVY, textAnchor="end"))
    d.add(String(W - 4, 72, "reliably tell which room", fontName="Body-B", fontSize=8.4, fillColor=NAVY, textAnchor="end"))
    d.add(String(W - 4, 60, "holds the machine.", fontName="Body-B", fontSize=8.4, fillColor=NAVY, textAnchor="end"))
    d.add(String(W - 4, 42, "Tests human-LIKE behaviour,", fontName="Body-I", fontSize=8, fillColor=GREY, textAnchor="end"))
    d.add(String(W - 4, 31, "not optimal behaviour.", fontName="Body-I", fontSize=8, fillColor=GREY, textAnchor="end"))
    return d

def sym_vs_nonsym():
    d = Drawing(W, 150)
    blue, bl = HexColor("#EAF1FB"), NAVY
    org, ol = HexColor("#FDEBDD"), ORANGE
    d.add(String(0, 138, "SYMBOLIC: knowledge is written in by people", fontName="Body-B", fontSize=9, fillColor=NAVY))
    bw = (W - 3 * 22) / 4
    xs = [i * (bw + 22) for i in range(4)]
    s1 = [["Facts", "temperature = 39"], ["Rule (explicit)", "IF temperature > 38", "THEN fever = true"],
          ["Inference engine", "matches facts to rules", "(logic / search)"], ["Conclusion", "fever = true", "can be traced to the rule"]]
    for x, t in zip(xs, s1): rbox(d, x, 82, bw, 48, blue, bl, t, size=8.2)
    for i in range(3): arrow(d, xs[i] + bw + 2, 106, xs[i + 1] - 2, 106, bl)
    d.add(String(0, 64, "NON-SYMBOLIC: knowledge is learned from data", fontName="Body-B", fontSize=9, fillColor=ORANGE))
    s2 = [["Labelled data", "thousands of cat and", "dog photos"], ["Training", "teach, teach, teach", "(neural network)"],
          ["Learned model", "millions of weights:", "no readable rules"], ["Prediction", "\"dog\"", "hard to explain why"]]
    for x, t in zip(xs, s2): rbox(d, x, 8, bw, 48, org, ol, t, size=8.2)
    for i in range(3): arrow(d, xs[i] + bw + 2, 32, xs[i + 1] - 2, 32, ol)
    return d

def agent_loop():
    d = Drawing(W, 170)
    env = HexColor("#E2F3DF"); ag = HexColor("#EAF1FB")
    rbox(d, 0, 30, 130, 110, env, HexColor("#3C8D3A"), ["ENVIRONMENT", "the world the agent", "lives in: roads, a", "board, a hospital..."], size=8.6)
    d.add(Rect(200, 6, W - 200, 158, rx=8, ry=8, fillColor=HexColor("#F7F9FC"), strokeColor=NAVY, strokeWidth=1.3))
    d.add(String(W - 8, 150, "AGENT (intelligent system)", fontName="Body-B", fontSize=9, fillColor=NAVY, textAnchor="end"))
    bx, bw = 214, 150
    rbox(d, bx, 104, bw, 38, ag, NAVY, ["1. PERCEPTION", "sense the current state"], size=8.4)
    rbox(d, bx, 58, bw, 38, HexColor("#EFE8FA"), PURPLE, ["2. COGNITION", "reason, plan, learn, decide"], size=8.2)
    rbox(d, bx, 12, bw, 38, HexColor("#E3F2EF"), TEAL, ["3. ACTION", "carry out the decision"], size=8.4)
    arrow(d, bx + bw / 2, 104, bx + bw / 2, 98, NAVY); arrow(d, bx + bw / 2, 58, bx + bw / 2, 52, PURPLE)
    tx = bx + bw + 10
    d.add(String(tx, 126, "sensors: camera, microphone,", fontName="Body", fontSize=7.4, fillColor=GREY))
    d.add(String(tx, 116, "GPS, lidar, keyboard, Internet", fontName="Body", fontSize=7.4, fillColor=GREY))
    d.add(String(tx, 80, "knowledge, rules or a", fontName="Body", fontSize=7.4, fillColor=GREY))
    d.add(String(tx, 70, "learned model live here", fontName="Body", fontSize=7.4, fillColor=GREY))
    d.add(String(tx, 34, "actuators: wheels, arms,", fontName="Body", fontSize=7.4, fillColor=GREY))
    d.add(String(tx, 24, "valves, screen, speaker", fontName="Body", fontSize=7.4, fillColor=GREY))
    arrow(d, 132, 122, bx - 3, 123, HexColor("#3C8D3A"), w=1.8)
    d.add(String(166, 128, "percepts", fontName="Body-B", fontSize=8, fillColor=HexColor("#3C8D3A"), textAnchor="middle"))
    arrow(d, bx - 3, 31, 132, 48, TEAL, w=1.8)
    d.add(String(166, 26, "actions", fontName="Body-B", fontSize=8, fillColor=TEAL, textAnchor="middle"))
    d.add(String(166, 78, "↻ loop", fontName="Sym-B", fontSize=9, fillColor=GREY, textAnchor="middle"))
    d.add(String(166, 66, "forever", fontName="Body", fontSize=7.6, fillColor=GREY, textAnchor="middle"))
    return d

DS = [("D", "Deterministic", "Stochastic", HexColor("#2B6CB0")), ("S", "Static", "Dynamic", HexColor("#2F855A")),
      ("O", "Fully", "Partially observable", HexColor("#B7791F")), ("A", "Single", "Multi-agent", HexColor("#C05621")),
      ("K", "Known", "Unknown", HexColor("#6B46C1")), ("E", "Episodic", "Sequential", HexColor("#B83280")),
      ("D", "Discrete", "Continuous", HexColor("#1B7F79"))]

def dsoaked_strip():
    d = Drawing(W, 104)
    gap = 5; tw = (W - 6 * gap) / 7
    for i, (L, a, b, col) in enumerate(DS):
        x = i * (tw + gap)
        d.add(Rect(x, 44, tw, 56, rx=6, ry=6, fillColor=colors.white, strokeColor=col, strokeWidth=2))
        d.add(String(x + tw / 2, 58, L, fontName="Body-B", fontSize=34, fillColor=col, textAnchor="middle"))
        d.add(Rect(x, 20, tw, 20, rx=3, ry=3, fillColor=EASY, strokeColor=None))
        d.add(String(x + tw / 2, 26.5, a, fontName="Body-B", fontSize=7.6, fillColor=colors.black, textAnchor="middle"))
        d.add(Rect(x, 0, tw, 18, rx=3, ry=3, fillColor=HARD, strokeColor=None))
        d.add(String(x + tw / 2, 5.5, b, fontName="Body-B", fontSize=7.1 if len(b) > 15 else 7.6, fillColor=colors.black, textAnchor="middle"))
    return d


def agent_types():
    d = Drawing(W, 120)
    gap = 6; bw = (W - 4 * gap) / 5
    items = [("1. Simple reflex", "IF-THEN rules on the", "current percept only", "e.g. a thermostat", HexColor("#EAF1FB"), NAVY,
              "fully observable"),
             ("2. Model-based", "+ an internal state:", "tracks what it can't see", "e.g. blind-spot tracking", HexColor("#E2F3DF"), HexColor("#3C8D3A"),
              "partially observable"),
             ("3. Goal-based", "+ goals: searches", "and plans ahead", "e.g. a route planner", HexColor("#FFF5DD"), AMBER,
              "sequential tasks"),
             ("4. Utility-based", "+ a utility score:", "weighs trade-offs, risk", "e.g. taxi: fast vs safe", HexColor("#FDEBDD"), ORANGE,
              "stochastic tasks"),
             ("5. Learning agent", "+ critic and learner:", "improves with experience", "e.g. an adaptive spam filter", HexColor("#FCE8F3"), PINK,
              "unknown worlds")]
    for i, (a, b, c_, e, fill, col, best) in enumerate(items):
        x = i * (bw + gap)
        rbox(d, x, 40, bw, 74, fill, col, [a, b, c_, e], size=7.5)
        d.add(String(x + bw / 2, 27, "best for: " + best, fontName="Body-I", fontSize=7, fillColor=col, textAnchor="middle"))
    arrow(d, 4, 12, W - 4, 12, GREY, w=1.6)
    d.add(String(W / 2, 1, "each type adds one ability to the one before it: more capable, but more knowledge and computation needed",
                 fontName="Body-I", fontSize=7.4, fillColor=GREY, textAnchor="middle"))
    return d

# ---------------------------------------------------------------- page decoration
def on_page(c, doc):
    c.saveState()
    if doc.page > 1:
        c.setStrokeColor(RULE); c.setLineWidth(0.6)
        c.line(16 * mm, A4[1] - 12 * mm, A4[0] - 16 * mm, A4[1] - 12 * mm)
        c.setFont("Body", 7.6); c.setFillColor(GREY)
        c.drawString(16 * mm, A4[1] - 10.5 * mm, "ICT 2210Y(3)  Artificial Intelligence: Principles and Techniques")
        c.drawRightString(A4[0] - 16 * mm, A4[1] - 10.5 * mm, "Week 1  ·  AI Introduction  ·  Revision notes")
    c.line(16 * mm, 11 * mm, A4[0] - 16 * mm, 11 * mm) if doc.page > 1 else None
    c.setFont("Body", 7.6); c.setFillColor(GREY)
    c.drawCentredString(A4[0] / 2, 7 * mm, f"{doc.page}")
    c.restoreState()

doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm, topMargin=16 * mm, bottomMargin=15 * mm,
                      title="Week 1: AI Introduction - Revision notes", author="ICT 2210Y revision notes",
                      subject="AI problems, applications and problem characteristics (D-SOAKED)")
frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=on_page)])

S = []   # the story

# ================================================================ COVER
class Cover(Flowable):
    def wrap(self, aw, ah): self.w = aw; return aw, 150
    def draw(self):
        c = self.canv
        c.setFillColor(LIGHT); c.roundRect(0, 0, self.w, 150, 10, stroke=0, fill=1)
        c.setFillColor(NAVY); c.rect(0, 0, 8, 150, stroke=0, fill=1)
        c.setFont("Body-B", 10); c.setFillColor(TEAL); c.drawString(24, 124, "ICT 2210Y(3)  ·  SEMESTER 1  ·  WEEK 1")
        c.setFont("Body-B", 27); c.setFillColor(NAVY); c.drawString(24, 90, "Introduction to")
        c.drawString(24, 60, "Artificial Intelligence")
        c.setFont("Body", 11); c.setFillColor(GREY)
        c.drawString(24, 36, "AI problems, applications and problem characteristics (D-SOAKED)")
        c.setFont("Body-I", 9); c.drawString(24, 16, "Revision notes, 2nd edition  ·  lecture + class notes + AIMA 4th ed., Berkeley CS188 and research papers (pink boxes)")
S += [Cover(), Spacer(1, 12)]

S.append(P("What you must be able to do (catalogue learning outcomes)", H2))
S += bullets([f"{BOX} <b>Determine the characteristics of a specific problem</b>: classify it with the 7 D-SOAKED features. "
              "This is the lecturer's most examinable Week 1 skill (section 7).",
              f"{BOX} <b>Differentiate optimal (rational) from human-like reasoning and behaviour</b>: the four approaches "
              "to AI and the Turing test (section 1).",
              f"{BOX} <b>Identify problems where AI techniques can be used</b>, and say why each is hard (sections 4-5)."])

S.append(P("How these notes are colour-coded", H2))
legend = []
for k in ["def", "lect", "exam", "tip", "warn", "beyond", "deeper"]:
    accent, fill, label = KIND[k]
    meaning = {"def": "a definition to learn word for word", "lect": "what the lecturer stressed in class",
               "exam": "how it is asked and marked", "tip": "a memory aid or shortcut",
               "warn": "a mistake in the slides: do not copy it", "beyond": "extra material from AIMA, Berkeley, Harvard or Stanford",
               "deeper": "outside knowledge that explains <b>why</b>: the reasoning that links the topics together"}[k]
    legend.append([Paragraph(f'<font name="Body-B" color="{accent.hexval()}">{label}</font>', CELL), Paragraph(meaning, CELL)])
lt = Table(legend, colWidths=[62 * mm, W - 62 * mm])
lt.setStyle(TableStyle([("BACKGROUND", (0, i), (0, i), KIND[k][1]) for i, k in enumerate(["def", "lect", "exam", "tip", "warn", "beyond", "deeper"])]
                       + [("LINEBEFORE", (0, i), (0, i), 4, KIND[k][0]) for i, k in enumerate(["def", "lect", "exam", "tip", "warn", "beyond", "deeper"])]
                       + [("GRID", (1, 0), (1, -1), 0.4, RULE), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                          ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
S += [lt, Spacer(1, 10)]

S.append(P("Contents", H2))
toc = [["1", "What is AI? Four approaches, the Turing test, optimal vs human-like"], ["2", "Intelligence vs consciousness"],
       ["3", "A short history of AI"], ["4", "Symbolic vs non-symbolic AI"], ["5", "Where AI is used, and why it is hard"],
       ["6", "Intelligent systems and agents (perception, cognition, action; data- vs model-driven; PEAS; the five agent types)"],
       ["7", "D-SOAKED: the features of AI problems, and what each one means for the algorithm"], ["8", "Classified examples"],
       ["9", "Challenges of intelligent systems; the state of AI in 2025"], ["10", "Exam technique and a model answer"],
       ["11", "Revision questions (cover the answer column)"], ["12", "Practice grid, with answers"], ["13", "One-page summary"]]
tt = Table([[Paragraph(f'<font name="Body-B" color="{NAVY.hexval()}">{a}</font>', CELL), Paragraph(b, CELL)] for a, b in toc],
           colWidths=[10 * mm, W - 10 * mm])
tt.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.3, RULE), ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]))
S += [tt, Spacer(1, 10)]
S.append(box("lect", "\"Learn and understand the category.\"",
             "Written in red in the class notes beside the D-SOAKED slides. In exams, Week 1 usually appears as "
             "<b>\"determine the characteristics of problem X\"</b>, often inside a search or agent question. "
             "If you only have time for one section, make it sections 7, 8 and 10."))
S.append(PageBreak())

# ================================================================ 1. WHAT IS AI
S += section(1, "What is AI?", "lecture slides 2-3  ·  AIMA 1.1")
S.append(P("The lecturer gives three definitions. Learn the McCarthy one exactly.", BODY))
S.append(box("def", "Three definitions from the lecture", bullets([
    "<b>John McCarthy</b> (Stanford, who coined the term in 1955): AI is \"<i>the science and engineering of making intelligent machines, "
    "especially intelligent computer programs</i>\".",
    "<b>The working definition</b>: \"the study of making machines behave <i>as if</i> they had human intelligence\", "
    "that is, making computers <i>simulate</i> human intelligence.",
    "<b>The joke definition</b>: \"anything we don't know how to make a computer do yet\". <b>Corollary</b>: once we can do it, "
    "it is no longer called AI. This is known as the <i>AI effect</i> (route finding and spell checkers were once called AI)."])))
S.append(P("The four approaches to AI (AIMA, Russell &amp; Norvig)", H2))
S.append(P("Definitions of AI differ on two questions. Is the goal <b>thinking</b> or <b>acting</b>? Is success measured "
           "against <b>humans</b> (human-like) or against an ideal standard of <b>rationality</b> (optimal)? "
           "Two questions with two answers each give four approaches:", BODY))
S.append(KeepTogether([aima_grid(), P("Figure 1. The four approaches to AI. The left column is human-like and the right column is optimal.", CAP)]))
S.append(P("The Turing test (Alan Turing, 1950)", H2))
S.append(P("Turing's paper <i>Computing Machinery and Intelligence</i> replaced the question \"can machines think?\" with a game, "
           "the <b>imitation game</b>:", BODY))
S.append(KeepTogether([turing_test(), P("Figure 2. The Turing test checks for human-like behaviour.", CAP)]))
S.append(box("beyond", "What a machine needs to pass (AIMA 1.1.1)", [
    "<b>Natural language processing</b> to communicate, <b>knowledge representation</b> to store what it knows, "
    "<b>automated reasoning</b> to answer questions and draw conclusions, and <b>machine learning</b> to adapt and spot patterns. "
    "The <b>total Turing test</b> adds <b>computer vision</b> (to see objects) and <b>robotics</b> (to move them).",
    "These six skills map onto most of this module: search and logic (reasoning), knowledge representation (week 9) and machine learning (semester 2)."]))
S.append(P("Optimal vs human-like: the catalogue outcome", H2))
S.append(table([
    ["", "Human-like (\"humanly\")", "Optimal / rational (\"rationally\")"],
    ["Goal", "Behave or think the way people do", "Do the right thing: reach the best expected outcome"],
    ["Measured against", "Human performance, mistakes and biases included", "An ideal performance measure"],
    ["Test", "Turing test; cognitive-science experiments", "Does the agent maximise its performance measure?"],
    ["Example", "A chatbot that hesitates and makes small talk to seem human", "A route planner that always returns the shortest route (A*, week 4)"],
    ["Strength", "Natural to interact with; tells us about the mind", "Mathematically precise, so it can be proved and tested"],
    ["Weakness", "Humans are not always rational, so copying them copies their errors", "Perfect rationality is often too expensive to compute"],
], [28 * mm, (W - 28 * mm) / 2, (W - 28 * mm) / 2]))
S.append(Spacer(1, 6))
S.append(box("def", "Rational agent (AIMA)", [
    "An agent that, for each percept sequence, chooses the action expected to <b>maximise its performance measure</b>, "
    "given what it has perceived and what it knows.",
    "<b>Rational does not mean all-knowing.</b> A rational agent can still be unlucky, because it maximises <i>expected</i> outcome, "
    "not the actual one. In practice agents aim for <b>limited (bounded) rationality</b>: acting well enough when there is "
    "no time to compute the perfect answer."]))
S.append(box("tip", "Remember the grid as \"T-A × H-R\"", "<b>T</b>hink or <b>A</b>ct, crossed with <b>H</b>uman or <b>R</b>ational. "
             "The Turing test sits in <b>Act-Human</b>, and the rational agent sits in <b>Act-Rational</b>."))


S.append(box("deeper", "Why AI researchers chose \"acting rationally\"", [
    "AIMA gives three reasons, and they explain why this module is built the way it is:",
    table([["Reason", "What it means"],
           ["Rationality is precisely defined", "\"Maximise the performance measure\" is mathematics, so we can design algorithms and <b>prove</b> they are correct or optimal (A* in week 4, minimax in week 5). \"Behave like a human\" has no precise definition."],
           ["It is more general than \"laws of thought\"", "Correct logical inference is one way to act rationally, but not the only one. Pulling your hand off a hot stove is rational, yet it is a reflex, not a deduction."],
           ["Humans are not the gold standard", "People make predictable errors (biases, fatigue). Copying them copies the errors. Aircraft engineers do not try to build machines that fly exactly like pigeons; they study aerodynamics."]],
          [42 * mm, W - 42 * mm - 18], head_color=PINK, zebra=False),
    Spacer(1, 4),
    "<b>What rationality depends on</b> (AIMA 2.2): (1) the <b>performance measure</b> that defines success; (2) the agent's <b>prior knowledge</b> of the environment; "
    "(3) the <b>actions</b> it can perform; (4) its <b>percept sequence</b> so far. These four line up with PEAS, which is why PEAS comes before classifying a problem."]))
S.append(box("deeper", "Has the Turing test been passed?", [
    "In a 2025 study at UC San Diego (Jones &amp; Bergen, arXiv 2503.23674, a preprint), people chatted with a human and an AI at the same time and had to pick the human. "
    "<b>GPT-4.5, told to adopt a human persona, was picked as the human 73% of the time</b>, more often than the real humans. Without the persona it scored 36%. "
    "The 1966 chatbot ELIZA scored 23%.",
    "<b>The logic for your exam:</b> passing the test shows <i>human-like behaviour</i>, not understanding and not optimal reasoning. "
    "The same models still fail logic and planning tasks (section 9). This is exactly the difference between the \"acting humanly\" and \"acting rationally\" cells of Figure 1."]))

# ================================================================ 2. INTELLIGENCE VS CONSCIOUSNESS
S += section(2, "Intelligence vs consciousness", "lecture slide 4  ·  your notes p. 1")
S.append(P("The slide's claim: \"if something can emulate or imitate a human, then it is intelligent\". "
           "It then asks how far this goes (understanding, thinking, reasoning, creating, learning, adaptivity), "
           "and whether an AI that is complex enough would become <b>conscious</b> (mind, soul, self-awareness).", BODY))
S.append(table([
    ["Intelligence (what AI builds)", "Consciousness (an open question)"],
    ["Reasoning and problem solving", "Subjective awareness: there is \"something it is like\" to be you"],
    ["Learning and adapting to new situations", "Awareness of oneself"],
    ["Making decisions", "Conscious experience: feelings, sensations"],
    ["Can be <b>measured</b> by behaviour (tests, benchmarks)", "Cannot be observed from outside; behaviour alone does not prove it"],
], [W / 2, W / 2], head_color=PURPLE))
S.append(Spacer(1, 6))
S.append(box("beyond", "Weak vs strong AI; narrow vs general AI", bullets([
    "<b>Weak AI</b>: machines act <i>as if</i> they were intelligent. <b>Strong AI</b>: machines really think and have minds. "
    "John Searle's <b>Chinese Room</b> (1980) argues that running the right program, by following rules for symbols, "
    "is not the same as understanding.",
    "<b>Narrow AI</b> does one task well (chess, face recognition, spam filtering). All AI deployed today is narrow. "
    "<b>Artificial general intelligence (AGI)</b> would match humans across all tasks. It does not exist yet."])))
S.append(box("tip", "One-line exam answer", "Intelligence is about <b>what a system can do</b> (solve, learn, decide). "
             "Consciousness is about <b>whether it experiences anything</b>. A system can be intelligent without being conscious."))


S.append(box("deeper", "The Chinese Room, step by step (John Searle, 1980)", bullets([
    "<b>Setup:</b> a person who speaks no Chinese sits in a room with a huge rulebook. Chinese questions come in through a slot.",
    "<b>Process:</b> the rulebook says, in English, \"when you see these symbols, write those symbols\". The person follows it exactly.",
    "<b>Result:</b> the answers that come out are perfect Chinese, so from outside the room seems to understand Chinese.",
    "<b>Searle's point:</b> the person only manipulated symbols by their shape (<b>syntax</b>) and never knew what they meant (<b>semantics</b>). "
    "A computer running a program is in the same position, so passing the Turing test would not prove understanding. This is the argument against <b>strong AI</b>.",
    "<b>The main reply</b> (the \"systems reply\"): the person does not understand, but the <i>whole system</i> (person + rulebook + room) might. The debate is still open, and today it is asked about LLMs."])))

# ================================================================ 3. HISTORY
S += section(3, "A short history of AI", "not on the slides  ·  AIMA 1.3")
hist = [["Year", "Event", "Why it matters"],
        ["1950", "Turing, <i>Computing Machinery and Intelligence</i>", "Proposes the imitation game (the Turing test)"],
        ["1956", "Dartmouth workshop (McCarthy, Minsky, Shannon, Rochester)", "The birth of AI as a field; the name \"artificial intelligence\""],
        ["1966", "ELIZA chatbot (Weizenbaum, MIT)", "Simple pattern-matching seemed human: an early lesson about the Turing test"],
        ["1974-80", "First \"AI winter\"", "Promises were not met (the Lighthill report, 1973), so funding was cut"],
        ["1980s", "Expert systems boom (e.g. XCON/R1 at DEC)", "Symbolic AI: hand-written IF-THEN rules earned money"],
        ["1987-93", "Second AI winter", "Expert systems proved brittle and expensive to maintain"],
        ["1997", "IBM Deep Blue beats world chess champion Kasparov", "Search plus endgame databases (slide 22)"],
        ["2007", "Checkers solved (Chinook, Schaeffer et al., <i>Science</i>)", "Perfect play from both sides gives a draw (slide 22)"],
        ["2011", "IBM Watson wins <i>Jeopardy!</i>", "Question answering on natural language (slide 23)"],
        ["2012", "AlexNet wins the ImageNet image-recognition contest", "Starts the deep-learning (non-symbolic) era"],
        ["2016", "AlphaGo beats Go champion Lee Sedol, 4-1", "Tree search plus a neural-network board evaluation (slide 9)"],
        ["2022", "ChatGPT released", "Large language models go mainstream (slides 27-28)"]]
era = {1: "#EAF1FB", 2: "#EAF1FB", 3: "#EAF1FB", 4: "#E9E9EC", 5: "#EAF1FB", 6: "#E9E9EC", 7: "#EAF1FB", 8: "#EAF1FB",
       9: "#E3F2EF", 10: "#E3F2EF", 11: "#E3F2EF", 12: "#EFE8FA"}
S.append(table(hist, [17 * mm, 80 * mm, W - 97 * mm], zebra=False,
               extra=[("BACKGROUND", (0, i), (0, i), HexColor(c)) for i, c in era.items()]))
S.append(P("Shading: blue = mainly symbolic AI, grey = AI winters, green = learning-based AI, purple = LLMs.", CAP))


S.append(box("deeper", "Why AI keeps swinging between symbols and learning", [
    "<b>The symbolic bet.</b> Newell and Simon's <b>physical symbol system hypothesis</b> (1976) states that a physical symbol system "
    "\"has the necessary and sufficient means for general intelligent action\". Their companion <b>heuristic search hypothesis</b> says such a system "
    "solves problems <b>by search</b>. These two ideas are the foundation of weeks 2-9: problem formulation, search, logic and knowledge representation.",
    "<b>Why the winters came.</b> Symbolic systems hit two walls. (1) <b>Combinatorial explosion</b>: the number of states grows exponentially, so search that "
    "works on toy problems fails on real ones (weeks 3-5 show the same growth as b<super>d</super>). (2) The <b>knowledge acquisition bottleneck</b>: experts cannot write down "
    "all their knowledge as rules, and rule bases became brittle and costly to maintain.",
    "<b>Why learning came back after 2012.</b> Three ingredients arrived together: <b>big data</b> (the Internet, labelled sets such as ImageNet), "
    "<b>compute</b> (GPUs), and <b>better algorithms</b> (deep neural networks trained with backpropagation).",
    "<b>Today:</b> the two traditions are combined (AlphaGo, self-driving cars, LLMs that call search tools or calculators)."]))

# ================================================================ 4. SYMBOLIC VS NON-SYMBOLIC
S += section(4, "Symbolic vs non-symbolic AI", "lecture slides 5-7  ·  your notes pp. 2-3")
S.append(KeepTogether([sym_vs_nonsym(), P("Figure 3. Two ways to put knowledge into a machine: write it as rules, or learn it from examples.", CAP)]))
S.append(table([
    ["", "Symbolic AI", "Non-symbolic AI"],
    ["Knowledge", "<b>Explicit</b>: data, knowledge and rules written in symbols", "<b>Implicit</b>: \"skills\" learned from examples"],
    ["Based on", "Logic, constraints, rules", "Neural networks (deep learning), reinforcement learning"],
    ["Used with", "Search algorithms, logical inference, constraint propagation", "Direct look-up in the learned data structure"],
    ["Domain", "Problems that <b>can be formalised</b>", "Problems that <b>cannot be formalised</b> (what is a \"dog\"?)"],
    ["Development", "Understand the domain, then write the rules", "\"Teach, teach, teach, and then deploy\""],
    ["Strengths", "Understandable, debuggable, an extension of conventional software", "No need to understand the domain completely"],
    ["Weaknesses", "Hard if the problem is poorly understood (speech, images)", "Hard to debug; quality guaranteed only by testing; risky in safety-critical domains (self-driving cars)"],
    ["Examples", "Expert systems, search, logic (weeks 2-9)", "Image classifiers, speech recognisers, LLMs (semester 2)"],
], [24 * mm, (W - 24 * mm) / 2, (W - 24 * mm) / 2], head_color=NAVY))
S.append(Spacer(1, 6))
S.append(box("lect", "From the class notes", bullets([
    "Symbolic AI needs the domain <b>formalised</b>: \"formalise, then make a language, then make inferences and predictions\" "
    "(for example, rules from symptoms to diseases). \"You must know enough about the problem to formulate rules.\"",
    "Non-symbolic AI: \"quality only through testing\". AI is \"not 100% efficient\", so it \"cannot be fully trusted in the "
    "medical sector or to fly a plane\" without human checks."])))
S.append(box("tip", "Most real systems are hybrids", "The slide notes that the best Go programs (AlphaGo, Zen) are "
             "\"<b>symbolic except for board evaluation</b>\": symbolic tree search (week 5) decides the moves, and a neural network scores the positions. "
             "Self-driving cars likewise use learned perception with rule-based planning. Hybrids like these are now called <i>neuro-symbolic</i> AI."))


S.append(box("deeper", "Moravec's paradox: why chess was solved before walking", [
    "Hans Moravec (<i>Mind Children</i>, 1988) observed that it is comparatively easy to make computers perform at adult level on intelligence tests or checkers, "
    "but very hard to give them the perception and mobility of a one-year-old. "
    "<b>Explanation:</b> perception and movement were tuned by millions of years of evolution and run unconsciously, so they feel easy to us. "
    "Abstract reasoning is evolutionarily recent, so it feels hard to us but is cheap for a machine.",
    "<b>The logic:</b> this is why <b>formal problems</b> such as chess (discrete, fully observable, known rules) fell to <b>symbolic search</b> in 1997, while "
    "<b>perceptual problems</b> such as speech, images and walking robots (BigDog) needed <b>learning from data</b>. Problems with no \"dictionary definition\" "
    "cannot be written as rules."]))
S.append(box("deeper", "Which approach should you choose? A decision table", table([
    ["Question about the problem", "If YES, lean towards", "Why"],
    ["Can an expert write the rules down completely?", "Symbolic", "The rules exist, so encode them; the result is explainable"],
    ["Is there a large, varied, labelled dataset?", "Non-symbolic (data-driven)", "Learning needs examples; more variety, better generalisation"],
    ["Is the input raw perception (pixels, audio, sensor signals)?", "Non-symbolic", "No dictionary definition exists (Moravec's paradox)"],
    ["Must each decision be explained (medicine, law, credit)?", "Symbolic, or a hybrid", "A traceable rule chain can be audited; a neural network is hard to debug"],
    ["Is it safety-critical with little room for error?", "Hybrid, plus human oversight", "Learned parts are only as good as their testing"],
], [62 * mm, 36 * mm, W - 98 * mm - 18], head_color=PINK, zebra=False)))

# ================================================================ 5. APPLICATIONS
S += section(5, "Where AI is used, and why it is hard", "lecture slides 8-12, 27-28")
S.append(table([
    ["Application", "The task", "Why it is hard", "State of the art (slide)"],
    ["Speech recognition", "Map an audio stream to text, recognising every word", "Phonemes are poorly defined and vary by dialect, region and speaker", "Neural networks"],
    ["Image classification", "Recognise what an image shows", "Few things have a \"dictionary definition\": what exactly does a dog look like?", "Neural networks with supervised learning; needs lots of training data"],
    ["Game playing", "Choose good moves (chess, Go)", "Hard to value a board position; the game tree is enormous", "Tree search plus a neural-network evaluation (AlphaGo)"],
    ["Natural language", "Understand and process human language", "No idealised text: \"Steph Curry was <b>on fire</b>... <b>destroyed</b> the other team\" is not literal", "Large language models"],
    ["Self-driving cars", "Drive safely in traffic", "Uncertain, dynamic, partially observable world; safety-critical", "Learned perception plus planning (the Udacity architecture slide)"],
    ["Question answering", "IBM Watson answering <i>Jeopardy!</i> clues", "Puns and many question types; must judge its own confidence", "DeepQA: split the question, search text, grade the candidate answers"],
], [27 * mm, 38 * mm, 64 * mm, W - 129 * mm], head_color=TEAL))
S.append(Spacer(1, 6))
S.append(box("warn", "Image classification has limits", "The slide warns that image classification is "
             "<b>not good for identifying a criminal from surveillance images</b>, citing the Clearview AI cases. "
             "False matches can accuse innocent people. The same slides list <b>deepfakes</b> as a harmful application."))
S.append(P("Large language models (LLMs)", H3))
S.append(table([
    ["Uses (slide 27)", "Downsides (slide 28)"],
    ["<b>Summarisation</b>: web search, legal paraphrasing, meeting notes", "<b>Limited reasoning</b>: poor at strategy against adversaries, logic and collaborative filtering; \"can't play tic-tac-toe\" reliably"],
    ["<b>Chatbots</b>: open-domain Q&amp;A, virtual assistants", "<b>Proliferation of content</b>: one author published 97 books in 9 months with ChatGPT, Claude and Midjourney"],
    ["Content generation: text, code, images", "<b>Privacy loss and copyright</b> issues; <b>bias</b> and inclusivity"],
], [W / 2, W / 2], head_color=PURPLE))


S.append(box("deeper", "Why LLMs are fluent but unreliable at reasoning", bullets([
    "An LLM is trained to <b>predict the next word (token)</b> from huge amounts of text. It learns statistical patterns of language: it is <b>non-symbolic</b> and <b>data-driven</b>.",
    "Nothing in that training forces it to <b>check</b> an answer, <b>search</b> through alternatives or <b>backtrack</b> from a mistake, which are exactly the things "
    "search and logic do (weeks 2-8). So it can write a convincing proof that is wrong, or lose at tic-tac-toe.",
    "<b>Hallucination</b>: a fluent, confident answer that is false. It happens because \"sounds likely\" is not the same as \"is true\".",
    "Current fixes are <b>hybrids</b>: let the model call tools (a calculator, a search engine, a code interpreter) or reason step by step before answering."])))
S.append(box("deeper", "How the law treats AI risk: the EU AI Act", [
    "The EU's AI Act (Regulation (EU) 2024/1689) <b>entered into force on 1 August 2024</b>, and its rules phase in from February 2025 to August 2027. "
    "It classifies AI by <b>risk</b>, which gives you a ready-made structure for any \"risks of AI\" question:",
    table([["Risk tier", "Rule", "Examples"],
           ["Unacceptable", "Banned (from 2 February 2025)", "Social scoring by governments; manipulative systems"],
           ["High", "Strict duties: risk management, human oversight, logging, accuracy", "Medical devices, critical infrastructure, hiring, remote biometric identification"],
           ["Limited", "Transparency: people must be told", "Chatbots must say they are AI; deepfakes must be labelled"],
           ["Minimal", "No extra rules", "Spam filters, AI in video games, recommender systems"]],
          [26 * mm, 62 * mm, W - 88 * mm - 18], head_color=PINK, zebra=False),
    Spacer(1, 3),
    "This matches the lecturer's warnings: AI \"cannot be fully trusted in the medical sector\" (high risk), deepfakes are harmful (labelling duty), and "
    "face recognition of suspects is risky (biometric identification)."]))

# ================================================================ 6. INTELLIGENT SYSTEMS
S += section(6, "Intelligent systems and agents", "lecture slides 13-17  ·  AIMA 2.1, 2.3")
S.append(KeepTogether([agent_loop(), P("Figure 4. The agent-environment loop: sense, think, act, then sense again.", CAP)]))
S.append(box("def", "The three parts of an intelligent system (slide 14)", bullets([
    "<b>Perception</b>: provides information about the actual state of the system and its environment.",
    "<b>Cognition</b>: plans and initiates the system's actions, taking into account the information from perception.",
    "<b>Agent</b>: initiates, controls, handles and terminates the system's actions, based on information from cognition and perception."])))
S.append(box("def", "What is an intelligent system? (slide 15)",
             "A computer-based system that can <b>represent, reason about and interpret data</b>. "
             "It then <b>learns</b> the structure of the data, <b>analyses</b> it to extract patterns and meaning, <b>derives</b> new information, "
             "and <b>identifies strategies and behaviours</b> to act on the results. It uses methods from AI to solve problems "
             "more accurately and effectively."))
S.append(P("Data-driven vs model-driven models", H2))
S.append(table([
    ["", "Data-driven model", "Model-driven model"],
    ["Idea", "Learns from a large number of \"seen\" examples to get the right answer", "Captures knowledge and derives decisions through explicit representation and rules"],
    ["Needs", "A large, varied dataset (\"the more varied, the better\")", "An expert who understands the domain"],
    ["Rules?", "Does not depend on rules; learns on its own", "Built from rules and a model of the world"],
    ["Limit", "Only as good as its training data", "Cannot capture infinite complexity, so it must be simplified"],
    ["Typical method", "Neural networks", "Logic, search, physics or map models"],
    ["Example (your notes)", "A spam classifier trained on labelled emails", "A robot navigating with a map and movement rules"],
    ["Links to", "Non-symbolic AI", "Symbolic AI"],
], [27 * mm, (W - 27 * mm) / 2, (W - 27 * mm) / 2], head_color=TEAL))
S.append(Spacer(1, 6))
S.append(box("beyond", "PEAS: describing a task environment (AIMA 2.3)", [
    "Before classifying an environment, describe it with <b>PEAS</b>: <b>P</b>erformance measure, <b>E</b>nvironment, "
    "<b>A</b>ctuators, <b>S</b>ensors. It pairs naturally with D-SOAKED and the agent loop above.",
    table([["", "Automated taxi (AIMA's example)", "Hospital delivery drone (2026 exam scenario)"],
           ["P", "Safe, fast, legal, comfortable trip; maximise profit", "Supplies delivered on time and intact; no collisions; battery never runs flat"],
           ["E", "Roads, other traffic, pedestrians, customers, weather", "Campus airspace, trees, buildings, wind, the landing pad"],
           ["A", "Steering, accelerator, brake, indicators, horn, display", "Rotors/motors, payload release, lights"],
           ["S", "Cameras, lidar, GPS, speedometer, engine sensors, touchscreen", "Camera, GPS, altimeter, IMU, battery sensor, obstacle sensors"]],
          [10 * mm, (W - 28 * mm) / 2, (W - 28 * mm) / 2], head_color=PURPLE)]))


S.append(P("The five agent types (AIMA 2.4)", H2))
S.append(P("The slides describe <i>what</i> an agent does (perceive, think, act). AIMA also classifies agents by <i>how</i> they decide. "
           "Week 2's \"planning agent\" is the goal-based type.", BODY))
S.append(KeepTogether([agent_types(), P("Figure 6. The five agent types, from simplest to most capable.", CAP)]))
S.append(box("deeper", "Matching the agent type to the environment", [
    "The environment decides the <i>minimum</i> agent type that can work, and this is where D-SOAKED and agent design meet:",
    table([["If the environment is...", "...a simple reflex agent fails because...", "...so use"],
           ["Partially observable", "it reacts only to what it sees now, so it forgets the car that just went into the blind spot", "Model-based (keeps an internal state)"],
           ["Sequential, with a goal", "it cannot look ahead: the right move now depends on where you want to be later", "Goal-based (search and planning, weeks 2-5)"],
           ["Stochastic, with trade-offs", "a goal is only reached or not; it cannot weigh 90% fast and risky against 99% slow and safe", "Utility-based (expected utility, weeks 5, 10, 16)"],
           ["Unknown", "its rules or model are wrong and nothing corrects them", "Learning agent (semester 2)"]],
          [32 * mm, 80 * mm, W - 112 * mm - 18], head_color=PINK, zebra=False),
    Spacer(1, 3),
    "<b>Agent function vs agent program:</b> the agent <i>function</i> is the abstract mapping from percept sequences to actions; the agent <i>program</i> is "
    "the code that implements it on a real machine (the <b>architecture</b>). Agent = architecture + program."]))

# ================================================================ 7. D-SOAKED
S += section(7, "D-SOAKED: the features of AI problems", "lecture slides 19-21  ·  AIMA 2.3.2")
S.append(P("The lecturer's acronym lists seven yes/no questions. Every AI problem sits on one side of each pair. "
           "The <b>green</b> side is the easier one for an agent and the <b>orange</b> side the harder one.", BODY))
S.append(KeepTogether([dsoaked_strip(), P("Figure 5. D-SOAKED. Green = easier pole, orange = harder pole.", CAP)]))
ds_rows = [["Feature", "Ask yourself...", "Definition (lecture wording, tidied)", "Lecture example"],
           ["<b>D</b>eterministic vs stochastic", "Given the state and my action, can I predict the next state exactly?",
            "<b>Deterministic</b>: the next state is completely determined by the current state and the action. "
            "<b>Stochastic</b>: there is randomness; the outcome cannot be completely determined by the agent.",
            "Chess (deterministic) vs a self-driving car (stochastic)"],
           ["<b>S</b>tatic vs dynamic", "Can the world change while I am still deciding?",
            "<b>Static</b>: the environment does not change while the agent deliberates. <b>Dynamic</b>: it keeps changing.",
            "An empty house (static) vs a roller-coaster ride (dynamic)"],
           ["<b>O</b>bservable: fully vs partially", "Can my sensors see everything relevant to the decision?",
            "<b>Fully</b>: the agent can access all the information relevant to its task. <b>Partially</b>: some of it is hidden or noisy.",
            "Chess board (fully) vs driving: what is round the corner? (partially)"],
           ["<b>A</b>gents: single vs multiple", "Are there other agents whose actions affect my outcome?",
            "<b>Multi-agent</b> if at least one other agent is present. Others may be <i>apathetic, cooperative or competitive</i>.",
            "A person alone in a maze (single) vs football (multi)"],
           ["<b>K</b>nowledge: known vs unknown", "Do I know the rules of how the world works?",
            "<b>Known</b>: the agent understands the laws that govern the environment (the outcome of each action). <b>Unknown</b>: it must learn them.",
            "Chess (known) vs poker (the slide's \"unknown\" example)"],
           ["<b>E</b>pisodic vs sequential", "Does my current action affect my future decisions?",
            "<b>Episodic</b>: a series of one-shot actions; each choice depends only on the current episode. "
            "<b>Sequential</b>: needs memory of past actions; today's move changes tomorrow's options.",
            "Mail sorting (episodic) vs chess (sequential)"],
           ["<b>D</b>iscrete vs continuous", "Are states, time and actions countable steps, or smooth values?",
            "<b>Discrete</b>: a finite (possibly huge) set of possibilities. <b>Continuous</b>: variables take any value in a range; signals keep arriving.",
            "Chess (discrete) vs driving a car (continuous)"]]
S.append(table(ds_rows, [30 * mm, 38 * mm, 70 * mm, W - 138 * mm], head_color=NAVY, zebra=False,
               extra=[("BACKGROUND", (0, i), (0, i), HexColor("#F3F6FA")) for i in range(1, 8)]))
S.append(Spacer(1, 6))
S.append(box("tip", "Mnemonic and the two extremes", [
    "<b>D-SOAKED</b>: the agent gets <i>soaked</i> by a hard environment. Read it as <b>D</b>-<b>S</b>-<b>O</b>-<b>A</b>-<b>K</b>-<b>E</b>-<b>D</b>.",
    f"<b>Easiest possible</b> environment (all green): deterministic, static, fully observable, single-agent, known, episodic, discrete. A crossword puzzle comes close.",
    f"<b>Hardest possible</b> (all orange): stochastic, dynamic, partially observable, multi-agent, unknown, sequential, continuous. Taxi driving is the classic example."]))
S.append(box("beyond", "Four subtleties markers reward (AIMA 2.3.2)", bullets([
    "<b>Other players do not make a game stochastic.</b> Chess is deterministic: the board changes exactly as the move says, "
    "even though you cannot predict your opponent. Randomness has to come from the environment itself (dice, cards, weather).",
    "<b>Semi-dynamic</b>: the world does not change while you think, but the <i>score</i> does. Chess <i>with a clock</i> is the standard example.",
    "<b>Known ≠ fully observable.</b> A card game such as solitaire is <i>known</i> (you know the rules) but <i>partially observable</i> "
    "(the cards are face down). A new video game can be <i>fully observable</i> (you see the whole screen) but <i>unknown</i> (you do not yet know what the buttons do).",
    "<b>The answer depends on how you model the problem.</b> Always state your assumption: \"if passengers arrive at random, the elevator is stochastic\"."])))
S.append(box("warn", "Do not copy these from the slides", bullets([
    "The chess/checkers slide's category line says <b>\"episodic\"</b>. The lecturer's own D-SOAKED table uses chess as the example of a "
    "<b>sequential</b> environment, and every move affects later moves, so <b>chess is sequential</b>.",
    "\"Only few possible moves for a <i>coin</i>\" should read \"for a <i>piece</i>\". \"10 players in each team\": a football team has 11 (10 outfield players plus the goalkeeper).",
    "Your handwritten notes say continuous variables \"can take any <i>phrase</i>\". It should be \"any <b>value</b> (in a range)\"."])))


S.append(box("deeper", "Why classify at all? Each feature changes the algorithm you need", [
    "This is the logic that connects week 1 to the rest of the module. The lecturer's class notes say the course is about taking a problem, "
    "putting it in a form AI can use, and choosing the method <b>from its characteristics</b>. The table shows how:",
    table([["Hard pole", "What goes wrong with a simple method", "What you need instead", "Where in this module"],
           ["Stochastic", "A fixed plan breaks when an action does not do what you expected", "Plans with branches for each outcome; probabilities and expected values", "Expectimax (wk 5), Bayes nets (wk 10), MDPs (wk 16)"],
           ["Dynamic", "The world changes while you are still thinking", "Fast or \"anytime\" decisions; depth limits with an evaluation function; replanning", "Depth-limited minimax (wk 5)"],
           ["Partially observable", "You cannot act on the true state because you cannot see it", "A belief state or internal model; reasoning under uncertainty", "Logic agents (wk 7-8), Bayes nets (wk 10)"],
           ["Multi-agent", "Other agents react to you; competitive ones work against you", "Assume the opponent plays its best reply", "Minimax, alpha-beta (wk 5)"],
           ["Unknown", "You have no rules or transition model to plan with", "Learn the model or the policy from experience; explore vs exploit", "Machine learning (wk 11-15), RL (wk 16)"],
           ["Sequential", "A greedy choice now can ruin later options", "Look ahead: search or planning over sequences of actions", "Search (wk 2-4), games (wk 5)"],
           ["Continuous", "There are infinitely many states, so you cannot list them in a graph", "Discretise (grids), or use functions such as regression and neural networks", "Distance measures (wk 6), regression (wk 11), MLPs (wk 18)"]],
          [24 * mm, 50 * mm, 56 * mm, W - 130 * mm - 18], head_color=PINK, zebra=False),
    Spacer(1, 3),
    "<b>Easy poles</b>: deterministic + fully observable + known + discrete is exactly the setting of <b>classical search</b> (weeks 2-4). "
    "<b>Episodic</b> tasks, where each item is judged independently, are the setting of <b>classifiers</b> (naive Bayes, kNN, decision trees in semester 2)."]))

# ================================================================ 8. CLASSIFIED EXAMPLES
S += section(8, "Classified examples", "lecture slides 22-24  ·  class notebook  ·  AIMA Fig. 2.6")
S.append(P("Green = the easier pole, orange = the harder pole, yellow* = debatable (read the note). "
           "Columns follow D-S-O-A-K-E-D.", BODY))
cols = ["Problem", "Determ. / Stoch.", "Static / Dynamic", "Observ.", "Agents", "Known", "Epis. / Seq.", "Disc. / Cont.", "Source"]
easy_words = {"Determ.", "Static", "Fully", "Single", "Known", "Episodic", "Discrete"}
ex = [["Chess (no clock)", "Determ.", "Static", "Fully", "Multi", "Known", "Sequential*", "Discrete", "Lecture (corrected)"],
      ["IBM Watson (<i>Jeopardy!</i>)", "Stoch.", "Static", "Fully*", "Single*", "Unknown", "Episodic", "Discrete", "Lecture"],
      ["Boston Dynamics BigDog", "Stoch.", "Dynamic", "Partial", "Single", "Unknown", "Sequential", "Contin.", "Lecture"],
      ["Elevator, 10 floors", "Determ.", "Static", "Fully", "Single", "Known", "Sequential", "Discrete", "Class answer, week 2"],
      ["Hopscotch, 2 players", "Stoch.", "Static", "Fully", "Multi", "Known", "Sequential", "Discrete", "Class answer, week 2"],
      ["Crossword puzzle", "Determ.", "Static", "Fully", "Single", "Known", "Sequential", "Discrete", "AIMA"],
      ["Poker", "Stoch.", "Static", "Partial", "Multi", "Known*", "Sequential", "Discrete", "AIMA / lecture"],
      ["Mail-sorting robot", "Stoch.", "Dynamic", "Partial", "Single", "Known", "Episodic", "Contin.", "Lecture / AIMA"],
      ["Medical diagnosis", "Stoch.", "Dynamic", "Partial", "Single", "Unknown*", "Sequential", "Contin.", "AIMA"],
      ["Taxi / self-driving car", "Stoch.", "Dynamic", "Partial", "Multi", "Unknown*", "Sequential", "Contin.", "AIMA / lecture"]]
ex_data = [[Paragraph(c, st("hd2", fontName="Body-B", fontSize=7.8, leading=9.4, textColor=colors.white, spaceAfter=0)) for c in cols]]
ex_style = []
for i, r in enumerate(ex, start=1):
    row = [Paragraph(f"<b>{r[0]}</b>", CELL)]
    for j, v in enumerate(r[1:8], start=1):
        row.append(Paragraph(v, CELLC))
        colr = DEBATE if v.endswith("*") else (EASY if v.rstrip("*") in easy_words else HARD)
        ex_style.append(("BACKGROUND", (j, i), (j, i), colr))
    row.append(Paragraph(r[8], st("srcs", fontSize=7.4, leading=9, textColor=GREY, spaceAfter=0)))
    ex_data.append(row)
cw = [33 * mm] + [16.2 * mm] * 7 + [W - 33 * mm - 7 * 16.2 * mm]
et = Table(ex_data, colWidths=cw, repeatRows=1)
et.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), NAVY), ("GRID", (0, 0), (-1, -1), 0.5, colors.white),
                        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                        ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3)] + ex_style))
S += [et, Spacer(1, 6)]
S.append(P("Notes on the starred (debatable) cells", H3))
S += bullets([
    "<b>Chess, sequential</b>: the slide's category line says \"episodic\". That is wrong; see the Watch-out box in section 7.",
    "<b>Watson, fully observable and single agent</b>: this is the lecturer's classification, so quote it if asked about the slide. "
    "You can add that <i>Jeopardy!</i> has two rival contestants (multi-agent, competitive) and that the meaning of a clue is not fully visible. "
    "Justify whichever answer you give.",
    "<b>Poker, known</b>: in AIMA's sense poker is known (the rules are known) but <b>partially observable</b> (hidden cards). "
    "The lecturer uses poker to illustrate \"unknown\", because a strategy cannot anticipate many moves in advance and looks for an "
    "<i>equilibrium</i> instead. If the question is about the lecture's example, say \"unknown, as in the lecture\" and give that reason.",
    "<b>Medical diagnosis and taxi, unknown</b>: the basic laws (physiology, physics, traffic rules) are partly known, but the "
    "detailed behaviour of patients, diseases and other drivers must be learned. Either label earns marks with a sound justification.",
    "<b>Elevator and hopscotch</b>: the class gave D, S, O, A and Discrete. The K and E columns were added here: the rules are known, and each move changes what is possible next, so both are sequential."], s=st("bul2", fontSize=8.8, leading=11.6, leftIndent=12, bulletIndent=2, spaceAfter=2))
S.append(box("lect", "The lecturer's three worked categories, word for word", bullets([
    "<b>Chess and checkers</b>: \"fully observable, multi-agent, deterministic, <strike>episodic</strike> [sequential], static, discrete, known\". "
    "Checkers is solved (Chinook, 2007); Deep Blue won at chess in 1997.",
    "<b>IBM Watson</b>: \"fully observable, single agent, stochastic, episodic, static, discrete, unknown\".",
    "<b>Boston Dynamics BigDog</b>: \"partially observable, single agent, stochastic, sequential, dynamic, continuous, unknown\"."])))


S.append(box("deeper", "The same problem can change class: it depends on your model", table([
    ["Problem", "Modelled as...", "...becomes"],
    ["Chess", "with a clock", "<b>Semi-dynamic</b>: thinking costs time on the clock"],
    ["Elevator", "passenger calls arrive at random", "<b>Stochastic</b> (the class model ignored random calls, so it was deterministic)"],
    ["Image recognition", "tracking objects across a video instead of labelling one photo", "<b>Sequential</b>: what was seen in earlier frames matters"],
    ["Vacuum robot", "a 2-square textbook world vs a real house", "<b>Discrete, fully observable</b> vs <b>continuous, partially observable</b>"],
], [28 * mm, 62 * mm, W - 90 * mm - 18], head_color=PINK, zebra=False)))

# ================================================================ 9. CHALLENGES + STATE OF AI
S += section(9, "Challenges of intelligent systems; AI in 2025", "lecture slides 29-37")
S.append(table([
    ["Challenge", "What it means", "Link to D-SOAKED"],
    ["<b>Uncertainty</b>", "Actions may be wrong because of noisy sensors and because actuators cannot execute actions perfectly", "Stochastic; partially observable"],
    ["<b>Dynamic world</b>", "The physical world changes continuously, so decisions must be made on fast time scales", "Dynamic; continuous"],
    ["<b>Time-consuming computation</b>", "Finding the optimal path means searching a huge state space. Meanwhile the world may change and make the plan obsolete.", "Sequential; dynamic (the motivation for weeks 2-5)"],
], [36 * mm, 92 * mm, W - 128 * mm], head_color=RED))
S.append(Spacer(1, 6))
S.append(box("beyond", "The state of AI in 2025 (Stanford AI Index 2025, as summarised on the slides)", bullets([
    "Performance on demanding benchmarks keeps improving. The US still leads in top models, but <b>China is closing the gap</b> and leads in AI publications and patents.",
    "Model scale keeps growing: per the slide, <b>training compute doubles about every 5 months</b>, datasets about every 8 months, and power use grows each year.",
    "Public acceptance is highest in China (83%), Indonesia (80%) and Thailand (77%), where most people see AI as more beneficial than harmful.",
    "Standardised responsible-AI (RAI) evaluations are emerging. LLMs still <b>fail to solve logic and planning tasks reliably</b>, even when provably correct solutions exist. "
    "This is a limitation in high-stakes settings and a reason the symbolic methods of weeks 2-9 still matter."])))


S.append(box("deeper", "\"Good enough, in time\": bounded rationality", [
    "The third challenge (time-consuming computation) has a name. Herbert Simon (Nobel Prize in Economics, 1978) argued that real decision-makers have limited time "
    "and information, so they <b>satisfice</b>: they pick an option that is good enough instead of searching for the perfect one.",
    "AI applies the same idea: <b>anytime algorithms</b> that can be stopped at any moment with the best answer so far; <b>depth-limited search</b> with an "
    "evaluation function (week 5); and the class-note contrast between <b>complete planning</b> (plan everything, then act) and <b>greedy planning with replanning</b> "
    "(act on a simple plan and replan when the world changes)."]))

# ================================================================ 10. EXAM TECHNIQUE
S += section(10, "Exam technique and a model answer", "how \"determine the characteristics\" is marked")
S.append(box("exam", "The recipe (about 1 mark per feature)", bullets([
    "<b>Step 1.</b> Underline the agent, its goal, its sensors and its actions in the scenario (a quick PEAS).",
    "<b>Step 2.</b> Go through D-S-O-A-K-E-D <b>in order</b>, so that you cannot forget a feature.",
    "<b>Step 3.</b> For each one write: <b>value + \"because\" + a fact from the scenario</b>. A bare word such as \"stochastic\" usually earns only half the mark.",
    "<b>Step 4.</b> Where it could go either way, write the assumption: \"<i>assuming no other drones share the airspace, it is single-agent</i>\"."])))
WX = [P("Worked example: \"Determine the characteristics of a self-driving taxi operating in Port Louis.\"", H3)]
ans = [["Feature", "Answer", "Justification (the part that earns the mark)"],
       ["Deterministic / stochastic", "<b>Stochastic</b>", "Braking on a wet road, other drivers and pedestrians make the next state impossible to predict exactly"],
       ["Static / dynamic", "<b>Dynamic</b>", "Traffic keeps moving while the car is deciding; hesitating is itself a decision"],
       ["Observable", "<b>Partially</b>", "Cameras cannot see round corners or behind a bus, and cannot read other drivers' intentions"],
       ["Agents", "<b>Multi-agent</b>", "Other cars and pedestrians are agents, partly cooperative (avoiding crashes) and partly competitive (road space)"],
       ["Knowledge", "<b>Partly unknown</b>", "Road rules and physics are known, but other road users' behaviour and new road layouts must be learned"],
       ["Episodic / sequential", "<b>Sequential</b>", "Changing lane now constrains which exit can be taken later; earlier actions shape later options"],
       ["Discrete / continuous", "<b>Continuous</b>", "Speed, position, steering angle and time all vary smoothly"]]
WX.append(table(ans, [34 * mm, 26 * mm, W - 60 * mm], head_color=TEAL)); S.append(KeepTogether(WX))
S.append(Spacer(1, 4))
S.append(P("Conclusion line (worth writing): <i>\"This is the hardest type of environment on every feature, so it needs learning "
           "(non-symbolic perception) combined with planning under uncertainty.\"</i>", SMALL))
S.append(box("tip", "Common ways to lose marks", bullets([
    "Calling a game <b>episodic</b> because each game is a separate match. What matters is whether one <b>move</b> affects later moves.",
    "Calling chess <b>stochastic</b> because the opponent is unpredictable. Opponents make it multi-agent, not stochastic.",
    "Mixing up <b>known/unknown</b> (do I know the rules?) with <b>fully/partially observable</b> (can I see the state?).",
    "Listing the features with no justification, or skipping one of the seven."])))

# ================================================================ 11. REVISION QUESTIONS
S += section(11, "Revision questions", "cover the right-hand column and test yourself")
S.append(P("Fold the page along the answer column, or cover it with a sheet of paper. The middle column gives a hint "
           "if you are stuck. Tick the box when you can answer without looking.", BODY))
QA = [
    ("Give John McCarthy's definition of AI.", "\"Science and engineering...\"", "\"The science and engineering of making intelligent machines, especially intelligent computer programs.\""),
    ("What is the \"AI effect\" (the slide's corollary)?", "Once it works...", "Once we know how to make a computer do something, it is no longer called AI."),
    ("Name the four approaches to AI.", "Think/Act × Human/Rational", "Thinking humanly (cognitive modelling); thinking rationally (laws of thought); acting humanly (Turing test); acting rationally (rational agent)."),
    ("Differentiate optimal from human-like behaviour.", "Measured against what?", "Human-like copies people, mistakes included, and is judged against humans (Turing test). Optimal (rational) does whatever maximises the expected performance measure, judged against an ideal."),
    ("Describe the Turing test. Which approach does it test?", "Judge, two rooms, text only", "A judge holds typed conversations with a hidden human and a hidden machine. The machine passes if the judge cannot reliably tell which is which. It tests acting humanly."),
    ("What four capabilities does the Turing test require?", "NLP, KR, ...", "Natural language processing, knowledge representation, automated reasoning, machine learning. The total test adds computer vision and robotics."),
    ("Define a rational agent. Is rational the same as all-knowing?", "Expected...", "It chooses the action expected to maximise its performance measure, given its percepts and knowledge. No: it can still be unlucky, because it maximises expected outcomes, not actual ones."),
    ("Intelligence vs consciousness?", "Can do vs experiences", "Intelligence means reasoning, learning, adapting and deciding, and can be measured by behaviour. Consciousness means subjective awareness and experience, and cannot be shown by behaviour alone."),
    ("Give three strengths and one weakness of symbolic AI.", "Think of software engineering", "Understandable, debuggable, an extension of conventional software. But it is hard when the problem is poorly understood (speech, images)."),
    ("Describe the non-symbolic development scheme and three weaknesses.", "\"Teach, teach...\"", "Teach, teach, teach, then deploy. Weaknesses: hard to debug; quality guaranteed only by testing; risky in safety-critical domains."),
    ("Symbolic, non-symbolic or hybrid? (a) IF temp &gt; 38 THEN fever; (b) a CNN on cat and dog photos; (c) AlphaGo.", "Where does the knowledge come from?", "(a) Symbolic: an explicit rule. (b) Non-symbolic: learned from data. (c) Hybrid: symbolic tree search with a neural-network board evaluation."),
    ("Why is speech recognition hard?", "Phonemes", "Phonemes are poorly defined and vary from dialect to dialect, region to region and speaker to speaker."),
    ("Why is image classification hard, and why is it risky for identifying criminals?", "Dictionary definition", "Few things have a dictionary definition (what does a dog look like?), so it needs lots of labelled training data. False matches can accuse innocent people (the Clearview AI cases)."),
    ("Why is natural language hard? Give the slide's example.", "Basketball", "There is no idealised text: \"Steph Curry was on fire... totally destroyed the other team\" is figurative, not literal."),
    ("Name the three parts of an intelligent system. Give a sensor and an actuator for a robot.", "Sense, think, act", "Perception, cognition, action (actuators). For example, sensor: camera; actuator: wheels or an arm."),
    ("Data-driven vs model-driven: one example each.", "Spam vs map", "Data-driven: a spam filter trained on labelled emails. Model-driven: a robot navigating with a map and movement rules."),
    ("What does D-SOAKED stand for?", "7 pairs", "Deterministic/stochastic, Static/dynamic, Observable (fully/partially), Agents (single/multi), Knowledge (known/unknown), Episodic/sequential, Discrete/continuous."),
    ("Is chess deterministic even though the opponent is unpredictable?", "Who causes the uncertainty?", "Yes. The board changes exactly as the moves dictate. An opponent makes chess multi-agent, not stochastic."),
    ("Is chess episodic or sequential? What does the slide get wrong?", "Does a move matter later?", "Sequential: every move affects future positions. The slide's category line wrongly says \"episodic\"; its own table uses chess as the sequential example."),
    ("What is a semi-dynamic environment?", "The clock", "The world does not change while the agent thinks, but its performance score does. Example: chess with a clock."),
    ("Can a known environment be partially observable? Give an example.", "Solitaire", "Yes. In solitaire the rules are known (known) but the cards are face down (partially observable)."),
    ("Classify the lecture's BigDog robot.", "Rough terrain, one robot", "Partially observable, single agent, stochastic, sequential, dynamic, continuous, unknown."),
    ("List the three challenges of intelligent systems.", "U, D, T", "Uncertainty (noisy sensors and actions), a dynamic world (fast decisions needed), time-consuming computation (the plan may be obsolete before it is found)."),
    ("Give three downsides of LLMs from the slides.", "Reasoning, content, ...", "Limited reasoning (logic, adversarial strategy); proliferation of content; privacy and copyright problems; bias and inclusivity."),
    ("Write a PEAS description for a hospital delivery drone.", "P-E-A-S", "P: on-time, intact delivery, no collisions, battery not run flat. E: campus airspace, buildings, trees, weather, pad. A: rotors, payload release. S: camera, GPS, altimeter, battery and obstacle sensors."),
    ("Give three reasons AI focuses on acting rationally rather than humanly.", "Define, general, gold standard", "Rationality is precisely defined, so it can be proved and tested; it is more general than the laws of thought (reflexes can be rational); humans make predictable errors."),
    ("A 2025 study found GPT-4.5 was judged human 73% of the time. Does it understand language?", "Behaviour vs understanding", "Not necessarily. It shows human-like behaviour (acting humanly). Searle's Chinese Room argues that symbol manipulation (syntax) is not understanding (semantics)."),
    ("State the physical symbol system hypothesis. Which weeks build on it?", "Newell &amp; Simon, 1976", "A physical symbol system has the necessary and sufficient means for general intelligent action. Weeks 2-9 (search, logic, KR) build on it."),
    ("What is Moravec's paradox? Use it to explain why chess was solved before walking.", "Easy for us, hard for machines", "High-level reasoning needs little computation; perception and motor skills need a lot. Chess is formal and suits search; walking needs learned perception and control."),
    ("Name the five agent types in order.", "Reflex ... learning", "Simple reflex, model-based reflex, goal-based, utility-based, learning agent."),
    ("Which agent type does a partially observable environment need at minimum, and why?", "Memory", "Model-based: it keeps an internal state about the parts of the world it cannot currently see."),
    ("An environment is stochastic and multi-agent. Which techniques from this module apply?", "Week 5", "Multi-agent and competitive: minimax / alpha-beta. Stochastic: expectimax (chance nodes); later Bayes nets and MDPs."),
    ("Why do LLMs hallucinate?", "Next-token prediction", "They are trained to produce likely text, not to check truth, search alternatives or backtrack, so fluent and confident answers can be false."),
    ("Under the EU AI Act, which risk tier is an AI medical diagnosis system in, and what does that require?", "Four tiers", "High risk: risk management, human oversight, logging and accuracy requirements."),
    ("What is bounded rationality, and how does AI apply it?", "Simon: satisfice", "Deciding well enough within limited time and information. AI uses anytime algorithms, depth-limited search with evaluation functions, and replanning."),
]
qa_rows = [[Paragraph("", HEAD), Paragraph("Question", HEAD), Paragraph("Hint", HEAD), Paragraph("Answer (cover this)", HEAD)]]
for i, (q, t, a) in enumerate(QA, 1):
    qa_rows.append([Paragraph(f'{BOX}<br/><font size="7.5" color="{GREY.hexval()}">{i}</font>', CELLC), Paragraph(q, CELLB),
                    Paragraph(f'<font color="{AMBER.hexval()}">{t}</font>', st("hint", fontName="Body-I", fontSize=8.2, leading=10.4, spaceAfter=0)),
                    Paragraph(a, CELL)])
qt = Table(qa_rows, colWidths=[8 * mm, 58 * mm, 30 * mm, W - 96 * mm], repeatRows=1)
qt.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), NAVY), ("BACKGROUND", (2, 1), (2, -1), HexColor("#FFF8E6")),
                        ("BACKGROUND", (3, 1), (3, -1), HexColor("#EEF6F4")), ("LINEBEFORE", (3, 0), (3, -1), 1.6, TEAL),
                        ("GRID", (0, 0), (-1, -1), 0.4, RULE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("TOPPADDING", (0, 0), (-1, -1), 2.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.6)]))
S.append(qt)

# ================================================================ 12. PRACTICE GRID
S.append(PageBreak())
S += section(12, "Practice grid", "fill in, then check the answers below")
S.append(P("Classify each problem. Write the value in each box, then a one-word reason in the margin. "
           "These scenarios are not in the lecture, so they test understanding rather than memory.", BODY))
drills = ["Sudoku solver", "Robot vacuum cleaner in a new house", "Hospital delivery drone (2026 exam)", "Robot football (RoboCup)",
          "Face unlock on a phone", "Backgammon (dice game) program"]
grid = [[Paragraph(c, HEAD) for c in ["Problem", "Determ. / Stoch.", "Static / Dyn.", "Observ.", "Agents", "Known", "Epis. / Seq.", "Disc. / Cont."]]]
for dname in drills:
    grid.append([Paragraph(f"<b>{dname}</b>", CELL)] + [Paragraph("", CELL) for _ in range(7)])
gt = Table(grid, colWidths=[44 * mm] + [(W - 44 * mm) / 7] * 7, rowHeights=[None] + [30] * len(drills))
gt.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), NAVY), ("GRID", (0, 0), (-1, -1), 0.6, RULE), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
S += [gt, Spacer(1, 10)]
S.append(box("exam", "Short-answer practice (write in full sentences)", bullets([
    "<b>Q1</b> [4 marks] Explain, with an example each, the difference between symbolic and non-symbolic AI.",
    "<b>Q2</b> [3 marks] Explain why a planning algorithm that finds the optimal path may still fail in a dynamic world.",
    "<b>Q3</b> [7 marks] A hospital uses a drone to deliver medical supplies between buildings. Determine the characteristics of the problem.",
    "<b>Q4</b> [2 marks] \"Chess is stochastic because you cannot predict the opponent.\" Do you agree? Explain."])))
S.append(CondPageBreak(260))
S.append(P("Answers to the practice grid", H2))
dans = [["Problem", "Answers in D-S-O-A-K-E-D order, with the key reason"],
        ["Sudoku solver", "Deterministic, static, fully, single, known, <b>sequential</b> (each digit constrains later cells), discrete."],
        ["Robot vacuum, new house", "Stochastic (wheel slip, dirt appears), dynamic (people and pets move), partially (sees only nearby), single, <b>unknown</b> (new layout), sequential, continuous."],
        ["Hospital drone", "Stochastic (wind), dynamic, partially (obstacles hidden), single (multi if other drones share the airspace), partly unknown, sequential (battery used now limits later), continuous."],
        ["Robot football", "Stochastic, dynamic, partially (limited camera view), <b>multi-agent</b> (cooperative team-mates and competitive opponents), known rules, sequential, continuous."],
        ["Face unlock", "Deterministic (same image gives the same decision), static, fully (the photo is the whole input), single, known, <b>episodic</b> (each unlock is independent), continuous (pixel and lighting values; discrete if you count pixels)."],
        ["Backgammon", "<b>Stochastic</b> (dice: this time randomness does come from the environment), static, fully, multi, known, sequential, discrete."]]
S.append(table(dans, [40 * mm, W - 40 * mm], head_color=TEAL))
S.append(Spacer(1, 6))
S.append(box("tip", "Short-answer pointers", bullets([
    "<b>Q1</b>: explicit rules vs learned patterns; the fever rule vs a cat/dog neural network; add one strength and one weakness of each.",
    "<b>Q2</b>: \"time-consuming computation\": the search takes so long that the world changes and the plan becomes obsolete. Remedy: replan, or plan greedily.",
    "<b>Q3</b>: use the recipe from section 10 and the drone row above, with one justification per feature.",
    "<b>Q4</b>: disagree. The opponent makes chess <i>multi-agent</i>; the transitions are still deterministic. Contrast with backgammon, where dice make it stochastic."])))

# ================================================================ 13. SUMMARY
S.append(PageBreak())
S += section(13, "One-page summary", "pin this up")
L = [P("<b>Definitions</b>", H3)] + bullets([
    "<b>McCarthy</b>: the science and engineering of making intelligent machines.",
    "<b>Working definition</b>: making machines behave <i>as if</i> they had human intelligence.",
    "<b>AI effect</b>: once it works, it is no longer called AI."], s=SMALL) + \
    [P("<b>Four approaches</b>  (Think/Act × Human/Rational)", H3)] + bullets([
    "Cognitive modelling, laws of thought, <b>Turing test</b> (acting humanly), <b>rational agent</b> (acting rationally) " + STAR + ".",
    "Human-like is judged against people; optimal is judged against an ideal performance measure."], s=SMALL) + \
    [P("<b>Intelligence vs consciousness</b>", H3)] + bullets([
    "Intelligence = what a system can do. Consciousness = whether it experiences anything."], s=SMALL) + \
    [P("<b>Symbolic vs non-symbolic</b>", H3)] + bullets([
    "Symbolic: explicit rules, logic, search; understandable and debuggable; needs a formalisable domain.",
    "Non-symbolic: learned skills (NNs, RL); teach, teach, teach, then deploy; hard to debug; tested, not proved.",
    "AlphaGo = hybrid."], s=SMALL) + \
    [P("<b>Intelligent system</b>", H3)] + bullets([
    "Perception → cognition → action, in a loop with the environment.",
    "Data-driven (learn from examples) vs model-driven (explicit rules and model).",
    "PEAS: performance, environment, actuators, sensors."], s=SMALL)
R = [P("<b>D-SOAKED</b>  (easy side | hard side)", H3)] + bullets([
    "<b>D</b>eterministic | stochastic: can I predict the next state?",
    "<b>S</b>tatic | dynamic: does the world change while I think?",
    "<b>O</b>bservable fully | partially: can I see everything relevant?",
    "<b>A</b>gents single | multi: are others acting too?",
    "<b>K</b>nown | unknown: do I know the rules?",
    "<b>E</b>pisodic | sequential: does this action affect later ones?",
    "<b>D</b>iscrete | continuous: countable steps or smooth values?"], s=SMALL) + \
    [P("<b>Must-know classifications</b>", H3)] + bullets([
    "<b>Chess</b>: fully, multi, deterministic, <b>sequential</b>, static, discrete, known.",
    "<b>Watson</b> (lecture): fully, single, stochastic, episodic, static, discrete, unknown.",
    "<b>BigDog</b>: partially, single, stochastic, sequential, dynamic, continuous, unknown.",
    "<b>Taxi</b>: orange on every feature."], s=SMALL) + \
    [P("<b>Traps</b>", H3)] + bullets([
    "An opponent makes a game multi-agent, <b>not</b> stochastic.",
    "Known ≠ fully observable.",
    "Episodic is about whether moves depend on earlier moves, not whether matches are separate."], s=SMALL) + \
    [P("<b>Challenges</b>", H3)] + bullets(["Uncertainty, a dynamic world, time-consuming computation. Answer: bounded rationality (good enough, in time)."], s=SMALL) + \
    [P('<font color="#B83280"><b>The logic map</b></font>', H3)] + bullets([
    "Stochastic: expectimax, Bayes nets, MDPs. Multi-agent: minimax. Unknown: learning. Partially observable: belief state or model.",
    "Agent types: reflex, model-based, goal-based, utility-based, learning."], s=SMALL)
sum_t = Table([[L, R]], colWidths=[W / 2 - 3, W / 2 - 3])
sum_t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BACKGROUND", (0, 0), (0, 0), HexColor("#F3F6FA")),
                           ("BACKGROUND", (1, 0), (1, 0), HexColor("#EEF6F4")), ("LEFTPADDING", (0, 0), (-1, -1), 8),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                           ("LINEBEFORE", (0, 0), (0, 0), 3, NAVY), ("LINEBEFORE", (1, 0), (1, 0), 3, TEAL)]))
S += [sum_t, Spacer(1, 10), dsoaked_strip(), Spacer(1, 10)]
S.append(P("<b>Further reading.</b> Russell &amp; Norvig, <i>Artificial Intelligence: A Modern Approach</i>, 4th ed., Ch. 1 and Ch. 2 "
           "(sections 2.1-2.3) · UC Berkeley CS188 <i>Introduction to AI</i>, lectures 1-2 (ai.berkeley.edu) · Harvard CS50's "
           "<i>Introduction to AI with Python</i> (cs50.harvard.edu/ai) · Stanford HAI, <i>AI Index Report 2025</i> · "
           "A. M. Turing, \"Computing Machinery and Intelligence\", <i>Mind</i>, 1950 · J. Searle, \"Minds, Brains, and Programs\", <i>Behavioral and Brain Sciences</i>, 1980 · "
           "A. Newell &amp; H. Simon, \"Computer Science as Empirical Inquiry: Symbols and Search\", <i>CACM</i> 19(3), 1976 · H. Moravec, <i>Mind Children</i>, 1988 · "
           "C. Jones &amp; B. Bergen, \"Large Language Models Pass the Turing Test\", arXiv:2503.23674, 2025 · Regulation (EU) 2024/1689 (the AI Act).", TINY))

doc.build(S)
print("wrote", OUT)
