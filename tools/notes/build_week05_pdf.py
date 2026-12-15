# Builds the printable Week 5 revision notes (A4 PDF): adversarial search (minimax, alpha-beta, expectimax).
# Run from the repo root:  python3 -I tools/notes/build_week05_pdf.py
# Every tree value, alpha/beta bound and pruned branch is computed by the game-tree code in this file and checked
# (assert) against the results recorded in tools/verify_sources.py ("MINIMAX", "LECTURE: Search III", "TUTORIAL 3",
# "MINIMAX TUTORIAL", "CLASS TEST 1", "FINAL EXAM", "LAB 5", "WEEK 5 NOTES").

import os, sys, math
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from notelib import *   # noqa: F401,F403
from reportlab.graphics.shapes import Polygon, Circle

OUT = os.path.join(ROOT, "semester-1", "week-05-adversarial-search", "Week05_Adversarial_Search_Revision.pdf")
GREEN = HexColor("#3C8D3A")
INF = float("inf")
MAXF, MAXS = HexColor("#E3ECF7"), NAVY          # MAX node fill / stroke
MINF, MINS = HexColor("#FBE4E1"), RED           # MIN node fill / stroke
CHF, CHS = HexColor("#FFF3D6"), AMBER           # chance node
PRUNE = HexColor("#A0A7B1")
SCISSORS = sym("✂")
CEIL_L, CEIL_R = sym("⌈"), sym("⌉")
FLOOR_L, FLOOR_R = sym("⌊"), sym("⌋")

# ================================================================ game-tree engine
class Ch:
    """Chance node in a tree spec, with explicit probabilities (default: equal)."""
    def __init__(self, kids, probs=None):
        self.kids = kids; self.probs = probs or [Fr(1, len(kids))] * len(kids)
class Lb:
    """Give a node of a tree spec a name (shown on the figure)."""
    def __init__(self, name, sub): self.name, self.sub = name, sub

class Nd:
    def __init__(self, kind, depth):
        self.kind, self.depth, self.kids, self.val, self.prob, self.name = kind, depth, [], None, None, None
        self.state = "new"; self.cut = False; self.cut_from = None; self.abv = None; self.alpha = self.beta = None
        self.a_in = self.b_in = None; self.bnd = None

def build(spec, cycle=("max", "min"), depth=0):
    name = None
    if isinstance(spec, Lb): name, spec = spec.name, spec.sub
    if isinstance(spec, Ch):
        n = Nd("chance", depth); n.kids = [build(c, cycle, depth + 1) for c in spec.kids]
        for k, p in zip(n.kids, spec.probs): k.prob = p
    elif isinstance(spec, list):
        n = Nd(cycle[depth % len(cycle)], depth); n.kids = [build(c, cycle, depth + 1) for c in spec]
        if n.kind == "chance":
            for k in n.kids: k.prob = Fr(1, len(n.kids))
    else:
        n = Nd("leaf", depth); n.val = spec
    n.name = name
    minimax(n)
    return n

def minimax(n):
    if n.kind == "leaf": n.mm = n.val; return n.val
    vals = [minimax(c) for c in n.kids]
    if n.kind == "max": n.mm = max(vals)
    elif n.kind == "min": n.mm = min(vals)
    elif n.kind == "chance": n.mm = sum(c.prob * v for c, v in zip(n.kids, vals))
    else: n.mm = max(vals, key=lambda u: u[int(n.kind[1])])     # generalised: "g0", "g1", "g2"
    return n.mm

def walk(n):
    yield n
    for c in n.kids: yield from walk(c)
def leaves(n): return [x for x in walk(n) if x.kind == "leaf"]

def mark(n, state):
    for x in walk(n): x.state = state

def alphabeta(n, a=-INF, b=INF, order=None):
    """Alpha-beta as in the lecture and AIMA: a MAX node cuts when v >= beta, a MIN node when v <= alpha
    (the test comes before alpha/beta are updated). Records the final alpha/beta of every explored node."""
    n.state = "read"; n.a_in, n.b_in = a, b
    n.bnd = None
    if n.kind == "leaf":
        if order is not None: order.append(n)
        n.abv = n.val; return n.val
    mx = n.kind == "max"; v = -INF if mx else INF
    for i, c in enumerate(n.kids):
        x = alphabeta(c, a, b, order)
        if mx:
            v = max(v, x)
            if v >= b: n.cut = True
            else: a = max(a, v)
        else:
            v = min(v, x)
            if v <= a: n.cut = True
            else: b = min(b, v)
        if n.cut and i + 1 == len(n.kids): n.cut = False   # the test fired on the last child: nothing left to prune, value exact
        if n.cut:
            n.cut_from = i + 1
            for r in n.kids[i + 1:]: mark(r, "pruned")
            break
    n.abv, n.alpha, n.beta = v, a, b
    # is the value exact or only a bound? A cut node gives a bound; so does a node whose value comes only from bound children
    if n.cut: n.bnd = "≥" if mx else "≤"
    else:
        att = [c for c in n.kids if c.state == "read" and c.abv == v]
        n.bnd = att[0].bnd if all(c.bnd for c in att) else None
    return v

def run_ab(root):
    for x in walk(root): x.state = "new"; x.cut = False; x.cut_from = None
    order = []; v = alphabeta(root, order=order)
    return v, order

def autoname(root, start="A"):
    """Name the internal nodes A, B, C ... in breadth-first order (unless already named)."""
    q, k = [root], ord(start)
    while q:
        n = q.pop(0)
        if n.kind != "leaf" and n.name is None: n.name = chr(k); k += 1
        q += n.kids

def fv(x):
    if isinstance(x, tuple): return "(" + ",".join(str(t) for t in x) + ")"
    if x == INF: return "∞"
    if x == -INF: return "−∞"
    if isinstance(x, Fr): x = float(x) if x.denominator != 1 else int(x)
    if isinstance(x, float) and x.is_integer(): x = int(x)
    s = f"{x:g}" if isinstance(x, float) else str(x)
    return s.replace("-", "−")
def ab_text(n):
    """Value shown for an explored node: a bound if the node itself was cut."""
    if n.kind == "leaf": return fv(n.val)
    return (n.bnd or "") + fv(n.abv)

# ================================================================ game-tree drawing
def tree_fig(root, mode="mm", width=None, lh=38, ann=False, names=False, leaf_w=15, r=9, fs=7.6, pv=True, top=14, ann_side=None):
    """mode: 'q' (question: leaves only), 'mm' (minimax values, principal variation green),
    'ab' (alpha-beta: bounds, pruned branches dashed grey with a red cut mark, optional [alpha, beta] labels)."""
    width = width or W
    L = leaves(root); depth = max(x.depth for x in walk(root))
    sp = (width - 20) / len(L)
    for i, lf in enumerate(L): lf.x = 10 + (i + 0.5) * sp
    def place(n):
        if n.kind != "leaf":
            for c in n.kids: place(c)
            n.x = (n.kids[0].x + n.kids[-1].x) / 2
    place(root)
    H = depth * lh + top + 24
    for x in walk(root): x.y = H - top - x.depth * lh
    d = Drawing(width, H)
    # principal-variation edges
    green = set()
    if mode == "mm" and pv:
        n = root
        while n.kind not in ("leaf",):
            if n.kind == "chance": break
            c = next(c for c in n.kids if c.mm == n.mm); green.add((id(n), id(c))); n = c
            if n.kind == "chance": break
    if mode == "ab" and pv:
        c = next((c for c in root.kids if c.state == "read" and not c.cut and c.abv == root.abv), None)
        if c is None: c = next(c for c in root.kids if c.state == "read" and c.abv == root.abv)
        green.add((id(root), id(c)))
    def top_y(n):
        return n.y + (r if n.kind in ("max", "g0", "g1", "g2") else r * 0.8 if n.kind == "min" else r if n.kind == "chance" else 6)
    def bot_y(n):
        return n.y - (r * 0.8 if n.kind in ("max", "g0", "g1", "g2") else r if n.kind == "min" else r if n.kind == "chance" else 6)
    # edges
    for n in walk(root):
        for i, c in enumerate(n.kids):
            x1, y1, x2, y2 = n.x, bot_y(n), c.x, top_y(c)
            pr = mode == "ab" and c.state == "pruned"
            col = GREEN if (id(n), id(c)) in green else (PRUNE if pr else GREY)
            ln = Line(x1, y1, x2, y2, strokeColor=col, strokeWidth=2.2 if col == GREEN else 0.8)
            if pr: ln.strokeDashArray = [2, 2]
            d.add(ln)
            if c.prob is not None:
                mx_, my_ = x1 + (x2 - x1) * 0.45, y1 + (y2 - y1) * 0.45
                t = str(c.prob)
                d.add(Rect(mx_ - 2.2 * len(t) - 1, my_ - 3, 4.4 * len(t) + 2, 8, fillColor=colors.white, strokeColor=None))
                d.add(String(mx_, my_ - 1.5, t, fontName="Body-B", fontSize=6.4, fillColor=AMBER, textAnchor="middle"))
            if mode == "ab" and n.cut and i == n.cut_from:
                mx_, my_ = x1 + (x2 - x1) * 0.5, y1 + (y2 - y1) * 0.5
                for o in (-1.6, 1.6):
                    d.add(Line(mx_ - 4 + o, my_ - 3, mx_ + 4 + o, my_ + 3, strokeColor=RED, strokeWidth=1.3))
    # nodes
    for n in walk(root):
        pr = mode == "ab" and n.state == "pruned"
        x, y = n.x, n.y
        if n.kind == "leaf":
            txt = fv(n.val); w = max(leaf_w, 4.6 * len(txt) + 4)
            d.add(Rect(x - w / 2, y - 6, w, 12, fillColor=colors.white if not pr else HexColor("#F2F3F5"),
                       strokeColor=PRUNE if pr else GREY, strokeWidth=0.7))
            d.add(String(x, y - 3, txt, fontName="Body-B" if not pr else "Body", fontSize=fs - 0.4, fillColor=PRUNE if pr else colors.black,
                         textAnchor="middle"))
            continue
        if n.kind in ("max", "g0", "g1", "g2"):
            fill, stroke = MAXF, MAXS
            if n.kind == "g1": fill, stroke = HexColor("#E2F3EC"), TEAL
            if n.kind == "g2": fill, stroke = HexColor("#FFF3D6"), AMBER
            pts = [x, y + r, x - r * 1.15, y - r * 0.8, x + r * 1.15, y - r * 0.8]; ty = y - r * 0.55
        elif n.kind == "min":
            fill, stroke = MINF, MINS; pts = [x, y - r, x - r * 1.15, y + r * 0.8, x + r * 1.15, y + r * 0.8]; ty = y - 0.5
        else:
            fill, stroke = CHF, CHS; pts = None; ty = y - 2.6
        if pr: fill, stroke = HexColor("#F2F3F5"), PRUNE
        if pts: d.add(Polygon(pts, fillColor=fill, strokeColor=stroke, strokeWidth=1.1))
        else: d.add(Circle(x, y, r, fillColor=fill, strokeColor=stroke, strokeWidth=1.1))
        txt = ""
        if mode == "mm": txt = fv(n.mm)
        elif mode == "ab" and n.state == "read": txt = ab_text(n)
        if txt:
            big = len(txt) > 3 or isinstance(n.mm, tuple)
            if isinstance(n.mm, tuple):
                d.add(String(x + r * 1.3, y - 3, txt, fontName="Body-B", fontSize=fs - 0.6, fillColor=stroke))
            else:
                d.add(String(x, ty, txt, fontName="Body-B", fontSize=fs - (1.4 if big else 0), fillColor=colors.black, textAnchor="middle"))
        if names and n.name:
            d.add(String(x - r * 1.25, y + r * 0.55, n.name, fontName="Body-B", fontSize=7, fillColor=GREY, textAnchor="end"))
        if mode == "ab" and ann and n.state == "read":
            side = ann_side(n) if ann_side else "r"
            t = f"[{fv(n.alpha)}, {fv(n.beta)}]"
            if side == "r": d.add(String(x + r * 1.3, y - 2.5, t, fontName="Body", fontSize=6.3, fillColor=PURPLE))
            else: d.add(String(x - r * 1.3, y - 2.5, t, fontName="Body", fontSize=6.3, fillColor=PURPLE, textAnchor="end"))
    return d

