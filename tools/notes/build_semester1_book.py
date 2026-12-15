# Builds the printable, double-sided Semester 1 revision book (weeks 1-10) from the per-week PDFs.
# Run from the repo root AFTER the week builders:  python3 -I tools/notes/build_semester1_book.py
#
# Made for duplex (front-and-back) printing on A4, flip on the long edge:
#   * page 1 is the book cover (a right-hand page), page 2 the contents and printing instructions;
#   * every week starts on a right-hand (odd) page: a week with an odd number of pages is followed by a blank page,
#     so no week ever shares a sheet of paper with the next one (you can pull out or reorder single weeks);
#   * book page numbers sit on the OUTER corner (right on odd pages, left on even pages), as in a printed book;
#   * a week tab on the outer edge steps down the page week by week, so the weeks can be found on the edge of the stack;
#   * PDF bookmarks for every week.
# The week pages themselves are not changed (their own page number stays centred in the footer).

import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from notelib import *   # noqa: F401,F403  (fonts, colours, A4, mm)
from reportlab.pdfgen import canvas
from pypdf import PdfReader, PdfWriter

WEEKS = [("week-01-ai-introduction", "Week01_AI_Introduction_Revision.pdf", "AI introduction and problem characteristics"),
         ("week-02-representation-and-problem-solving", "Week02_Problem_Formulation_Revision.pdf", "Problem formulation and representation"),
         ("week-03-uninformed-search", "Week03_Uninformed_Search_Revision.pdf", "Uninformed search: BFS, DFS, IDS, UCS"),
         ("week-04-heuristic-search", "Week04_Heuristic_Search_Revision.pdf", "Heuristic search: greedy, A*, beam"),
         ("week-05-adversarial-search", "Week05_Adversarial_Search_Revision.pdf", "Adversarial search: minimax, alpha-beta, expectimax"),
         ("week-06-dynamic-programming", "Week06_Distances_and_DP_Revision.pdf", "Distance measures and dynamic programming"),
         ("week-07-logical-representation", "Week07_Logic_Representation_Revision.pdf", "Propositional and first-order logic"),
         ("week-08-logical-reasoning", "Week08_Inference_and_Resolution_Revision.pdf", "Inference, resolution and expert systems"),
         ("week-09-knowledge-representation", "Week09_Knowledge_Representation_Revision.pdf", "Knowledge representation: nets, frames, rules"),
         ("week-10-probabilistic-reasoning", "Week10_Bayesian_Networks_Revision.pdf", "Probabilistic reasoning and Bayesian networks")]
SEM = os.path.join(ROOT, "semester-1")
OUT = os.path.join(SEM, "Semester1_Weeks01-10_Revision_Book.pdf")
TMP = os.path.join(SEM, ".book_overlay.pdf")
PW, PH = A4
TABC = [HexColor(c) for c in ("#DCE8F5", "#DDF0DA", "#FFF1D6", "#FBE3E3", "#EAE2F8", "#D9F0EE", "#FCE4F1", "#E8EDF2", "#FFF5E0", "#E0EEF9")]
FRONT = 2                                     # cover + contents

readers = [PdfReader(os.path.join(SEM, d, f)) for d, f, _ in WEEKS]
plan = []                                     # (book page number 1-based, kind, week index, page index in week)
start = {}
n = FRONT
for w, rd in enumerate(readers):
    assert n % 2 == 0, "a week must start on an odd page"
    start[w] = n + 1
    for i in range(len(rd.pages)):
        n += 1; plan.append((n, "week", w, i))
    if len(rd.pages) % 2:
        n += 1; plan.append((n, "blank", w, None))
TOTAL = n
if TOTAL % 2: TOTAL += 1; plan.append((TOTAL, "blank", len(WEEKS) - 1, None))
assert all(start[w] % 2 == 1 for w in start) and TOTAL % 2 == 0

