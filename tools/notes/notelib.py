# Shared layout helpers for the printable revision notes (A4).
# Used by tools/notes/build_weekNN_pdf.py. Week 1's builder predates this module and keeps its own copy.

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

# ---------------------------------------------------------------- fonts
LIB = "/usr/share/fonts/truetype/liberation/"
DJV = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("Body", LIB + "LiberationSans-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Body-B", LIB + "LiberationSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Body-I", LIB + "LiberationSans-Italic.ttf"))
pdfmetrics.registerFont(TTFont("Body-BI", LIB + "LiberationSans-BoldItalic.ttf"))
pdfmetrics.registerFont(TTFont("Sym", DJV + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("Sym-B", DJV + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Mono", LIB + "LiberationMono-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Mono-B", LIB + "LiberationMono-Bold.ttf"))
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

CODE = st("code", fontName="Mono", fontSize=7.9, leading=9.8, spaceAfter=0)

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



# ---------------------------------------------------------------- document, cover and legend
def make_doc(out, week_label, title, subject):
    def on_page(c, doc):
        c.saveState()
        c.setFont("Body", 7.6); c.setFillColor(GREY)
        if doc.page > 1:
            c.setStrokeColor(RULE); c.setLineWidth(0.6)
            c.line(16 * mm, A4[1] - 12 * mm, A4[0] - 16 * mm, A4[1] - 12 * mm)
            c.drawString(16 * mm, A4[1] - 10.5 * mm, "ICT 2210Y(3)  Artificial Intelligence: Principles and Techniques")
            c.drawRightString(A4[0] - 16 * mm, A4[1] - 10.5 * mm, week_label + "  ·  Revision notes")
            c.line(16 * mm, 11 * mm, A4[0] - 16 * mm, 11 * mm)
        c.drawCentredString(A4[0] / 2, 7 * mm, f"{doc.page}")
        c.restoreState()
    doc = BaseDocTemplate(out, pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm, topMargin=16 * mm, bottomMargin=15 * mm,
                          title=title, author="ICT 2210Y revision notes", subject=subject)
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=on_page)])
    return doc

class Cover(Flowable):
    def __init__(self, kicker, line1, line2, subtitle, credit):
        super().__init__(); self.k, self.l1, self.l2, self.sub, self.cr = kicker, line1, line2, subtitle, credit
    def wrap(self, aw, ah): self.w = aw; return aw, 150
    def draw(self):
        c = self.canv
        c.setFillColor(LIGHT); c.roundRect(0, 0, self.w, 150, 10, stroke=0, fill=1)
        c.setFillColor(NAVY); c.rect(0, 0, 8, 150, stroke=0, fill=1)
        c.setFont("Body-B", 10); c.setFillColor(TEAL); c.drawString(24, 124, self.k)
        c.setFont("Body-B", 27); c.setFillColor(NAVY); c.drawString(24, 90, self.l1); c.drawString(24, 60, self.l2)
        c.setFont("Body", 11); c.setFillColor(GREY); c.drawString(24, 36, self.sub)
        c.setFont("Body-I", 9); c.drawString(24, 16, self.cr)

LEGEND = {"def": "a definition to learn word for word", "lect": "what the lecturer stressed in class (slides and class notes)",
          "exam": "how it is asked and marked", "tip": "a memory aid or shortcut",
          "warn": "a mistake in the slides or class notes: do not copy it",
          "beyond": "extra material from AIMA, Berkeley, Harvard or Stanford",
          "deeper": "outside knowledge that explains <b>why</b>: the reasoning that links the topics together"}

def legend_table():
    keys = list(LEGEND)
    rows = [[Paragraph(f'<font name="Body-B" color="{KIND[k][0].hexval()}">{KIND[k][2]}</font>', CELL), Paragraph(LEGEND[k], CELL)] for k in keys]
    t = Table(rows, colWidths=[62 * mm, W - 62 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, i), (0, i), KIND[k][1]) for i, k in enumerate(keys)]
                          + [("LINEBEFORE", (0, i), (0, i), 4, KIND[k][0]) for i, k in enumerate(keys)]
                          + [("GRID", (1, 0), (1, -1), 0.4, RULE), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                             ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return t

def toc_table(items):
    t = Table([[Paragraph(f'<font name="Body-B" color="{NAVY.hexval()}">{a}</font>', CELL), Paragraph(b, CELL)] for a, b in items],
              colWidths=[10 * mm, W - 10 * mm])
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.3, RULE), ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]))
    return t