def fig(drawing, caption): return KeepTogether([drawing, P(caption, CAP)])

def tree_legend(ab=False):
    d = Drawing(W, 18); x = 4
    def tri(x, up, fill, stroke):
        r = 6
        pts = [x, 9 + r, x - r, 9 - r * 0.7, x + r, 9 - r * 0.7] if up else [x, 9 - r * 0.9, x - r, 9 + r * 0.7, x + r, 9 + r * 0.7]
        d.add(Polygon(pts, fillColor=fill, strokeColor=stroke, strokeWidth=1))
    tri(x + 6, True, MAXF, MAXS); d.add(String(x + 16, 6, "MAX node", fontName="Body", fontSize=7.6)); x += 66
    tri(x + 6, False, MINF, MINS); d.add(String(x + 16, 6, "MIN node", fontName="Body", fontSize=7.6)); x += 64
    d.add(Circle(x + 6, 9, 6, fillColor=CHF, strokeColor=CHS)); d.add(String(x + 16, 6, "chance node", fontName="Body", fontSize=7.6)); x += 76
    d.add(Rect(x, 4, 12, 10, fillColor=colors.white, strokeColor=GREY)); d.add(String(x + 16, 6, "leaf (utility)", fontName="Body", fontSize=7.6)); x += 74
    d.add(Line(x, 9, x + 16, 9, strokeColor=GREEN, strokeWidth=2.2)); d.add(String(x + 20, 6, "best move", fontName="Body", fontSize=7.6)); x += 66
    if ab:
        ln = Line(x, 9, x + 16, 9, strokeColor=PRUNE, strokeWidth=0.8); ln.strokeDashArray = [2, 2]; d.add(ln)
        for o in (-1.6, 1.6): d.add(Line(x + 4 + o, 6, x + 12 + o, 12, strokeColor=RED, strokeWidth=1.3))
        d.add(String(x + 20, 6, "pruned (cut here)", fontName="Body", fontSize=7.6)); x += 90
        d.add(String(x, 6, "[α, β] final bounds", fontName="Body", fontSize=7.6, fillColor=PURPLE))
    return d

def ab_table(root, head_color=TEAL):
    """One row per explored internal node, in the order the search FINISHES them."""
    fin = []
    def rec(n):
        if n.kind == "leaf" or n.state != "read": return
        for c in n.kids: rec(c)
        fin.append(n)
    rec(root)
    rows = [["Node", "Type", "[α, β] passed in", "Children read", "Value", "Final [α, β]", "Cut?"]]
    for n in fin:
        kids = ", ".join(ab_text(c) if c.kind == "leaf" else (f"{c.name} {c.bnd} {fv(c.abv)}" if c.bnd else f"{c.name} = {fv(c.abv)}")
                         for c in n.kids if c.state == "read")
        cut = "-"
        if n.cut:
            skipped = [c for c in n.kids[n.cut_from:]]
            what = ", ".join(c.name if c.name else fv(c.val) if c.kind == "leaf" else "subtree" for c in skipped)
            cut = (f"{fv(n.abv)} ≥ β = {fv(n.beta)}" if n.kind == "max" else f"{fv(n.abv)} ≤ α = {fv(n.alpha)}") + f": skip {what}"
        rows.append([n.name or "", n.kind.upper(), f"[{fv(n.a_in)}, {fv(n.b_in)}]", kids, ab_text(n), f"[{fv(n.alpha)}, {fv(n.beta)}]", cut])
    data = [[Paragraph(c, HEAD) for c in rows[0]]] + [[Paragraph(str(c), CELLB if j in (0, 4) else CELL) for j, c in enumerate(r)] for r in rows[1:]]
    return table(data, [12 * mm, 14 * mm, 25 * mm, 45 * mm, 14 * mm, 22 * mm, W - 132 * mm], head_color=head_color, head=True)

# ================================================================ the trees (numbers as in the sources)
LECT = [Lb("B", [3, 12, 8]), Lb("C", [2, 4, 6]), Lb("D", [14, 5, 2])]
MMEX = [[[4, 3], [6, 2]], [[2, 1], [9, 5], [3, 1]], [[5, 4], [7, 5]]]
EX1 = [Lb("a", [Lb("b", 10), Lb("c", 8)]), Lb("d", [Lb("e", 4), Lb("f", 50)])]
EX2 = [Lb("a", [Lb("b", [Lb("c", 10), Lb("d", 6)]), Lb("e", [Lb("f", 100), Lb("g", 8)])]),
       Lb("h", [Lb("i", [Lb("j", 1), Lb("k", 2)]), Lb("l", [Lb("m", 20), Lb("n", 4)])])]
BIG = [[[[4, 3, 5], [2, 1]], [[4, 2, 3]], [[5, 4], [7], [3, 2]]],
       [[[1, 4, 0]], [[5, 3], [0]], [[2, 7, 4], [3, 6], [5, 3, 1]]]]
TQ1 = [[[4, 13], [2, 10], 16], [[1, 9, 6], 12], [[10, 8, 2], [7, 4]]]
TQ2 = [[[0, 8, 6], [7, 11, 5], [1, 4, 6]], [[4, 1, 3], [3, 1, 7], [5, 1, 3]], [[3, 2, 0], [4, 9, 9], [5, 9, 10]]]
HAND = [[[4, 6], [7, 9]], [[1, 2], [0, 1]], [[8, 1], [9, 2]]]
EXAM = [[[4, 13], [[5, 10], 11], 16], [[[1, 8], 9, [6, 12]], 12], [[10, 8, [2, 5, 7]], [7, 4]]]
GEN = [[[(1, 1, 6), (0, 0, 7)], [(9, 9, 0), (8, 8, 1)]], [[(9, 9, 0), (7, 7, 2)], [(0, 0, 8), (0, 0, 7)]]]
EXPM = [Lb("Left", Ch([12, 8, 4], [Fr(1, 4), Fr(1, 4), Fr(1, 2)])), Lb("Center", Ch([8, 6])), Lb("Right", Ch([12, 6], [Fr(1, 3), Fr(2, 3)]))]
ORION = [[[4, 8], [9, 3]], [[2, -2], [9, -1]]]
Q6 = [[[[3, 5], [6, 9]], [[1, 2], [0, -1]]], [[[8, 4], [7, 7]], [[2, 6], [5, 3]]]]

def score(dice):
    s = sum(dice); a = sorted(dice)
    sp = 15 if a[0] == a[2] else 10 if (a[0] == a[1] or a[1] == a[2]) else 7 if a in ([1, 2, 3], [2, 3, 4]) else 0
    return max(sp, s)
ROLL = (1, 2, 4)
DICE_OUT = [[score(ROLL[:k] + (x,) + ROLL[k + 1:]) for x in range(1, 5)] for k in range(3)]
DICE = [Lb("die 1", Ch(DICE_OUT[0])), Lb("die 2", Ch(DICE_OUT[1])), Lb("die 3", Ch(DICE_OUT[2])), Lb("none", score(ROLL))]
CARDS = [Lb("L", [[1, 3], [2, 6]]), Lb("R", [[4, 8], [7, 5]])]

def T(spec, cycle=("max", "min")): return build(spec, cycle)