# ---------------------------------------------------------------- front matter + overlays, drawn with reportlab
c = canvas.Canvas(TMP, pagesize=A4)
def tab(c, w, odd):
    th, tw, top = 20 * mm, 7.5 * mm, 26 * mm
    y = PH - top - w * (th + 3.6 * mm) - th
    x = PW - tw - 5.5 * mm if odd else 5.5 * mm          # 5.5 mm from the edge: inside most printers' printable area
    c.setFillColor(TABC[w % len(TABC)]); c.setStrokeColor(NAVY); c.setLineWidth(0.6)
    c.roundRect(x, y, tw, th, 2 * mm, stroke=1, fill=1)
    c.saveState(); c.translate(x + tw / 2 + 2.6, y + th / 2); c.rotate(90)
    c.setFillColor(NAVY); c.setFont("Body-B", 8.4); c.drawCentredString(0, 0, f"WEEK {w + 1}"); c.restoreState()
def pnum(c, p):
    c.setFont("Body-B", 8.2); c.setFillColor(NAVY)
    if p % 2: c.drawRightString(PW - 16 * mm, 7 * mm, f"Book page {p}")
    else: c.drawString(16 * mm, 7 * mm, f"Book page {p}")

# page 1: cover
c.setFillColor(LIGHT); c.roundRect(16 * mm, PH - 140 * mm, PW - 32 * mm, 110 * mm, 12, stroke=0, fill=1)
c.setFillColor(NAVY); c.rect(16 * mm, PH - 140 * mm, 3 * mm, 110 * mm, stroke=0, fill=1)
c.setFont("Body-B", 12); c.setFillColor(TEAL); c.drawString(28 * mm, PH - 48 * mm, "ICT 2210Y(3)  ·  UNIVERSITY OF MAURITIUS  ·  2026-2027")
c.setFont("Body-B", 34); c.setFillColor(NAVY)
c.drawString(28 * mm, PH - 70 * mm, "Artificial Intelligence:"); c.drawString(28 * mm, PH - 84 * mm, "Principles and Techniques")
c.setFont("Body", 15); c.setFillColor(GREY); c.drawString(28 * mm, PH - 100 * mm, "Semester 1 revision book  ·  Weeks 1 to 10")
c.setFont("Body-I", 10); c.drawString(28 * mm, PH - 112 * mm, "Lecture slides, tutorials and past papers, with every worked answer computed and checked.")
c.drawString(28 * mm, PH - 120 * mm, "Outside sources: AIMA (Russell and Norvig) and course material from Berkeley, Stanford and Harvard.")
y = PH - 160 * mm
c.setFont("Body-B", 11); c.setFillColor(NAVY); c.drawString(16 * mm, y, "Inside")
y -= 8 * mm
for w, (_, _, topic) in enumerate(WEEKS):
    c.setFillColor(TABC[w]); c.roundRect(16 * mm, y - 2.2 * mm, 16 * mm, 6.4 * mm, 1.5 * mm, stroke=0, fill=1)
    c.setFillColor(NAVY); c.setFont("Body-B", 8.6); c.drawCentredString(24 * mm, y, f"Week {w + 1}")
    c.setFillColor(colors.black); c.setFont("Body", 10); c.drawString(36 * mm, y, topic)
    y -= 8.4 * mm
c.setFont("Body-I", 8.4); c.setFillColor(GREY)
c.drawString(16 * mm, 16 * mm, f"{TOTAL} pages = {TOTAL // 2} sheets of A4, printed on both sides.")
c.showPage()

# page 2: contents and printing instructions
c.setFont("Body-B", 18); c.setFillColor(NAVY); c.drawString(16 * mm, PH - 28 * mm, "Contents")
y = PH - 42 * mm
c.setFillColor(NAVY); c.rect(16 * mm, y - 2.5 * mm, PW - 32 * mm, 7.5 * mm, stroke=0, fill=1)
c.setFillColor(colors.white); c.setFont("Body-B", 9)
for x, t in ((19, "Week"), (40, "Topic"), (150, "Pages"), (172, "Book pages")): c.drawString(x * mm, y, t)
y -= 9 * mm
for w, (_, _, topic) in enumerate(WEEKS):
    npg = len(readers[w].pages); last = start[w] + npg - 1
    c.setFillColor(TABC[w]); c.rect(16 * mm, y - 2.8 * mm, PW - 32 * mm, 8 * mm, stroke=0, fill=1)
    c.setFillColor(NAVY); c.setFont("Body-B", 9.6); c.drawString(19 * mm, y, f"{w + 1}")
    c.setFillColor(colors.black); c.setFont("Body", 9.6); c.drawString(40 * mm, y, topic)
    c.drawString(150 * mm, y, f"{npg}" + (" + 1 blank" if npg % 2 else ""))
    c.setFont("Body-B", 9.6); c.drawString(172 * mm, y, f"{start[w]}-{last}")
    y -= 9 * mm