def qa_table(QA):
    rows = [[Paragraph("", HEAD), Paragraph("Question", HEAD), Paragraph("Hint", HEAD), Paragraph("Answer (cover this)", HEAD)]]
    hint = st("hint", fontName="Body-I", fontSize=8.2, leading=10.4, spaceAfter=0)
    for i, (q, t, a) in enumerate(QA, 1):
        rows.append([Paragraph(f'{BOX}<br/><font size="7.5" color="{GREY.hexval()}">{i}</font>', CELLC), Paragraph(q, CELLB),
                     Paragraph(f'<font color="{AMBER.hexval()}">{t}</font>', hint), Paragraph(a, CELL)])
    t = Table(rows, colWidths=[8 * mm, 58 * mm, 30 * mm, W - 96 * mm], repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), NAVY), ("BACKGROUND", (2, 1), (2, -1), HexColor("#FFF8E6")),
                           ("BACKGROUND", (3, 1), (3, -1), HexColor("#EEF6F4")), ("LINEBEFORE", (3, 0), (3, -1), 1.6, TEAL),
                           ("GRID", (0, 0), (-1, -1), 0.4, RULE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("TOPPADDING", (0, 0), (-1, -1), 2.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.6)]))
    return t

def summary_table(L, R):
    t = Table([[L, R]], colWidths=[W / 2 - 3, W / 2 - 3])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BACKGROUND", (0, 0), (0, 0), HexColor("#F3F6FA")),
                           ("BACKGROUND", (1, 0), (1, 0), HexColor("#EEF6F4")), ("LEFTPADDING", (0, 0), (-1, -1), 8),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                           ("LINEBEFORE", (0, 0), (0, 0), 3, NAVY), ("LINEBEFORE", (1, 0), (1, 0), 3, TEAL)]))
    return t

def inner_w(): return W - 18   # usable width of a table placed inside a box()



# ---------------------------------------------------------------- code listings and graphs
def code_block(src):
    """A grey, monospaced listing. Leading spaces are kept; text is XML-escaped here."""
    from reportlab.platypus import XPreformatted
    esc = src.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = Table([[XPreformatted(esc, CODE)]], colWidths=[W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), HexColor("#F4F6F8")), ("BOX", (0, 0), (-1, -1), 0.6, RULE),
                           ("LEFTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return t

def graph(width, height, pos, edges, directed=True, path=None, start=None, goals=(), r=10, x0=0, y0=0, sx=1.0, sy=1.0,
          path_col=None, d=None, label_size=7.4, node_fill=None):
    """Draw a node-link graph. pos: {name: (x, y)}; edges: [(u, v, cost or None)].
    Opposite arcs (u->v and v->u) are drawn side by side. path: list of nodes to highlight."""
    import math
    d = d or Drawing(width, height)
    path_col = path_col or HexColor("#3C8D3A")
    P_ = lambda n: (x0 + pos[n][0] * sx, y0 + pos[n][1] * sy)
    on_path = set(zip(path, path[1:])) if path else set()
    pairs = {(u, v) for u, v, _ in edges}
    for u, v, w in edges:
        (x1, y1), (x2, y2) = P_(u), P_(v)
        L = math.hypot(x2 - x1, y2 - y1) or 1; ux, uy = (x2 - x1) / L, (y2 - y1) / L
        off = 3.2 if (v, u) in pairs else 0
        nx_, ny_ = -uy * off, ux * off
        a = (x1 + ux * r + nx_, y1 + uy * r + ny_); b = (x2 - ux * (r + 1) + nx_, y2 - uy * (r + 1) + ny_)
        hot = (u, v) in on_path or (not directed and (v, u) in on_path)
        col = path_col if hot else HexColor("#7D8896"); wd = 2.4 if hot else 1
        if directed: arrow(d, a[0], a[1], b[0], b[1], col, w=wd, head=5.5)
        else: d.add(Line(a[0], a[1], b[0], b[1], strokeColor=col, strokeWidth=wd))
        if w is not None:
            mx, my = (a[0] + b[0]) / 2 + nx_ * 2.4, (a[1] + b[1]) / 2 + ny_ * 2.4
            px, py = -uy, ux
            if off == 0: mx, my = mx + px * 6, my + py * 6
            d.add(Rect(mx - 6.5, my - 4.6, 13, 9.2, fillColor=colors.white, strokeColor=None))
            d.add(String(mx, my - 2.6, str(w), fontName="Body-B" if hot else "Body", fontSize=label_size,
                         fillColor=path_col if hot else GREY, textAnchor="middle"))
    for n in pos:
        x, y = P_(n)
        if node_fill and n in node_fill: fill = node_fill[n]
        elif n == start: fill = HexColor("#FFF5DD")
        elif n in goals: fill = HexColor("#E2F3DF")
        else: fill = HexColor("#EAF1FB")
        d.add(Circle(x, y, r, fillColor=fill, strokeColor=NAVY, strokeWidth=1.1))
        d.add(String(x, y - 3.4, n, fontName="Body-B", fontSize=9 if len(n) < 3 else 6.6, textAnchor="middle"))
    return d