# ---------------------------------------------------------------- checks against tools/verify_sources.py
t = T(LECT); v, rd = run_ab(t)
assert t.mm == 3 and v == 3 and len(rd) == 7 and [c.mm for c in t.kids] == [3, 2, 2]
t = T(MMEX); v, rd = run_ab(t)
assert t.mm == 5 and [c.mm for c in t.kids] == [4, 2, 5] and [g.mm for c in t.kids for g in c.kids] == [4, 6, 2, 9, 3, 5, 7] and len(rd) == 8
t = T(EX1); v, rd = run_ab(t); assert v == 8 and [x.name for x in rd] == ["b", "c", "e"]
t = T(EX2); v, rd = run_ab(t); assert v == 10 and [x.name for x in rd] == ["c", "d", "f", "j", "k"]
t = T(BIG); v, rd = run_ab(t)
assert t.mm == 2 and v == 2 and len(rd) == 10 and [c.mm for c in t.kids] == [2, 0]
assert [g.mm for g in t.kids[0].kids] == [3, 2, 7] and [g.mm for g in t.kids[1].kids] == [0, 3, 3]
t = T(TQ1); v, rd = run_ab(t)
assert t.mm == 10 and [c.mm for c in t.kids] == [10, 9, 7] and len(rd) == 11
assert [(c.abv, c.alpha, c.beta) for c in t.kids] == [(10, -INF, 10), (9, 10, INF), (10, 10, INF)] and (t.alpha, t.beta) == (10, INF)
t = T(TQ2); v, rd = run_ab(t)
assert t.mm == 6 and [c.mm for c in t.kids] == [6, 4, 3] and len(rd) == 14
assert [g.mm for c in t.kids for g in c.kids] == [8, 11, 6, 4, 7, 5, 3, 9, 10]
t = T(HAND); v, rd = run_ab(t); assert t.mm == 8 and [c.mm for c in t.kids] == [6, 1, 8] and len(rd) == 8
t = T(EXAM); v, rd = run_ab(t); assert t.mm == 11 and v == 11 and len(rd) == 12 and len(leaves(t)) == 19
assert t.kids[2].mm == 7 and t.kids[2].abv == 10
assert sum(len(x.kids) - x.cut_from for x in walk(t) if x.cut) == 6 and sum(1 for x in walk(t) if x.cut) == 5   # 6 pruned branches, from 5 cuts
t = T(GEN, ("g0", "g1", "g2")); assert t.mm == (8, 8, 1)
t = T(EXPM, ("max", "chance")); assert [c.mm for c in t.kids] == [7, 7, 8] and t.mm == 8
assert DICE_OUT == [[7, 10, 9, 10], [10, 7, 8, 10], [10, 10, 7, 7]]
t = T(DICE, ("max", "chance")); assert [c.mm for c in t.kids] == [9, Fr(35, 4), Fr(17, 2), 7] and t.mm == 9
t = T(CARDS, ("max", "min", "chance")); assert [c.mm for c in t.kids] == [2, 6] and t.mm == 6
assert [g.mm for c in t.kids for g in c.kids] == [2, 4, 6, 6]
t = T(ORION); v, rd = run_ab(t); assert t.mm == 8 and len(rd) == 5
def order_tree(spec, mx, best):
    if not isinstance(spec, list): return spec
    kids = [order_tree(c, not mx, best) for c in spec]
    kids.sort(key=lambda c: T(c, ("max", "min") if not mx else ("min", "max")).mm, reverse=(mx == best))
    return kids
for spec, n in [(Q6, 15), (order_tree(Q6, True, True), 7), (order_tree(Q6, True, False), 16)]:
    t = T(spec); assert t.mm == 3 and len(run_ab(t)[1]) == n

# ---------------------------------------------------------------- new numbers for these notes (also in verify_sources.py, "WEEK 5 NOTES")
LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
def evl(b):   # X = MAX: lines still open for X minus lines still open for O
    return sum(all(b[i] != "O" for i in L) for L in LINES) - sum(all(b[i] != "X" for i in L) for L in LINES)