y -= 4 * mm
box_top = y
lines = [("Body-B", "Printing this book (A4, double-sided)"),
         ("Body", "•  Print on both sides, \"flip on long edge\" (the default duplex setting)."),
         ("Body", "•  Scale: \"Actual size\" / 100%. Do not use \"Fit to page\": it shrinks the margins and the small print."),
         ("Body", "•  Print all pages, including the blank ones: they keep every week starting on a front (right-hand) page."),
         ("Body", "•  Colour is optional. Every box also has a printed label, so greyscale loses no information."),
         ("Body", "•  Each week fills whole sheets, so one week can be reprinted or removed without disturbing the others."),
         ("Body", "•  Margins are 16 mm on both sides: room for a hole punch or staples on the left of the front pages."),
         ("Body-B", "Finding your way"),
         ("Body", "•  The coloured WEEK tab on the outer edge moves down the page week by week: flick the edge of the stack."),
         ("Body", "•  \"Book page\" (outer corner) counts through the whole book; the centred number is the page within the week."),
         ("Body", "•  In each week, the practice problems sit on one page and their answers on the next: cover the answers and test yourself."),
         ("Body", "•  Every number in these notes is recomputed by the code in tools/notes and checked in tools/verify_sources.py.")]
h = len(lines) * 6.2 * mm + 6 * mm
c.setFillColor(HexColor("#FFF5E0")); c.setStrokeColor(AMBER); c.setLineWidth(0.8)
c.roundRect(16 * mm, box_top - h, PW - 32 * mm, h, 3 * mm, stroke=1, fill=1)
yy = box_top - 7 * mm
for font, t in lines:
    c.setFont(font, 10 if font == "Body-B" else 9); c.setFillColor(NAVY if font == "Body-B" else colors.black)
    c.drawString(20 * mm, yy, t); yy -= 6.2 * mm
pnum(c, 2); c.showPage()

# overlays for every later page: tab + book page number (blank pages get a note instead of a tab)
for p, kind, w, i in plan:
    if kind == "week": tab(c, w, p % 2 == 1)
    else:
        c.setFont("Body-I", 9); c.setFillColor(GREY)
        c.drawCentredString(PW / 2, PH / 2, f"This page is intentionally left blank, so that Week {w + 2} starts on a front page."
                            if w + 1 < len(WEEKS) else "This page is intentionally left blank.")
    pnum(c, p); c.showPage()
c.save()

# ---------------------------------------------------------------- merge
ov = PdfReader(TMP); out = PdfWriter()
out.add_page(ov.pages[0]); out.add_page(ov.pages[1])
for k, (p, kind, w, i) in enumerate(plan):
    if kind == "week":
        pg = readers[w].pages[i]; pg.merge_page(ov.pages[FRONT + k]); out.add_page(pg)
    else:
        out.add_page(ov.pages[FRONT + k])
assert len(out.pages) == TOTAL
out.add_outline_item("Cover", 0); out.add_outline_item("Contents and printing", 1)
for w, (_, _, topic) in enumerate(WEEKS):
    out.add_outline_item(f"Week {w + 1}: {topic}", start[w] - 1)
out.add_metadata({"/Title": "ICT 2210Y(3) Semester 1 revision book, weeks 1-10", "/Author": "ICT 2210Y revision notes"})
out.page_layout = "/TwoPageRight"              # viewers show it as spreads: cover alone, then 2-3, 4-5, ...
with open(OUT, "wb") as fh: out.write(fh)
os.remove(TMP)
print("wrote", OUT, "|", TOTAL, "pages =", TOTAL // 2, "sheets | week starts:", [start[w] for w in range(len(WEEKS))])