EMPTY = "." * 9
def put(b, i, p): return b[:i] + p + b[i + 1:]
FIRST = {i: evl(put(EMPTY, i, "X")) for i in range(9)}
assert (FIRST[4], FIRST[0], FIRST[1]) == (4, 3, 2)
TWO = {i: min(evl(put(put(EMPTY, i, "X"), j, "O")) for j in range(9) if j != i) for i in range(9)}
assert (TWO[4], TWO[0], TWO[1]) == (1, -1, -2)
REPL = {i: {j: evl(put(put(EMPTY, i, "X"), j, "O")) for j in range(9) if j != i} for i in (4, 0, 1)}
BEST = [(b, dd, b ** dd, b ** math.ceil(dd / 2) + b ** (dd // 2) - 1) for b, dd in [(2, 4), (3, 4), (10, 4), (35, 4), (35, 6)]]
assert BEST[3][2:] == (1500625, 2449)
SA, SB = Fr(1, 2) * 0 + Fr(1, 2) * 10, 4
SA2, SB2 = 0.5 * math.sqrt(0) + 0.5 * math.sqrt(10), math.sqrt(4)
assert SA > SB and SA2 < SB2

# practice trees
PR1 = [[[5, 2, 7], [3, 9]], [[6, 1], [8, 4, 2]], [[2, 3], [9, 7]]]
t = T(PR1); v, rd = run_ab(t); assert t.mm == 7 and len(rd) == 9 and len(leaves(t)) == 14
PR1_BEST = order_tree(PR1, True, True); PR1_WORST = order_tree(PR1, True, False)
PR1_NB, PR1_NW = len(run_ab(T(PR1_BEST))[1]), len(run_ab(T(PR1_WORST))[1])
PR2 = [Lb("Left", Ch([[3, 7], [5, 9]], [Fr(1, 2), Fr(1, 2)])), Lb("Right", Ch([[6, 8], [0, 10]], [Fr(4, 5), Fr(1, 5)]))]
t = T(PR2, ("max", "chance", "min")); assert [c.mm for c in t.kids] == [4, Fr(24, 5)] and t.mm == Fr(24, 5)
PR3_P = Fr(1, 4)    # P5: Left = 1/4 * x + 3/4 * 4 vs Right 6  ->  x > 12
PR4 = "XO.OX...."   # X to move? no: the board after 2 X and 2 O; evaluate with e(s)
PR4_E = evl(PR4)
assert PR4_E == evl("XO.OX....")

def lines_open(b, p):
    other = "O" if p == "X" else "X"
    return sum(all(b[i] != other for i in L) for L in LINES)

# ================================================================ story
doc = make_doc(OUT, "Week 5  ·  Adversarial search", "Week 5: Adversarial Search - Revision notes",
               "Games, minimax, alpha-beta pruning, cut-off evaluation, expectimax and expectiminimax, the tic-tac-toe lab")
S = []
S += [Cover("ICT 2210Y(3)  ·  SEMESTER 1  ·  WEEK 5", "Adversarial Search", "Minimax, Alpha-Beta, Expectimax",
            "Searching when an opponent (or chance) moves too",
            "Revision notes  ·  Search III lecture, Labsheet 5, tutorials, class test 2025, exam 2026, AIMA 5.1-5.5, CS188"),
      Spacer(1, 12)]
S.append(P("What you must be able to do (catalogue learning outcomes)", H2))
S += bullets([f"{BOX} <b>Apply minimax search</b> in a two-player adversarial game (e.g. Connect-4, tic-tac-toe).",
              f"{BOX} <b>Apply alpha-beta pruning</b> to prune the search space.",
              f"{BOX} <b>Use heuristic evaluation at a cut-off depth</b> for games with large state spaces.",
              f"{BOX} Show it <b>through implementation</b> of an adversarial game (Labsheet 5: tic-tac-toe)."])
S.append(P("How these notes are colour-coded", H2))
S += [legend_table(), Spacer(1, 8)]
S.append(P("Contents", H2))
TOC = [["1", "Games as search problems"], ["2", "Minimax"], ["3", "Generalised minimax and the properties of minimax"],
       ["4", "Alpha-beta pruning"], ["5", "Lecture exercises 1 and 2 (which branches are pruned?)"], ["6", "Move ordering: how much does pruning save?"],
       ["7", "The lecture's large exercise (27 leaves)"], ["8", "Minimax tutorial (Q1, Q2) and your own handwritten tree"],
       ["9", "Past paper: final exam 2026, Q1(b)"], ["10", "Cut-off search and evaluation functions"],
       ["11", "Chance: expectimax and expectiminimax"], ["12", "Tutorial 3: the dice game"], ["13", "Past paper: class test 2025, Q1(c)"],
       ["14", "Labsheet 5: tic-tac-toe in Python"], ["15", "Exam technique"], ["16", "Revision questions"],
       ["17", "Practice problems, with answers"], ["18", "One-page summary"]]
S += [toc_table(TOC), Spacer(1, 8)]
S.append(box("lect", "What the past papers ask", bullets([
    "Both past papers examine this week: <b>expectiminimax</b> in the 2025 class test (6 marks) and <b>alpha-beta</b> in the 2026 final exam (10 marks).",
    "The exam tree is a variant of the minimax tutorial's Q1, so the tutorial trees (section 8) are the best drill.",
    "Markers want a value at <b>every</b> internal node, the final <b>α and β</b> at each explored node, a mark at the top of each <b>pruned branch</b>, and the <b>move</b> chosen."])))

# ---------------------------------------------------------------- 1
S += section(1, "Games as search problems", "slides 1-12  ·  AIMA 5.1")
S.append(P("In a <b>multi-agent</b> environment the other agents can be cooperative or <b>competitive</b>. Competition gives "
           "<b>adversarial search</b>: you cannot plan a fixed path, because the opponent chooses half the moves. The answer is a "
           "<b>contingent plan</b> (a strategy, or policy): what to do in every position the opponent might lead you into.", BODY))
S.append(P("Types of games (lecture table)", H3))
S.append(table([["", "Deterministic", "Chance"],
                ["Perfect information", "chess, checkers, Go, Othello, tic-tac-toe, Connect-4", "backgammon, Monopoly"],
                ["Imperfect information", "Battleships, blind tic-tac-toe", "bridge, poker, Scrabble"]],
               [40 * mm, (W - 40 * mm) / 2, (W - 40 * mm) / 2], head_color=NAVY))
S.append(Spacer(1, 6))
S.append(box("def", "The standard game formulation (learn the six parts)", [
    table([["Part", "Meaning"],
           ["s<sub>0</sub>", "the initial state (the position at the start)"],
           ["Player(s)", "whose turn it is in state s"],
           ["Actions(s)", "the legal moves in s"],
           ["Result(s, a)", "the transition model: the state after move a"],
           ["Terminal-Test(s)", "true when the game is over (terminal states)"],
           ["Utility(s, p)", "the payoff for player p at a terminal state, e.g. +1 win, 0 draw, −1 loss"]],
          [32 * mm, inner_w() - 32 * mm], head_color=NAVY),
    P("<b>Zero-sum</b>: the players' utilities always add to the same constant, so one player's gain is the other's loss. "
      "Then one number per leaf is enough: <b>MAX</b> wants it high and <b>MIN</b> wants it low. All values are from MAX's point of view.", BODY)]))
S.append(P("The state of the art (slide 4, with corrections)", H3))
S.append(table([["Game", "Milestone"],
                ["Checkers", "1959 Samuel's self-learning program; 1994 Chinook becomes world champion (helped by an endgame database); "
                             "<b>2007: solved</b>, perfect play is a draw (Schaeffer, a database of 39 trillion positions)."],
                ["Chess", "1997 Deep Blue beats Kasparov (3.5-2.5). Today's engines are rated far above any human."],
                ["Go", "b is about 250, far too big for plain minimax. Monte Carlo tree search from 2006; AlphaGo beat Lee Sedol 4-1 in "
                       "<b>March 2016</b> (the slide says 2015, when it beat Fan Hui)."],
                ["Connect-4", "<b>Solved in 1988</b> (James D. Allen and Victor Allis, independently): the first player wins by starting in the centre column."]],
               [24 * mm, W - 24 * mm], head_color=NAVY))
S.append(Spacer(1, 4))
S.append(box("warn", "Errors in the slides", bullets([
    "AlphaGo beat Lee Sedol in <b>2016</b>, not 2015. \"Orthello\" is Othello; \"Gary\" Kasparov is Garry.",
    "\"Carlsen 2870\" is approximate (his peak was 2882): do not quote ratings as exact figures."])))

# ---------------------------------------------------------------- 2
S += section(2, "Minimax", "slides 13-22  ·  AIMA 5.2")
S.append(box("def", "Minimax value", [
    P("The value of a node is the utility MAX gets if <b>both players play optimally</b> from there:", BODY),
    P("MINIMAX(s) = Utility(s) if s is terminal;  <b>max</b> over children if MAX is to move;  <b>min</b> over children if MIN is to move.", BODY),
    P("Values are <b>backed up</b> from the leaves, depth-first. MAX then plays the move whose backed-up value is largest.", BODY)]))
S.append(tree_legend())
t = T(LECT); autoname(t)
S.append(fig(tree_fig(t, "mm", names=True, width=W * 0.7, lh=44),
             "Figure 1. The lecture tree. MIN nodes B, C, D back up 3, 2, 2; MAX at the root picks B, value 3."))
S.append(P("Minimax pseudocode (lecture, slide 17)", H3))
S.append(code_block(
    "function minimax(position, depth, maximizingPlayer):\n"
    "    if depth == 0 or game over in position:\n"
    "        return static evaluation of position\n"
    "    if maximizingPlayer:\n"
    "        maxEval = -infinity\n"
    "        for each child of position:\n"
    "            eval = minimax(child, depth - 1, false)\n"
    "            maxEval = max(maxEval, eval)\n"
    "        return maxEval\n"
    "    else:\n"
    "        minEval = +infinity\n"
    "        for each child of position:\n"
    "            eval = minimax(child, depth - 1, true)\n"
    "            minEval = min(minEval, eval)\n"
    "        return minEval\n"
    "# initial call: minimax(currentPosition, 3, true)"))
S.append(Spacer(1, 6))
t = T(MMEX)
S.append(KeepTogether([P("Lecture minimax exercise (slide 20: MAX, MIN, MAX, then leaves)", H3),
                       fig(tree_fig(t, "q", width=W, lh=40), "Figure 2a. The question: fill in every node."),
                       fig(tree_fig(t, "mm", width=W, lh=40), "Figure 2b. The answer. MAX nodes 4, 6 | 2, 9, 3 | 5, 7; MIN nodes 4, 2, 5; root 5: play the right branch.")]))
S.append(box("tip", "Never just pick the biggest leaf", "The biggest leaf here is 9, but MIN would never let play reach it: the middle MIN node "
             "picks 2. Work strictly bottom-up, one level at a time, writing the level type (MAX / MIN) down the margin first."))

# ---------------------------------------------------------------- 3
S += section(3, "Generalised minimax and the properties of minimax", "slides 21-24")
S.append(P("When a game is <b>not zero-sum</b>, or has more than two players, one number per leaf is not enough. Each leaf holds a "
           "<b>tuple of utilities</b>, one per player, and the player to move picks the child that is best <b>for their own component</b> "
           "(backward induction).", BODY))
t = T(GEN, ("g0", "g1", "g2"))
d = tree_fig(t, "mm", width=W, lh=42, leaf_w=36)
S.append(fig(d, "Figure 3. Lecture example: utilities (red ghost, blue ghost, Pacman). Red moves at the root (blue triangle), blue next (teal), "
                "then Pacman (amber). The root value is (8, 8, 1): the ghosts cooperate against Pacman."))
S.append(KeepTogether([P("Properties of minimax", H3), table([["Property", "Answer"],
                ["Complete?", "Yes, if the game tree is finite"],
                ["Optimal?", "Yes, against an <b>optimal</b> opponent. Against a weak one it is safe but may not win by as much as possible"],
                ["Time", "O(b<super>m</super>): it visits the whole tree (chess: b ≈ 35, m ≈ 100 plies, so about 10<super>154</super>: hopeless)"],
                ["Space", "O(bm): it is depth-first"],
                ["Two remedies (slide 24)", "(1) <b>alpha-beta pruning</b>: skip branches that cannot matter; "
                                            "(2) <b>cut off early</b> and use an <b>evaluation function</b>"]],
               [36 * mm, W - 36 * mm], head_color=TEAL)]))
S.append(Spacer(1, 4))
S.append(box("deeper", "Why \"optimal\" means \"best guaranteed\", not \"best possible\"", [
    P("Minimax assumes the worst: MIN always replies perfectly. Its value is the most MAX can <b>guarantee</b>. Von Neumann's <b>minimax theorem</b> "
      "(1928) shows that in two-player zero-sum games this guarantee is exactly what each side can force, so neither player gains by deviating.", BODY),
    P("If you know the opponent is weak or random, minimax can be too cautious: it may avoid a line that wins easily against that opponent "
      "because a perfect player could refute it. Modelling the opponent as random gives <b>expectimax</b> (section 11).", BODY)]))

# ---------------------------------------------------------------- 4
S += section(4, "Alpha-beta pruning", "slides 25-33  ·  AIMA 5.3")
S.append(box("def", "Alpha and beta", [
    P("<b>α</b> = the best value (highest) that <b>MAX</b> can already guarantee on the path from the root. It only goes <b>up</b>.", BODY),
    P("<b>β</b> = the best value (lowest) that <b>MIN</b> can already guarantee on the path from the root. It only goes <b>down</b>.", BODY),
    P("<b>Prune</b> as soon as α ≥ β: at a MAX node when its value v ≥ β; at a MIN node when v ≤ α. The rest of that node's children "
      "can never change the decision. Alpha-beta returns <b>exactly the same root value and move</b> as minimax.", BODY)]))
S.append(box("warn", "Error in the slides", "Slide 26 writes \"Beta: an upper bound on the value of a MIN node ... v ≥ β\". "
             "An upper bound means <b>v ≤ β</b>. The class notes copied the typo (p. 157). The slide's pseudocode also calls both functions "
             "\"minimax\": call the pruning one <b>alphabeta</b> in your answers."))
S.append(P("Alpha-beta pseudocode (lecture, slide 30, renamed)", H3))
S.append(code_block(
    "function alphabeta(position, depth, alpha, beta, maximizingPlayer):\n"
    "    if depth == 0 or game over in position:\n"
    "        return static evaluation of position\n"
    "    if maximizingPlayer:\n"
    "        maxEval = -infinity\n"
    "        for each child of position:\n"
    "            eval = alphabeta(child, depth - 1, alpha, beta, false)\n"
    "            maxEval = max(maxEval, eval)\n"
    "            alpha = max(alpha, eval)\n"
    "            if beta <= alpha: break          # beta cut-off: MIN above will avoid this node\n"
    "        return maxEval\n"
    "    else:\n"
    "        minEval = +infinity\n"
    "        for each child of position:\n"
    "            eval = alphabeta(child, depth - 1, alpha, beta, true)\n"
    "            minEval = min(minEval, eval)\n"
    "            beta = min(beta, eval)\n"
    "            if beta <= alpha: break          # alpha cut-off: MAX above will avoid this node\n"
    "        return minEval\n"
    "# initial call: alphabeta(currentPosition, 3, -infinity, +infinity, true)"))
S.append(Spacer(1, 6))
t = T(LECT); autoname(t); run_ab(t)
S.append(KeepTogether([P("The lecture tree with alpha-beta", H3), tree_legend(ab=True),
                       fig(tree_fig(t, "ab", names=True, ann=True, width=W * 0.7, lh=44),
                           "Figure 4. After B = 3, the root has α = 3. In C the first leaf is 2 ≤ α = 3, so C is worth at most 2 and "
                           "its leaves 4 and 6 are never read. 7 of 9 leaves are read.")]))
S.append(ab_table(t))
S.append(Spacer(1, 4))
S.append(box("tip", "Reading the table", "Each node receives [α, β] from its parent, updates one of them as its children come back, and "
             "passes the current pair down to the next child. A MAX node only changes α, a MIN node only changes β. A cut node's value is a "
             "<b>bound</b> (≤ 2 here), not an exact value: the true value of C is 2 by luck, but alpha-beta never proves it."))
S.append(box("deeper", "Why the cut is safe (the logic in one line)", "At C, MIN already has a reply worth 2. Whatever the other leaves are, "
             "MIN will not choose anything bigger, so C ≤ 2. MAX already has 3 through B. Since 2 &lt; 3, MAX will never enter C, and "
             "the exact value of C cannot change the root's choice. Pruning is just this argument applied everywhere at once."))

# ---------------------------------------------------------------- 5
S += section(5, "Lecture exercises 1 and 2: which branches are pruned?", "slides 31-33")
t1 = T(EX1); run_ab(t1)
t2 = T(EX2); run_ab(t2)
S.append(fig(tree_fig(t1, "ab", names=True, ann=True, width=W * 0.55, lh=44),
             "Figure 5. Exercise 1. a = min(10, 8) = 8, so α = 8 at the root. In d, e = 4 ≤ α = 8: d is worth at most 4, so <b>f is pruned</b>. Root 8."))
S.append(fig(tree_fig(t2, "ab", names=True, ann=True, width=W, lh=42),
             "Figure 6. Exercise 2. b = 10, so a's β = 10. At e, f = 100 ≥ β = 10: <b>g is pruned</b>. Root α = 10. "
             "In h, i = max(1, 2) = 2 ≤ α = 10: <b>l (with m and n) is pruned</b>. Answer <b>B) g, l</b>; root 10."))
S.append(box("exam", "Name the top of the pruned branch", "\"l is pruned\" earns the mark; listing m and n separately is fine but "
             "not needed, because pruning l removes everything below it. Option C (g, k, l) is wrong: k is read, since i needs both its "
             "leaves to reach 2."))

# ---------------------------------------------------------------- 6
S += section(6, "Move ordering: how much does pruning save?", "slide 34  ·  AIMA 5.3.1")
S.append(P("Pruning depends on the <b>order</b> in which children are generated (slide 34: \"more pruning if good moves come first\"). "
           "The slide asks for the best case and leaves it unanswered. Here it is:", BODY))
S.append(table([["Ordering", "Leaves examined", "Effect"],
                ["Worst (best moves last)", "b<super>d</super>: the same as minimax", "no saving"],
                ["Random", "about b<super>3d/4</super>", "a useful saving"],
                ["Perfect (best moves first)", f"b<super>{CEIL_L}d/2{CEIL_R}</super> + b<super>{FLOOR_L}d/2{FLOOR_R}</super> − 1, about b<super>d/2</super>",
                 "the same time searches <b>twice as deep</b>"]],
               [44 * mm, 60 * mm, W - 104 * mm], head_color=TEAL))
S.append(Spacer(1, 4))
S.append(table([["b", "depth d", "Minimax: b^d leaves", "Alpha-beta, perfect order"]] +
               [[str(b), str(dd), f"{n:,}", f"{m:,}"] for b, dd, n, m in BEST],
               [20 * mm, 20 * mm, 50 * mm, W - 90 * mm], head_color=NAVY))
S.append(Spacer(1, 4))
S.append(box("exam", "Orion Q6: the same tree, three orders", "A 4-ply tree with 16 leaves (b = 2, d = 4) has root value 3 in every order. "
             "Alpha-beta reads <b>15</b> leaves as written, <b>7</b> with the best moves first (the formula gives 2² + 2² − 1 = 7) and "
             "<b>16</b> with the worst first. The root value never changes; only the work does."))
S.append(box("deeper", "Why perfect ordering gives about b^(d/2)", [
    P("With perfect ordering, at every <b>other</b> level only the first child needs to be examined in full: the first move already "
      "refutes the rest. So the tree effectively branches b ways only on alternate plies, giving about b<super>d/2</super> leaves. "
      "Its effective branching factor is √b: for chess, about 6 instead of 35.", BODY),
    P("Real programs get close to this by trying good moves first: captures and threats, the best move from the previous, shallower "
      "search (<b>iterative deepening</b>), and \"killer moves\" that caused cuts elsewhere. Labsheet 5's tic-tac-toe shows the gain: "
      "<b>549,946</b> nodes for minimax against <b>18,297</b> with alpha-beta, about 30 times fewer (section 14).", BODY)]))

# ---------------------------------------------------------------- 7
S += section(7, "The lecture's large exercise (27 leaves)", "slides 35-37  ·  MAX, MIN, MAX, MIN, leaves")
t = T(BIG)
S.append(fig(tree_fig(t, "mm", width=W, lh=40, leaf_w=13, r=8),
             "Figure 7. Minimax values. Left MIN = 2 (its MAX nodes are 3, 2, 7); right MIN = 0 (MAX nodes 0, 3, 3). Root 2: play left."))
run_ab(t)
S.append(fig(tree_fig(t, "ab", width=W, lh=40, leaf_w=13, r=8),
             "Figure 8. Alpha-beta, left to right. Only 10 of the 27 leaves are read. The cuts match the lecturer's solution slide."))
S.append(box("exam", "How the four cuts arise (follow figure 8)", bullets([
    "<b>Leaf 1 under the second MIN.</b> The first MAX is already 3, so its second MIN starts with α = 3. It reads 2: 2 ≤ α = 3, so it is "
    "worth at most 2 and its last leaf is skipped.",
    "<b>The third MAX's last two subtrees.</b> The left MIN now has β = 2 (its second MAX is 2). In the third MAX, the first MIN gives 4 ≥ β = 2: "
    "this MAX is worth at least 4, which the left MIN will never allow, so its other two MIN subtrees are skipped. Left MIN = 2, root α = 2.",
    "<b>The 4 and 0 under the first right MIN.</b> It starts with α = 2 and reads 1 ≤ 2: cut.",
    "<b>The right MIN's last two MAX subtrees.</b> Its first MAX is therefore ≤ 1, and 1 ≤ α = 2: the right MIN is worth at most 1, so MAX "
    "will play left whatever the rest contains. Root = 2."])))

# ---------------------------------------------------------------- 8
S += section(8, "Minimax tutorial (Q1, Q2) and your own tree", "class notebook pp. 186-187")
S.append(P("Q1: give the minimax value of every node, then run alpha-beta left to right showing the final α and β at the root, at each explored "
           "internal node and at the top of each pruned branch. (The 2026 exam tree in section 9 is a variant of this one.)", BODY))
t = T(TQ1); autoname(t)
S.append(fig(tree_fig(t, "q", names=True, width=W, lh=36), "Figure 9a. Tutorial Q1: MAX root, three MIN nodes, leaves at two depths."))
S.append(fig(tree_fig(t, "mm", names=True, width=W, lh=36),
             "Figure 9b. (a) Minimax: MAX nodes 13, 10 | 9 | 10, 7; MIN nodes B = 10, C = 9, D = 7; root 10, path A-B-F-10."))
run_ab(t)
S.append(fig(tree_fig(t, "ab", names=True, ann=True, width=W, lh=36),
             "Figure 9c. (b) Alpha-beta: 11 of 14 leaves read. Pruned: the leaf 12 under C, and the whole subtree I (7, 4) under D."))
S.append(ab_table(t))
S.append(Spacer(1, 4))
S.append(box("tip", "Two traps in Q1", bullets([
    "<b>The leaf 16 under B is read.</b> B is the first MIN node, so there is no α from the root yet (α = −∞): nothing can be cut there.",
    "<b>I is pruned on equality.</b> H = 10 and α = 10: 10 ≤ 10 is a cut with the standard test (v ≤ α). With a strict test (v &lt; α) I would be "
    "explored. State the convention you use.",
    "If you follow the slide's pseudocode (update β, then test β ≤ α), the cut nodes show β = 9 at C and β = 10 at D instead of ∞. "
    "Both describe the same cut; be consistent."])))
t = T(TQ2); autoname(t)
S.append(CondPageBreak(200))
S.append(P("Q2: MAX → 3 MIN → 3 MAX each → 3 leaves each", H3))
S.append(fig(tree_fig(t, "mm", width=W, lh=42, leaf_w=12, r=8),
             "Figure 10a. (a) MAX nodes 8, 11, 6 | 4, 7, 5 | 3, 9, 10; MIN nodes 6, 4, 3; root 6 via the first MIN's third MAX."))
run_ab(t)
S.append(fig(tree_fig(t, "ab", ann=True, width=W, lh=42, leaf_w=12, r=8),
             "Figure 10b. (b) Alpha-beta reads 14 of 27 leaves. Not evaluated: the leaf 5 (11 ≥ β = 8), and the last two MAX subtrees of the "
             "second and third MIN nodes (their first MAX is 4 ≤ α = 6, then 3 ≤ 6)."))
t = T(HAND); autoname(t); run_ab(t)
S.append(KeepTogether([P("Spot the missed prune: your own handwritten tree (Ai_261010, p. 9)", H3),
                       fig(tree_fig(t, "ab", names=True, ann=True, width=W * 0.8, lh=42),
                           "Figure 11. Root 8 (MIN values 6, ≤ 2, 8). You pruned the 9 under F and the whole of H: both correct.")]))
S.append(box("exam", "The prune you missed", "Under D, I = 8, so D has β = 8. J then reads 9: 9 ≥ β = 8, so J is worth at least 9 and D will "
             "never choose it. <b>The leaf 2 under J is never evaluated.</b> Alpha-beta reads 8 of the 12 leaves, not 9. The same check applies "
             "everywhere: after <b>every</b> leaf, compare with the bound passed down."))

# ---------------------------------------------------------------- 9
S += section(9, "Past paper: final exam 2026, Q1(b)", "10 marks  ·  alpha-beta, left to right")
S.append(P("<i>Apply alpha-beta pruning to the tree, left to right. Show the final α and β at the root and at every explored node, and mark "
           "each pruned branch.</i> Leaves are at several depths; the levels still alternate MAX, MIN, MAX, MIN.", BODY))
t = T(EXAM); autoname(t)
S.append(fig(tree_fig(t, "q", names=True, width=W, lh=40, leaf_w=14), "Figure 12a. The exam tree (19 leaves)."))
run_ab(t)
S.append(fig(tree_fig(t, "ab", names=True, ann=True, width=W, lh=40, leaf_w=14, ann_side=lambda n: "l" if n.name == "J" else "r"),
             "Figure 12b. Root = 11 (α = 11, β = ∞): play left. 12 of 19 leaves read; 6 branches pruned by 5 cuts."))
S.append(ab_table(t))
S.append(Spacer(1, 4))
S.append(box("exam", "Model answer, in words", bullets([
    "<b>B (left MIN):</b> E = max(4, 13) = 13, so β = 13. In F, J = min(5, 10) = 5, then leaf 11: F = 11 and β = 11. Leaf 16 does not lower it. B = 11; root α = 11.",
    "<b>C (middle MIN), α = 11:</b> in G, K reads 1 ≤ 11: cut (8 pruned). Leaf 9 gives G = 9 so far; L reads 6 ≤ 11: cut (12 pruned). G = 9. "
    "C now has 9 ≤ α = 11: cut, its leaf 12 is pruned. C ≤ 9.",
    "<b>D (right MIN), α = 11:</b> in H, leaves 10 and 8, then M reads 2 ≤ 11: cut (5 and 7 pruned). H = 10 ≤ α = 11: D is cut, so the whole "
    "subtree I (7, 4) is pruned. D ≤ 10 (its true value is 7, which alpha-beta never needs).",
    "<b>Root:</b> 11, move to B (left)."])))

# ---------------------------------------------------------------- 10
S += section(10, "Cut-off search and evaluation functions", "slides 35-36  ·  AIMA 5.4")
S.append(P("Chess has about 10<super>40</super> positions and Connect-4 about 4.5 × 10<super>12</super>, so the search cannot reach the end of the game. "
           "Instead it stops at a <b>cut-off depth</b> and replaces Utility by an <b>evaluation function</b> Eval(s): an estimate of how good s is for MAX.", BODY))
S.append(box("def", "Heuristic minimax (H-MINIMAX)", [
    P("H-MINIMAX(s, d) = <b>Eval(s)</b> if Cutoff-Test(s, d); otherwise max or min over the children at depth d + 1. "
      "It is the lecture pseudocode's \"if depth == 0: return static evaluation\".", BODY),
    P("A good Eval: agrees with Utility on terminal states, is <b>fast</b> to compute, and is strongly correlated with the real chance of winning. "
      "Most are a <b>weighted linear function</b>: Eval(s) = w<sub>1</sub>f<sub>1</sub>(s) + w<sub>2</sub>f<sub>2</sub>(s) + ... (chess material: "
      "pawn 1, knight and bishop 3, rook 5, queen 9).", BODY)]))
S.append(P("Worked example: tic-tac-toe with \"open lines\"", H3))
S.append(P("Eval(s) = (number of lines still open for X) − (number of lines still open for O), where a line is open for a player if the "
           "opponent has no mark in it. X is MAX. There are 8 lines (3 rows, 3 columns, 2 diagonals).", BODY))

def ttt(d, x, y, s, cells, title=None, sub=None):
    for i in range(1, 3):
        d.add(Line(x + i * s, y, x + i * s, y + 3 * s, strokeColor=NAVY, strokeWidth=1))
        d.add(Line(x, y + i * s, x + 3 * s, y + i * s, strokeColor=NAVY, strokeWidth=1))
    for i, c in enumerate(cells):
        if c == ".": continue
        r_, c_ = divmod(i, 3)
        d.add(String(x + c_ * s + s / 2, y + (2 - r_) * s + s / 2 - 4.5, c, fontName="Body-B", fontSize=12,
                     fillColor=RED if c == "X" else TEAL, textAnchor="middle"))
    if title: d.add(String(x + 1.5 * s, y + 3 * s + 6, title, fontName="Body-B", fontSize=8, fillColor=NAVY, textAnchor="middle"))
    if sub: d.add(String(x + 1.5 * s, y - 11, sub, fontName="Body", fontSize=7.6, fillColor=colors.black, textAnchor="middle"))
d = Drawing(W, 96); s_ = 20
for k, (i, nm) in enumerate([(4, "X in the centre"), (0, "X in a corner"), (1, "X on an edge")]):
    b = put(EMPTY, i, "X")
    ttt(d, 30 + k * 165, 20, s_, b, nm, f"{lines_open(b, 'X')} − {lines_open(b, 'O')} = {evl(b)}")
S.append(fig(d, "Figure 13. Eval after X's first move: centre 4, corner 3, edge 2 (X open lines − O open lines)."))
S.append(P(f"Now search <b>two plies</b> (X moves, O replies) and apply Eval at the cut-off. O, as MIN, picks the reply with the lowest Eval:", BODY))
S.append(table([["X's first move", "O's replies: Eval after each", "Backed-up value (min)"],
                ["centre", ", ".join(f"{fv(v)}" for v in sorted(REPL[4].values())), f"<b>{fv(TWO[4])}</b>"],
                ["corner (e.g. top-left)", ", ".join(f"{fv(v)}" for v in sorted(REPL[0].values())), f"{fv(TWO[0])} (O takes the centre)"],
                ["edge (e.g. top-middle)", ", ".join(f"{fv(v)}" for v in sorted(REPL[1].values())), f"{fv(TWO[1])} (O takes the centre)"]],
               [40 * mm, 80 * mm, W - 120 * mm], head_color=TEAL))
S.append(Spacer(1, 3))
S.append(P(f"MAX picks the largest backed-up value: <b>the centre, value {fv(TWO[4])}</b>. Every corner gives {fv(TWO[0])} and every edge {fv(TWO[1])} (checked for "
           "all 9 moves). This is the classic textbook example (Nilsson; AIMA 1st edition).", BODY))
S.append(box("warn", "Problems with a fixed cut-off", bullets([
    "<b>Horizon effect</b>: a disaster just beyond the cut-off (a capture, a lost piece) is invisible, so the program delays it with useless moves "
    "and thinks it has avoided it.",
    "<b>Non-quiescent positions</b>: cutting off in the middle of an exchange gives a misleading Eval. <b>Quiescence search</b> keeps searching "
    "\"noisy\" moves (captures) until the position is quiet.",
    "<b>Time</b>: you do not know in advance how deep you can afford. <b>Iterative deepening</b> (week 3) searches depth 1, 2, 3 ... until time "
    "runs out, and each pass also gives a good move order for alpha-beta."])))
S.append(box("deeper", "Connect-4: the catalogue's example game", [
    P("A 7-column, 6-row board, so at most 7 moves per turn. It has about <b>4.5 × 10<super>12</super></b> legal positions (John Tromp counted "
      "4,531,985,219,092) and was <b>solved in 1988</b>: with perfect play the first player wins by starting in the centre column.", BODY),
    P("A typical hand-made Eval scores every \"window\" of 4 cells in a row, column or diagonal (there are 69): a window with only your pieces "
      "is worth more the more pieces it has (for example 1, 10, 100 for one, two, three), and the opponent's windows count negatively. "
      "Centre columns get a bonus because they belong to more windows. This is exactly the open-lines idea above, weighted.", BODY)]))

# ---------------------------------------------------------------- 11
S += section(11, "Chance: expectimax and expectiminimax", "slides 38-45  ·  AIMA 5.5  ·  CS188")
S.append(P("If the opponent is <b>random</b> (dice, shuffled cards, a ghost that moves randomly) the worst case is too pessimistic. "
           "Replace MIN nodes by <b>chance nodes</b> that take the <b>expected value</b>.", BODY))
S.append(box("def", "Expected value and the three node types", [
    P("Expected value: E = Σ P(outcome) × value(outcome). Lecture example (airport): no traffic 20 min (P = 0.25), light 30 min (0.5), heavy 60 min (0.25): "
      "E = 0.25 × 20 + 0.5 × 30 + 0.25 × 60 = <b>35 minutes</b>.", BODY),
    table([["Node", "Value"], ["MAX", "V(s) = max over children"], ["MIN", "V(s) = min over children"],
           ["Chance", "V(s) = Σ P(s') V(s')  (probability-weighted average)"]], [30 * mm, inner_w() - 30 * mm], head_color=NAVY),
    P("<b>Expectimax</b> = MAX + chance (Tetris, investing, a random ghost). <b>Expectiminimax</b> = MAX + MIN + chance (backgammon, Monopoly).", BODY)]))
t = T(EXPM, ("max", "chance"))
S.append(fig(tree_fig(t, "mm", width=W * 0.75, lh=48),
             "Figure 14. Lecture expectimax tree. Left = ¼·12 + ¼·8 + ½·4 = 7; Center = ½·8 + ½·6 = 7; Right = ⅓·12 + ⅔·6 = 8. Root 8: play Right."))
S.append(box("warn", "Error in the slides", "The expectiminimax slide says a chance node returns \"the average\". It is the "
             "<b>probability-weighted</b> average. In backgammon a double (e.g. 6-6) has probability 1/36 but any other roll (e.g. 6-5) has "
             "1/18, because it can occur two ways: 6 × 1/36 + 15 × 1/18 = 1."))
S.append(box("deeper", "Why the scale of Eval matters with chance nodes (but not in minimax)", [
    P("Minimax only <b>compares</b> values, so any order-preserving change of Eval (squaring positive values, taking a square root) gives the same move. "
      "Expectimax <b>averages</b> values, so it does not:", BODY),
    table([["Move", "Outcomes", "Expected value", "With √value"],
           ["A", "0 or 10, each with P = ½", f"{fv(SA)}", f"{SA2:.2f}"],
           ["B", "4 for certain", f"{SB}", f"{SB2:.2f}"]], [18 * mm, 52 * mm, 34 * mm, inner_w() - 104 * mm], head_color=PINK),
    P("With the raw values MAX takes the gamble A (5 &gt; 4); after a square root it takes the safe B (1.58 &lt; 2). So in a game with chance, Eval "
      "must be a <b>positive linear transformation</b> of the expected utility (AIMA 5.5). This is also how utility models attitude to risk.", BODY)]))

# ---------------------------------------------------------------- 12
S += section(12, "Tutorial 3: the dice game (expectimax)", "Tutorial3.pdf  ·  from Berkeley CS188")
S.append(P("Roll three four-sided dice. You may re-roll <b>one</b> die, or none. Score: three of a kind 15, two of a kind 10, a series "
           "(1-2-3 or 2-3-4) 7, otherwise the sum; and if the sum beats the special score, you get the sum. So score = max(special, sum). "
           f"Initial roll ({', '.join(map(str, ROLL))}).", BODY))
t = T(DICE, ("max", "chance"))
S.append(fig(tree_fig(t, "mm", width=W, lh=50, leaf_w=15),
             "Figure 15. (a)(i) The MAX node is your decision after the first roll. (a)(ii) Each chance node is the re-roll of one die: 4 outcomes, P = ¼."))
S.append(table([["Root child", "Leaves (the re-rolled die shows 1, 2, 3, 4)", "Value"],
                ["re-roll die 1 (the 1)", "(1,2,4) 7, (2,2,4) 10, (3,2,4) 9, (4,2,4) 10", "<b>9</b>"],
                ["re-roll die 2 (the 2)", "(1,1,4) 10, (1,2,4) 7, (1,3,4) 8, (1,4,4) 10", "8.75"],
                ["re-roll die 3 (the 4)", "(1,2,1) 10, (1,2,2) 10, (1,2,3) 7, (1,2,4) 7", "8.5"],
                ["no re-roll (terminal)", "(1,2,4): nothing special, sum 7", "7"]],
               [38 * mm, 100 * mm, W - 138 * mm], head_color=TEAL))
S.append(Spacer(1, 4))
S.append(box("exam", "Model answer (b)", bullets([
    "(i) The terminal node (no re-roll) holds <b>7</b>. (ii) The chance nodes hold <b>9, 8.75 and 8.5</b>. (iii) Root = 9: <b>re-roll the die showing 1</b>.",
    "Two traps: (3,2,4) is a series (7) but its sum 9 is higher, so it scores 9. (4,2,4) is a pair (10) and sums to 10: either way 10."])))

# ---------------------------------------------------------------- 13
S += section(13, "Past paper: class test 2025, Q1(c)", "6 marks  ·  expectiminimax")
S.append(P("<i>Eight cards are laid face down in 4 stacks of 2. MAX chooses the left or the right pair of stacks; MIN then chooses one stack of that pair; "
           "the top card of the stack is then revealed at random (each card equally likely). Compute the value of every node.</i>", BODY))
t = T(CARDS, ("max", "min", "chance"))
S.append(fig(tree_fig(t, "mm", width=W * 0.75, lh=46),
             "Figure 16. Chance nodes 2, 4, 6, 6 (the average of each stack); MIN nodes min(2, 4) = 2 and min(6, 6) = 6; root MAX = 6: choose R."))
S.append(box("tip", "Order of work for expectiminimax", "Bottom-up, one level at a time, and write the rule on each level: averages at the chance "
             "level (show the arithmetic: (1 + 3)/2 = 2), then min, then max. Finish with the decision in words: \"MAX picks the right pair; value 6\"."))

# ---------------------------------------------------------------- 14
S += section(14, "Labsheet 5: tic-tac-toe in Python", "practical  ·  catalogue: \"evidence of implementation\"")
S.append(P("The lab's conventions: <b>X is the human and the MIN player, and X moves first</b>; O is the AI and the MAX player. Utility −1 if X wins, "
           "0 for a tie, +1 if O wins. max() starts at −2 and min() at +2 (\"worse than the worst case\"); each returns (value, x, y).", BODY))
S.append(box("warn", "The labsheet's code does not run as printed", "From the page break inside is_valid onwards, the bodies of is_valid, "
             "is_end, max, min and play are printed at module level, so Python raises IndentationError (or AttributeError: Game has no is_end). "
             "Indent everything from is_valid's body to the end of play one level inside class Game. The corrected, tested version is "
             "lab5_tictactoe_alphabeta.py in the Week 5 folder."))
S.append(P("The lab's max(), correctly indented, and the alpha-beta version you are asked to write", H3))
S.append(code_block(
    "def max(self):                                  # the lab's version (O is MAX)\n"
    "    maxv = -2                                   # worse than the worst case\n"
    "    px = None\n"
    "    py = None\n"
    "    result = self.is_end()\n"
    "    if result == 'X': return (-1, 0, 0)\n"
    "    elif result == 'O': return (1, 0, 0)\n"
    "    elif result == '.': return (0, 0, 0)\n"
    "    for i in range(0, 3):\n"
    "        for j in range(0, 3):\n"
    "            if self.current_state[i][j] == '.':\n"
    "                self.current_state[i][j] = 'O'\n"
    "                (m, min_i, min_j) = self.min()\n"
    "                if m > maxv:\n"
    "                    maxv = m\n"
    "                    px = i\n"
    "                    py = j\n"
    "                self.current_state[i][j] = '.'\n"
    "    return (maxv, px, py)"))
S.append(Spacer(1, 4))
S.append(code_block(
    "def max_alpha_beta(self, alpha, beta):          # what you add: same loop, plus a window\n"
    "    maxv = -2\n"
    "    px = None\n"
    "    py = None\n"
    "    result = self.is_end()\n"
    "    if result == 'X': return (-1, 0, 0)\n"
    "    elif result == 'O': return (1, 0, 0)\n"
    "    elif result == '.': return (0, 0, 0)\n"
    "    for i in range(0, 3):\n"
    "        for j in range(0, 3):\n"
    "            if self.current_state[i][j] == '.':\n"
    "                self.current_state[i][j] = 'O'\n"
    "                (m, min_i, min_j) = self.min_alpha_beta(alpha, beta)\n"
    "                self.current_state[i][j] = '.'      # undo BEFORE any early return\n"
    "                if m > maxv:\n"
    "                    maxv = m\n"
    "                    px = i\n"
    "                    py = j\n"
    "                if maxv >= beta:                    # MIN above will never allow this: prune\n"
    "                    return (maxv, px, py)\n"
    "                if maxv > alpha:\n"
    "                    alpha = maxv\n"
    "    return (maxv, px, py)"))
S.append(P("min_alpha_beta is the mirror image: start at minv = 2, place 'X', call max_alpha_beta, cut when <b>minv &lt;= alpha</b>, "
           "otherwise lower beta. Call them with (−2, 2). Undo the move <b>before</b> an early return, or the board is left corrupted.", SMALL))
S.append(Spacer(1, 4))
S.append(table([["Position (who is searching)", "Minimax nodes", "Alpha-beta nodes", "Result"],
                ["Empty board, X (MIN) to move: the first \"Recommended move\"", "549,946", "18,297", "0 (draw); recommends (0, 0)"],
                ["AI's reply after X opens in a corner", "59,705", "2,338", "0; O takes the centre"],
                ["AI's reply after X opens in the centre", "55,505", "2,316", "0; O takes a corner"],
                ["AI's reply after X opens on an edge", "63,905", "2,869", "0; O plays (0, 0)"]],
               [70 * mm, 27 * mm, 30 * mm, W - 127 * mm], head_color=TEAL))
S.append(Spacer(1, 4))
S.append(box("exam", "Answers to the lab's questions", bullets([
    "<b>\"What do you notice?\"</b> You can never beat the AI: the best you can get is a draw, and any slip is punished (every X strategy was "
    "tried by code: only draws and O wins). The first recommendation, on the empty board, is slow; later moves are fast because the tree shrinks.",
    "<b>\"Any change in time with alpha-beta?\"</b> Yes: the same value and the same move (checked on all 4,520 reachable positions) with about "
    "<b>30 times fewer nodes</b> from the empty board (549,946 → 18,297) and 13 to 26 times fewer for the AI's first reply. Times vary by "
    "machine; the node counts do not.",
    "549,946 is the size of the whole tic-tac-toe game tree counting the root; there are 255,168 possible complete games."])))

# ---------------------------------------------------------------- 15
S += section(15, "Exam technique", "how a game-tree question is marked")
S.append(box("exam", "Recipe for a minimax / alpha-beta question", bullets([
    "<b>1. Label the levels</b> MAX / MIN (/ chance) down the margin before anything else. Check who moves at the root.",
    "<b>2. Minimax</b>: work bottom-up; write a value in <b>every</b> internal node; give the move (the branch) as well as the root value.",
    "<b>3. Alpha-beta</b>: go strictly left to right, depth-first. Carry [α, β] down; after <b>each</b> child, update and test (MAX: v ≥ β? MIN: v ≤ α?).",
    "<b>4. Mark each cut</b> with a stroke across the edge at the top of the pruned branch, and write the comparison that caused it (\"6 ≤ α = 11\").",
    "<b>5. Write bounds as bounds</b> (≤ 9, ≥ 4) for cut nodes, and state your tie convention (prune on equality).",
    "<b>6. Finish with two sentences</b>: \"alpha-beta gives the same root value as minimax\" and \"the amount pruned depends on move ordering\"."])))
S.append(box("tip", "Common ways to lose marks", bullets([
    "Choosing the biggest leaf instead of backing values up level by level.",
    "Forgetting that α comes from MAX ancestors and β from MIN ancestors (not just the parent).",
    "Missing a cut after the second or third leaf (your handwritten tree: the leaf 2).",
    "Cutting at the first MIN node of the root, where α is still −∞ (tutorial Q1: the 16 must be read).",
    "In expectimax: using a plain average when the probabilities are unequal, or forgetting a terminal child of the root (dice: no re-roll = 7)."])))

# ---------------------------------------------------------------- 16
S += section(16, "Revision questions", "cover the right-hand column and test yourself")
QA = [
    ("What makes search \"adversarial\"?", "Opponent", "Another agent with opposing goals chooses some of the moves, so the answer is a strategy (contingent plan), not a fixed path."),
    ("What is a zero-sum game?", "Sum", "The players' utilities add to a constant: one's gain is the other's loss, so one number per leaf is enough."),
    ("Give the six parts of the game formulation.", "s0 ...", "s0, Player(s), Actions(s), Result(s, a), Terminal-Test(s), Utility(s, p)."),
    ("What is a ply?", "Half", "One move by one player. A 3-ply tree is MAX, MIN, MAX, then the leaves."),
    ("Define the minimax value.", "Optimal play", "Utility at terminals; otherwise the max (MAX to move) or min (MIN to move) of the children's values."),
    ("Time and space of minimax?", "b, m", "Time O(b^m), space O(bm) (depth-first). Complete if the tree is finite; optimal against an optimal opponent."),
    ("Lecture 3/12/8 tree: answer?", "3", "MIN nodes 3, 2, 2; root 3, take the first branch. Alpha-beta prunes 4 and 6 (7 of 9 leaves read)."),
    ("What is generalised minimax?", "Tuples", "For non-zero-sum or multi-player games: leaves hold a utility per player; each player maximises its own component. Lecture root (8, 8, 1)."),
    ("Define α.", "MAX", "The best value MAX can already guarantee on the current path; a lower bound that only rises."),
    ("Define β.", "MIN", "The best value MIN can already guarantee on the current path; an upper bound that only falls."),
    ("When does a MAX node cut? A MIN node?", "≥ β, ≤ α", "MAX: as soon as v ≥ β. MIN: as soon as v ≤ α. The remaining children are skipped."),
    ("Does alpha-beta change the result?", "No", "It returns the same root value and move as minimax; only the number of nodes changes."),
    ("Best-case cost of alpha-beta?", "b^(d/2)", f"About b^(d/2) leaves (exactly b^{CEIL_L}d/2{CEIL_R} + b^{FLOOR_L}d/2{FLOOR_R} − 1): it can search twice as deep in the same time."),
    ("Why does move ordering matter?", "Good first", "Cuts happen when a good move is found early; with the worst order nothing is pruned (b^d)."),
    ("Exercise 2 (lecture): which branches are pruned?", "Option B", "g and l. Root 10."),
    ("2026 exam Q1(b): root value and pruning?", "11", "Root 11, play left; 12 of 19 leaves read; pruned 8, 12, 12, 5 and 7, and the subtree (7, 4)."),
    ("Minimax tutorial Q1: root and prunes?", "10", "Root 10 (MIN nodes 10, 9, 7); prune the leaf 12 under the middle MIN and the subtree (7, 4) on equality."),
    ("What is an evaluation function?", "Estimate", "A fast estimate of the utility of a non-terminal state, used at the cut-off depth; usually a weighted sum of features."),
    ("Tic-tac-toe open lines: best first move at 2 plies?", "Centre", "Centre, backed-up value 1 (corner −1, edge −2)."),
    ("What is the horizon effect?", "Just beyond", "A loss just beyond the cut-off depth is not seen, so the program delays it with pointless moves."),
    ("What is quiescence search?", "Quiet", "Keep searching noisy positions (captures) past the cut-off until they are quiet, so Eval is not misleading."),
    ("Value of a chance node?", "Σ P·V", "The probability-weighted average of its children's values."),
    ("Expectimax vs expectiminimax?", "MIN too", "Expectimax: MAX + chance (random opponent). Expectiminimax: MAX + MIN + chance (backgammon)."),
    ("Why must Eval be linear in utility with chance nodes?", "Averages", "Averaging is not preserved by order-preserving changes: √ of the values can switch the decision (5 vs 4 becomes 1.58 vs 2)."),
    ("Tutorial 3 dice (1, 2, 4): what do you do?", "9", "Re-roll the die showing 1: value 9 (vs 8.75, 8.5 and 7 for no re-roll)."),
    ("Class test Q1(c) cards: answer?", "6, R", "Chance 2, 4, 6, 6; MIN 2 and 6; root 6: choose the right pair."),
    ("Labsheet 5: what do you notice, and what does alpha-beta change?", "Draw", "You cannot beat the AI (draw at best). Alpha-beta: same move, about 30× fewer nodes (549,946 → 18,297)."),
    ("Which famous games are solved?", "1988, 2007", "Connect-4 (1988, first player wins) and checkers (2007, a draw). Tic-tac-toe: a draw."),
]
S.append(qa_table(QA))

# ---------------------------------------------------------------- 17
S += section(17, "Practice problems", "new trees  ·  answers on the next page, checked by code")
t = T(PR1)
S.append(fig(tree_fig(t, "q", width=W, lh=40), "Figure 17. Practice tree for P1-P3 (MAX at the root)."))
S += bullets(["<b>P1.</b> Give the minimax value of every node, the root value and MAX's move.",
              "<b>P2.</b> Run alpha-beta left to right. Which leaves are never read? Give the final [α, β] at each MIN node.",
              "<b>P3.</b> Reorder the children (keeping the tree) so that alpha-beta reads as few leaves as possible. How many? And with the worst order?"])
t = T(PR2, ("max", "chance", "min"))
S.append(fig(tree_fig(t, "q", width=W * 0.7, lh=44), "Figure 18. Practice tree for P4: MAX, chance (probabilities on the edges), MIN, leaves."))
S += bullets(["<b>P4.</b> Compute the value of every node. Which move does MAX choose? Which would plain minimax choose (treating the chance nodes as MIN)?",
              "<b>P5.</b> MAX can take a sure 6, or a gamble: x with probability ¼ and 4 with probability ¾. For which x is the gamble better?",
              "<b>P6.</b> Tic-tac-toe, X to move, board X O . / O X . / . . . (row by row). Compute the open-lines Eval. What does the search find at depth 1?"])
S.append(PageBreak())
S.append(P("Answers", H2))
t = T(PR1); autoname(t)
S.append(fig(tree_fig(t, "mm", names=True, width=W, lh=40), f"P1. MAX nodes 7, 9 | 6, 8 | 3, 9; MIN nodes 7, 6, 3; root <b>7</b>: play the left branch."))
v, rd = run_ab(t)
S.append(fig(tree_fig(t, "ab", names=True, ann=True, width=W, lh=40),
             f"P2. {len(rd)} of {len(leaves(t))} leaves read. C: its first MAX is 6 ≤ α = 7, so the subtree (8, 4, 2) is pruned. "
             f"D: 3 ≤ 7, so (9, 7) is pruned. B = 7 [−∞, 7], C ≤ 6 [7, ∞], D ≤ 3 [7, ∞]."))
S.append(P(f"P3. Best order (MAX children best first, MIN children lowest first): <b>{PR1_NB}</b> leaves. Worst order: <b>{PR1_NW}</b> leaves. "
           "The root value is 7 in every order.", BODY))
t = T(PR2, ("max", "chance", "min"))
S.append(fig(tree_fig(t, "mm", width=W * 0.7, lh=44),
             "P4. MIN nodes 3, 5 | 6, 0. Left = ½·3 + ½·5 = 4; Right = 0.8·6 + 0.2·0 = 4.8. MAX chooses <b>Right</b> (4.8). "
             "Plain minimax would take min at the chance level: Left 3, Right 0, so it would choose Left: it fears the unlikely 0."))
S.append(P("P5. Gamble = ¼x + ¾·4 = ¼x + 3. It beats 6 when ¼x &gt; 3, so <b>x &gt; 12</b> (at x = 12 the two are equal).", BODY))
b6 = PR4
S.append(P(f"P6. Open for X: {lines_open(b6, 'X')} lines (right column, bottom row and both diagonals), open for O: {lines_open(b6, 'O')} "
           f"(right column, bottom row): Eval = <b>{PR4_E}</b>. But X wins at once by playing the bottom-right corner (main diagonal). "
           "Eval is only an estimate: a 1-ply search sees the terminal +1 that Eval misses, which is why we search before evaluating.", BODY))

# ---------------------------------------------------------------- 18
S.append(PageBreak())
S += section(18, "One-page summary", "pin this up")
L = [P("<b>Games</b>", H3)] + bullets([
    "Zero-sum, perfect information, deterministic: minimax.", "Formulation: s0, Player, Actions, Result, Terminal-Test, Utility."], s=SMALL) + \
    [P("<b>Minimax</b>", H3)] + bullets([
    "Back up from the leaves: MAX takes max, MIN takes min.", "Time O(b^m), space O(bm); optimal vs an optimal opponent.",
    "Generalised: tuples, each player maximises its own part."], s=SMALL) + \
    [P("<b>Alpha-beta</b>", H3)] + bullets([
    "α: MAX's guarantee (rises). β: MIN's guarantee (falls).", "Cut at MAX when v ≥ β; at MIN when v ≤ α.",
    "Same answer as minimax. Best order about b^(d/2): twice as deep.", "Mark cuts at the top of the pruned branch; bounds as ≤ / ≥."], s=SMALL) + \
    [P("<b>Cut-off</b>", H3)] + bullets([
    "Depth limit + Eval(s) = w1 f1 + w2 f2 + ...", "Horizon effect; quiescence search; iterative deepening."], s=SMALL)
R_ = [P("<b>Key results</b>", H3)] + bullets([
    "Lecture 3/12/8: root 3; prune 4, 6.", "3-level exercise: root 5. Large exercise: root 2, 10 of 27 leaves.",
    "Exercise 1: f pruned. Exercise 2: g, l (option B).", "Tutorial Q1: root 10; Q2: root 6. Your tree: missed the 2.",
    "Exam 2026 Q1(b): root 11, play left, 12 of 19 leaves.", "Expectimax lecture: 7, 7, 8: Right. Airport 35 min.",
    "Dice (1,2,4): re-roll the 1, value 9.", "Class test cards: chance 2, 4, 6, 6; root 6, R.",
    "Lab: 549,946 vs 18,297 nodes; the AI never loses."], s=SMALL) + \
    [P("<b>Chance</b>", H3)] + bullets([
    "Chance node = Σ P × V. Expectimax: MAX + chance. Expectiminimax: + MIN.", "Eval must be a positive linear function of utility."], s=SMALL) + \
    [P('<font color="#B83280"><b>The logic</b></font>', H3)] + bullets([
    "A cut is safe because a player already has something better elsewhere.", "Perfect ordering only examines one reply at every other level: √b.",
    "Minimax compares; expectimax averages, so scale matters."], s=SMALL)
S += [summary_table(L, R_), Spacer(1, 8)]
S.append(P("<b>Further reading.</b> Russell &amp; Norvig, <i>Artificial Intelligence: A Modern Approach</i>, 4th ed., Ch. 5.1-5.5 · "
           "UC Berkeley CS188, lectures \"Adversarial Search\" and \"Expectimax and Utilities\" (ai.berkeley.edu) · Harvard CS50's "
           "<i>Introduction to AI with Python</i>, lecture 0 (minimax and tic-tac-toe, cs50.harvard.edu/ai) · D. Knuth &amp; R. Moore, \"An analysis "
           "of alpha-beta pruning\", <i>Artificial Intelligence</i> 6, 1975 · J. Schaeffer et al., \"Checkers is solved\", <i>Science</i>, 2007.", TINY))

doc.build(S)
print("wrote", OUT)
