# Builds the printable Week 6 revision notes (A4 PDF): distance measures and dynamic programming (edit distance).
# Run from the repo root:  python3 -I tools/notes/build_week06_pdf.py
# Every number, table and alignment is computed in this file and checked (assert) against the results recorded in
# tools/verify_sources.py ("LECTURE: Distance measures", "TUTORIAL 2", "LAB 2", "FINAL EXAM", "WEEK 6 NOTES").
# The Lab 2 code listings are executed here too, so the printed code is known to run.

import os, sys, math, re
from fractions import Fraction as Fr
from functools import lru_cache
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from notelib import *   # noqa: F401,F403
from reportlab.graphics.shapes import Polygon, Circle, Ellipse, PolyLine
import notelib

# Liberation Sans lacks "∈" and draws "∪" as an empty box: route both through the DejaVu symbol font in every Paragraph.
_BAD = {"∪": sym("∪"), "∈": sym("∈")}
class _GP(notelib.Paragraph):
    def __init__(self, text, *a, **k):
        for c, r in _BAD.items(): text = text.replace(c, r)
        super().__init__(text, *a, **k)
notelib.Paragraph = _GP
Paragraph = _GP

OUT = os.path.join(ROOT, "semester-1", "week-06-dynamic-programming", "Week06_Distances_and_DP_Revision.pdf")
GREEN = HexColor("#3C8D3A")
PATHF = HexColor("#D7EFD3")
SQRT = "√"

# ================================================================ distance functions
def diffs(a, b): return [abs(x - y) for x, y in zip(a, b)]
def L1(a, b): return sum(diffs(a, b))
def L2(a, b): return math.sqrt(sum(d * d for d in diffs(a, b)))
def Linf(a, b): return max(diffs(a, b))
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def norm(a): return math.sqrt(dot(a, a))
def cos(a, b): return dot(a, b) / norm(a) / norm(b)
def jacc(A, B): return Fr(len(A & B), len(A | B))
def dice(A, B): return Fr(2 * len(A & B), len(A) + len(B))
def hamming(a, b): return sum(x != y for x, y in zip(a, b))

def edit(a, b, sub=1, allow_sub=True):
    D = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1): D[i][0] = i
    for j in range(len(b) + 1): D[0][j] = j
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            best = min(D[i - 1][j] + 1, D[i][j - 1] + 1)
            if a[i - 1] == b[j - 1]: best = min(best, D[i - 1][j - 1])
            elif allow_sub: best = min(best, D[i - 1][j - 1] + sub)
            D[i][j] = best
    return D
def lcs(a, b):
    L = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            L[i][j] = L[i - 1][j - 1] + 1 if a[i - 1] == b[j - 1] else max(L[i - 1][j], L[i][j - 1])
    # one LCS, read back
    i, j, out = len(a), len(b), []
    while i and j:
        if a[i - 1] == b[j - 1]: out.append(a[i - 1]); i -= 1; j -= 1
        elif L[i - 1][j] >= L[i][j - 1]: i -= 1
        else: j -= 1
    return L[-1][-1], "".join(out[::-1])
def ded(a, b): return len(a) + len(b) - 2 * lcs(a, b)[0]

def backtrace(a, b, D, sub=1, allow_sub=True):
    """Backtrace preferring match, then substitution, then insertion, then deletion: this reproduces the lecture's
    INTE*NTION / *EXECUTION alignment. Returns (top, bottom, ops, cells on the path)."""
    i, j = len(a), len(b); top, bot, ops, cells = [], [], [], [(i, j)]
    while i or j:
        if i and j and a[i - 1] == b[j - 1] and D[i][j] == D[i - 1][j - 1]:
            top.append(a[i - 1]); bot.append(b[j - 1]); ops.append(" "); i -= 1; j -= 1
        elif allow_sub and i and j and a[i - 1] != b[j - 1] and D[i][j] == D[i - 1][j - 1] + sub:
            top.append(a[i - 1]); bot.append(b[j - 1]); ops.append("s"); i -= 1; j -= 1
        elif j and D[i][j] == D[i][j - 1] + 1:
            top.append("*"); bot.append(b[j - 1]); ops.append("i"); j -= 1
        else:
            top.append(a[i - 1]); bot.append("*"); ops.append("d"); i -= 1
        cells.append((i, j))
    return "".join(top[::-1]), "".join(bot[::-1]), "".join(ops[::-1]), set(cells)

@lru_cache(None)
def calls(i, j):   # calls made by the lab's plain recursion on strings of lengths i and j
    return 1 if i == 0 or j == 0 else 1 + calls(i - 1, j - 1) + calls(i - 1, j) + calls(i, j - 1)

def fv(x, nd=4):
    if isinstance(x, Fr): return str(x) if x.denominator != 1 else str(x.numerator)
    if isinstance(x, float):
        if x.is_integer(): return str(int(x))
        return f"{x:.{nd}f}".rstrip("0").rstrip(".")
    return str(x).replace("-", "−")

# ================================================================ checks: lecture (verify "LECTURE: Distance measures")
for a, b in [((2, 7), (6, 4)), ((5, 5), (9, 8))]:
    assert (L1(a, b), L2(a, b), Linf(a, b)) == (7, 5.0, 4)
X1, Y1 = (1, 2, -1), (2, 1, 1)
assert dot(X1, Y1) == 3 and abs(cos(X1, Y1) - 0.5) < 1e-12 and round(math.degrees(math.acos(cos(X1, Y1)))) == 60
X2, Y2 = (3, -1, 2), (-2, 3, 1)
assert dot(X2, Y2) == -7 and abs(cos(X2, Y2) + 0.5) < 1e-12 and round(math.degrees(math.acos(cos(X2, Y2)))) == 120
DS, DDH, DDS = (10, 50, 200), (200, 50, 10), (20, 5, 1)
COMMON = {k: sum(min(x, y) for x, y in zip(*v)) for k, v in {"sd": (DS, DDH), "ss": (DS, DDS), "dd": (DDH, DDS)}.items()}
COSD = {k: cos(*v) for k, v in {"sd": (DS, DDH), "ss": (DS, DDS), "dd": (DDH, DDS)}.items()}
assert COMMON == {"sd": 70, "ss": 16, "dd": 26} and round(COSD["sd"], 4) == round(COSD["ss"], 4) == 0.1526 and abs(COSD["dd"] - 1) < 1e-12
INDEL = {p: ded(*p) for p in [("mines", "smiles"), ("abcde", "acfdeg"), ("aba", "bab"), ("cart", "score"), ("abcdef", "bdaefc")]}
assert INDEL == {("mines", "smiles"): 3, ("abcde", "acfdeg"): 3, ("aba", "bab"): 2, ("cart", "score"): 5, ("abcdef", "bdaefc"): 4}
for p, v in INDEL.items(): assert edit(*p, allow_sub=False)[-1][-1] == v
assert edit("cart", "score", 1)[-1][-1] == 3 and edit("abcdef", "bdaefc", 1)[-1][-1] == 4
IE2 = edit("INTENTION", "EXECUTION", 2); IE1 = edit("INTENTION", "EXECUTION", 1)
assert IE1[-1][-1] == 5 and IE2[-1][-1] == 8
assert IE2[9] == [9, 8, 9, 10, 11, 12, 11, 10, 9, 8] and IE2[4] == [4, 3, 4, 5, 6, 7, 8, 9, 10, 9]
IE_AL = backtrace("INTENTION", "EXECUTION", IE2, 2)
assert IE_AL[:3] == ("INTE*NTION", "*EXECUTION", "dss is    ")
ST2, ST1 = edit("STALL", "TABLE", 2), edit("STALL", "TABLE", 1)
assert ST2[-1][-1] == 4 and ST1[-1][-1] == 3 and ST2[5] == [5, 4, 3, 4, 3, 4]
ST_AL2, ST_AL1 = backtrace("STALL", "TABLE", ST2, 2), backtrace("STALL", "TABLE", ST1, 1)
assert ST_AL2[:3] == ("STA*LL", "*TABLE", "d  i s") and ST_AL1[:3] == ST_AL2[:3]

# Tutorial 2
TA, TB = {0, 1, 2, 5, 6}, {0, 2, 3, 5, 7, 9}
assert jacc(TA, TB) == Fr(3, 8)
DOCS = {1: "I am Sam", 2: "Sam I am", 3: "I do not like green eggs and ham", 4: "I do not like them Sam I am"}
G2 = {k: [tuple(v.split()[i:i + 2]) for i in range(len(v.split()) - 1)] for k, v in DOCS.items()}
G2S = {k: set(v) for k, v in G2.items()}
PAIRS = [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]
JSP = {p: jacc(G2S[p[0]], G2S[p[1]]) for p in PAIRS}
assert [JSP[p] for p in PAIRS] == [Fr(1, 3), 0, Fr(1, 8), 0, Fr(2, 7), Fr(3, 11)]
UNION = set().union(*G2S.values()); assert len(UNION) == 12
CORP = "I am Sam Sam I am I do not like green eggs and ham I do not like them Sam I am".split()
assert len({tuple(CORP[i:i + 2]) for i in range(len(CORP) - 1)}) == 15
VOCAB = "I am Sam do not like green eggs and ham them".split()
def ctx(pos, r=2):
    v = [0] * len(VOCAB)
    for k in range(max(0, pos - r), min(len(CORP), pos + r + 1)):
        if k != pos: v[VOCAB.index(CORP[k])] += 1
    return tuple(v)
LIKES = [i for i, w in enumerate(CORP) if w == "like"]
V1, V2 = ctx(LIKES[0]), ctx(LIKES[1])
assert V1 == (0, 0, 0, 1, 1, 0, 1, 1, 0, 0, 0) and V2 == (0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 1) and abs(cos(V1, V2) - 0.5) < 1e-12

# Lab 2
assert edit("Shakespeare", "shake spear")[-1][-1] == 3 and calls(11, 11) == 67570078
S = {1: "It might help to re-install Python if possible.", 2: "It can help to install Python again if possible.",
     3: "It can be so helpful to reinstall C++ if possible.", 4: "help It possible Python to re-install if might.",
     5: "I love Python programming."}
WRD = lambda s: set(re.findall(r"[A-Za-z+\-]+", s))
jd = lambda A, B: 1 - len(A & B) / len(A | B)
LAB2 = {k: (edit(S[1], S[k])[-1][-1], jd(set(S[1]), set(S[k])), jd(WRD(S[1]), WRD(S[k]))) for k in range(2, 6)}
assert [v[0] for v in LAB2.values()] == [14, 19, 32, 33]
assert [round(v[1], 4) for v in LAB2.values()] == [0.1818, 0.36, 0.0, 0.2273]
assert [round(v[2], 4) for v in LAB2.values()] == [0.4545, 0.7143, 0.0, 0.9091]

# Final exam 2026 Q3(b): Hamming 1-NN (categorical attributes) - distances as used in week 12
CARS = [("very high", "high", "medium", "high", "no"), ("very high", "medium", "small", "high", "yes"),
        ("high", "very high", "big", "high", "no"), ("high", "medium", "medium", "medium", "yes"),
        ("medium", "very high", "small", "low", "no"), ("medium", "very high", "big", "medium", "yes"),
        ("medium", "high", "medium", "medium", "no"), ("medium", "high", "medium", "high", "yes"),
        ("low", "very high", "big", "low", "no"), ("low", "very high", "big", "medium", "yes")]
CTEST = [("very high", "very high", "big", "medium"), ("low", "medium", "small", "high")]
HAMS = [[hamming(r[:4], t) for r in CARS] for t in CTEST]
assert HAMS == [[3, 3, 2, 3, 3, 1, 3, 4, 2, 1], [3, 1, 3, 3, 3, 4, 4, 3, 3, 3]]

# ================================================================ new numbers for these notes ("WEEK 6 NOTES" in verify_sources.py)
CA, CB, CC = (1, 0), (1, 1), (0, 1)
cd = lambda a, b: 1 - cos(a, b)
assert abs(cd(CA, CC) - 1) < 1e-12 and cd(CA, CB) + cd(CB, CC) < 0.59          # 1 - cos breaks the triangle inequality
ANG = lambda a, b: math.degrees(math.acos(min(1, cos(a, b))))
assert abs(ANG(CA, CC) - (ANG(CA, CB) + ANG(CB, CC))) < 1e-9                   # the angle does not
assert hamming("karolin", "kathrin") == 3 and dice(TA, TB) == Fr(6, 11)
assert edit("teh", "the")[-1][-1] == 2
CALLS_T = [(n, calls(n, n), (n + 1) ** 2) for n in (2, 4, 6, 8, 10, 11, 12)]
# shortest path by dynamic programming (Bellman-Ford style value iteration) on a small graph
BG = {"S": [("A", 1), ("B", 4)], "A": [("B", 2), ("G", 6)], "B": [("G", 1)], "G": []}
INF = float("inf")
V = {s: (0 if s == "G" else INF) for s in BG}; VIT = [dict(V)]
while True:
    NV = {s: (0 if s == "G" else min((c + V[t] for t, c in BG[s]), default=INF)) for s in BG}
    if NV == V: break
    V = NV; VIT.append(dict(V))
assert [VIT[k]["S"] for k in range(len(VIT))] == [INF, INF, 5, 4] and VIT[-1] == {"S": 4, "A": 3, "B": 1, "G": 0}
# grid path finding by DP (moves right or down; cost of entering each cell)
GRID = [[1, 3, 1, 2], [1, 5, 1, 3], [4, 2, 1, 1], [2, 1, 4, 1]]
GM = [[0] * 4 for _ in range(4)]
for i in range(4):
    for j in range(4):
        prev = [GM[i - 1][j]] * (i > 0) + [GM[i][j - 1]] * (j > 0)
        GM[i][j] = GRID[i][j] + (min(prev) if prev else 0)
assert GM[3][3] == 9
gp, (i, j) = [(3, 3)], (3, 3)
while (i, j) != (0, 0):
    if i and (not j or GM[i - 1][j] <= GM[i][j - 1]): i -= 1
    else: j -= 1
    gp.append((i, j))
GPATH = set(gp)
assert sum(GRID[a][b] for a, b in GPATH) == 9
# practice
PP, PQ = (1, -2, 3), (4, 2, -1)
assert (L1(PP, PQ), Linf(PP, PQ)) == (11, 4) and abs(L2(PP, PQ) - math.sqrt(41)) < 1e-12
sh = lambda w: {w[i:i + 2] for i in range(len(w) - 1)}
NA, NB = sh("night"), sh("nacht")
assert jacc(NA, NB) == Fr(1, 7) and dice(NA, NB) == Fr(1, 4)
assert abs(cos((3, 4), (4, 3)) - 0.96) < 1e-12
KS1, KS2 = edit("kitten", "sitting", 1), edit("kitten", "sitting", 2)
assert KS1[-1][-1] == 3 and KS2[-1][-1] == 5
KS_AL = backtrace("kitten", "sitting", KS1, 1)
SS_L = lcs("SUNDAY", "SATURDAY"); assert SS_L[0] == 5 and ded("SUNDAY", "SATURDAY") == 4 and edit("SUNDAY", "SATURDAY")[-1][-1] == 3
PGRID = [[2, 1, 3], [4, 1, 1], [1, 5, 2]]
PGM = [[0] * 3 for _ in range(3)]
for i in range(3):
    for j in range(3):
        prev = [PGM[i - 1][j]] * (i > 0) + [PGM[i][j - 1]] * (j > 0)
        PGM[i][j] = PGRID[i][j] + (min(prev) if prev else 0)
assert PGM[2][2] == 7

# ================================================================ Lab 2 listings (executed, so the printed code is known to run)
LST_REC = '''def edDistRecursive(x, y):
    if len(x) == 0: return len(y)
    if len(y) == 0: return len(x)
    delt = 1 if x[-1] != y[-1] else 0
    diag = edDistRecursive(x[:-1], y[:-1]) + delt
    vert = edDistRecursive(x[:-1], y) + 1
    horz = edDistRecursive(x, y[:-1]) + 1
    return min(diag, vert, horz)'''
LST_MEMO = '''def edDistRecursiveMemo(x, y, memo=None):
    if memo is None: memo = {}
    if len(x) == 0: return len(y)
    if len(y) == 0: return len(x)
    if (len(x), len(y)) in memo:                  # solved this prefix pair before?
        return memo[(len(x), len(y))]
    delt = 1 if x[-1] != y[-1] else 0
    diag = edDistRecursiveMemo(x[:-1], y[:-1], memo) + delt
    vert = edDistRecursiveMemo(x[:-1], y, memo) + 1
    horz = edDistRecursiveMemo(x, y[:-1], memo) + 1
    ans = min(diag, vert, horz)
    memo[(len(x), len(y))] = ans                  # remember it
    return ans'''
LST_DP = '''import numpy

def edDistDp(x, y):
    D = numpy.zeros((len(x) + 1, len(y) + 1), dtype=int)
    D[0, 1:] = range(1, len(y) + 1)              # row 0: 0, 1, 2, ...
    D[1:, 0] = range(1, len(x) + 1)              # column 0
    for i in range(1, len(x) + 1):
        for j in range(1, len(y) + 1):
            delt = 1 if x[i-1] != y[j-1] else 0
            D[i, j] = min(D[i-1, j-1] + delt,     # substitute (or match)
                          D[i-1, j] + 1,          # delete
                          D[i, j-1] + 1)          # insert
    return D[len(x), len(y)]'''
_ns = {}
exec(LST_REC + "\n" + LST_MEMO + "\n" + LST_DP, _ns)
assert _ns["edDistRecursive"]("kitten", "sitting") == 3
assert _ns["edDistRecursiveMemo"]("Shakespeare", "shake spear") == 3 and _ns["edDistDp"]("Shakespeare", "shake spear") == 3
assert int(_ns["edDistDp"](S[1], S[2])) == 14

# ================================================================ drawing helpers
def fig(drawing, caption): return KeepTogether([drawing, P(caption, CAP)])

def grid_distances():
    d = Drawing(W, 175); s = 18; x0, y0 = 30, 20
    for k in range(9):
        d.add(Line(x0 + k * s, y0, x0 + k * s, y0 + 8 * s, strokeColor=RULE, strokeWidth=0.5))
        d.add(Line(x0, y0 + k * s, x0 + 8 * s, y0 + k * s, strokeColor=RULE, strokeWidth=0.5))
    for k in range(0, 9, 2):
        d.add(String(x0 + k * s, y0 - 10, str(k), fontName="Body", fontSize=6.5, fillColor=GREY, textAnchor="middle"))
        d.add(String(x0 - 7, y0 + k * s - 2, str(k), fontName="Body", fontSize=6.5, fillColor=GREY, textAnchor="end"))
    P_ = lambda x, y: (x0 + x * s, y0 + y * s)
    a, b = P_(2, 7), P_(6, 4)
    d.add(PolyLine([a[0], a[1], b[0], a[1], b[0], b[1]], strokeColor=TEAL, strokeWidth=2.4))
    ln = Line(a[0], a[1], b[0], b[1], strokeColor=ORANGE, strokeWidth=1.8); ln.strokeDashArray = [4, 2]; d.add(ln)
    for (x, y), nm in [(a, "a (2, 7)"), (b, "b (6, 4)")]:
        d.add(Circle(x, y, 4, fillColor=NAVY, strokeColor=NAVY)); d.add(String(x + 6, y + 4, nm, fontName="Body-B", fontSize=7.5, fillColor=NAVY))
    d.add(String((a[0] + b[0]) / 2, a[1] + 4, "|2 − 6| = 4", fontName="Body", fontSize=7, fillColor=TEAL, textAnchor="middle"))
    d.add(String(b[0] + 5, (a[1] + b[1]) / 2, "|7 − 4| = 3", fontName="Body", fontSize=7, fillColor=TEAL))
    tx = x0 + 8 * s + 40
    rows = [("Manhattan (L1)", TEAL, "4 + 3 = 7", "walk the streets: only horizontal and vertical moves"),
            ("Euclidean (L2)", ORANGE, f"{SQRT}(4² + 3²) = 5", "straight line, as the crow flies"),
            ("Chebyshev (L" + "∞)", PURPLE, "max(4, 3) = 4", "a chess king: diagonal moves cost 1")]
    for k, (nm, col, val, why) in enumerate(rows):
        y = 140 - k * 42
        d.add(String(tx, y, nm, fontName="Body-B", fontSize=8.5, fillColor=col))
        d.add(String(tx, y - 12, val, fontName="Body", fontSize=8.2))
        d.add(String(tx, y - 23, why, fontName="Body-I", fontSize=7.4, fillColor=GREY))
    return d

def unit_balls():
    d = Drawing(W, 120); r = 42
    for k, (nm, col) in enumerate([("p = 1 (Manhattan)", TEAL), ("p = 2 (Euclidean)", ORANGE), ("p = ∞ (Chebyshev)", PURPLE)]):
        cx, cy = 85 + k * 165, 62
        d.add(Line(cx - 55, cy, cx + 55, cy, strokeColor=RULE)); d.add(Line(cx, cy - 52, cx, cy + 52, strokeColor=RULE))
        if k == 0: d.add(Polygon([cx + r, cy, cx, cy + r, cx - r, cy, cx, cy - r], fillColor=HexColor("#E2F3EF"), strokeColor=col, strokeWidth=1.6))
        if k == 1: d.add(Circle(cx, cy, r, fillColor=HexColor("#FCEBDD"), strokeColor=col, strokeWidth=1.6))
        if k == 2: d.add(Rect(cx - r, cy - r, 2 * r, 2 * r, fillColor=HexColor("#EEE8F9"), strokeColor=col, strokeWidth=1.6))
        d.add(String(cx, 2, nm, fontName="Body-B", fontSize=8, fillColor=col, textAnchor="middle"))
    return d

def venn():
    d = Drawing(W, 120); cx = W / 2
    d.add(Circle(cx - 38, 62, 52, fillColor=HexColor("#E3ECF7"), strokeColor=NAVY, strokeWidth=1.2))
    d.add(Circle(cx + 38, 62, 52, fillColor=None, strokeColor=RED, strokeWidth=1.2))
    d.add(String(cx - 38, 118, "A", fontName="Body-B", fontSize=9, fillColor=NAVY, textAnchor="middle"))
    d.add(String(cx + 38, 118, "B", fontName="Body-B", fontSize=9, fillColor=RED, textAnchor="middle"))
    for t, x, y in [("1", cx - 66, 70), ("6", cx - 62, 48)]: d.add(String(x, y, t, fontName="Body-B", fontSize=10, textAnchor="middle"))
    for t, x, y in [("0", cx, 74), ("2", cx, 58), ("5", cx, 42)]: d.add(String(x, y, t, fontName="Body-B", fontSize=10, fillColor=GREEN, textAnchor="middle"))
    for t, x, y in [("3", cx + 58, 78), ("7", cx + 70, 58), ("9", cx + 56, 38)]: d.add(String(x, y, t, fontName="Body-B", fontSize=10, textAnchor="middle"))
    d.add(String(cx + 110, 80, "|A ∩ B| = 3 (green)", fontName="Body", fontSize=8, fillColor=GREEN))
    d.add(String(cx + 110, 66, "|A ∪ B| = 8", fontName="Sym", fontSize=8))
    d.add(String(cx + 110, 48, "J(A, B) = 3/8 = 0.375", fontName="Body-B", fontSize=8.5, fillColor=NAVY))
    d.add(String(cx + 110, 34, "Jaccard distance = 5/8", fontName="Body", fontSize=8))
    return d

def angle_pic():
    d = Drawing(W, 130); ox, oy = 60, 18
    def vec(x, y, col, nm, w=2):
        d.add(Line(ox, oy, ox + x, oy + y, strokeColor=col, strokeWidth=w))
        a = math.atan2(y, x); hx, hy = ox + x, oy + y
        d.add(Polygon([hx, hy, hx - 8 * math.cos(a - 0.35), hy - 8 * math.sin(a - 0.35), hx - 8 * math.cos(a + 0.35), hy - 8 * math.sin(a + 0.35)],
                      fillColor=col, strokeColor=col))
        d.add(String(hx + 4, hy + 2, nm, fontName="Body-B", fontSize=8, fillColor=col))
    vec(170, 34, NAVY, "DD (Dhoni article)")
    vec(34, 6.8, TEAL, "", 3.2); d.add(String(ox + 40, oy - 10, "Dd = DD / 10", fontName="Body-B", fontSize=8, fillColor=TEAL))
    vec(60, 100, RED, "Ds (Sachin article)")
    d.add(String(ox + 34, oy + 26, "θ", fontName="Body-B", fontSize=11, fillColor=ORANGE))
    d.add(String(W - 175, 90, "Cosine compares directions only:", fontName="Body-B", fontSize=8, fillColor=NAVY))
    d.add(String(W - 175, 76, f"cos(DD, Dd) = 1 (same direction)", fontName="Body", fontSize=8))
    d.add(String(W - 175, 62, f"cos(Ds, DD) = cos(Ds, Dd) = {COSD['sd']:.4f}", fontName="Body", fontSize=8))
    d.add(String(W - 175, 48, "length (document size) is ignored", fontName="Body-I", fontSize=7.6, fillColor=GREY))
    d.add(String(W - 175, 34, "(schematic 2-D drawing of 3-D vectors)", fontName="Body-I", fontSize=7, fillColor=GREY))
    return d

def recurrence_pic():
    d = Drawing(W, 96); cw, ch = 70, 26; x0, y0 = 8, 10; gx, gy = 40, 22
    pos = {"TL": (x0, y0 + ch + gy), "TR": (x0 + cw + gx, y0 + ch + gy), "BL": (x0, y0), "BR": (x0 + cw + gx, y0)}
    txt = {"TL": "D(i−1, j−1)", "TR": "D(i−1, j)", "BL": "D(i, j−1)", "BR": "D(i, j)"}
    for k, (x, y) in pos.items():
        d.add(Rect(x, y, cw, ch, fillColor=PATHF if k == "BR" else LIGHT, strokeColor=NAVY, strokeWidth=0.8))
        d.add(String(x + cw / 2, y + 9, txt[k], fontName="Body-B", fontSize=8, fillColor=NAVY, textAnchor="middle"))
    bx, by = pos["BR"]
    arrow(d, pos["TL"][0] + cw, pos["TL"][1], bx + 6, by + ch, col=ORANGE)
    arrow(d, bx + cw / 2, pos["TR"][1], bx + cw / 2, by + ch, col=TEAL)
    arrow(d, pos["BL"][0] + cw, by + ch / 2, bx, by + ch / 2, col=PURPLE)
    lx = bx + cw + 22
    for k, (col, t) in enumerate([(ORANGE, "diagonal: + 0 if letters match, else + sub cost"),
                                  (TEAL, "from above: + 1 (delete a source letter)"),
                                  (PURPLE, "from the left: + 1 (insert a target letter)")]):
        y = 64 - k * 20
        d.add(Line(lx, y + 3, lx + 18, y + 3, strokeColor=col, strokeWidth=2))
        d.add(String(lx + 24, y, t, fontName="Body", fontSize=7.8, fillColor=col))
    d.add(String(lx + 24, 4, "D(i, j) = the smallest of the three", fontName="Body-B", fontSize=7.8, fillColor=NAVY))
    return d

def dp_table(a, b, D, path=None, cw=None, head_color=NAVY):
    path = path or set()
    rows = [["", "#"] + list(b)] + [[("#" if i == 0 else a[i - 1])] + [str(v) for v in D[i]] for i in range(len(a) + 1)]
    n = len(b) + 2; cw = cw or min(13 * mm, (W - 10) / n)
    data = [[Paragraph(f"<b>{c}</b>", CELLC) if (r == 0 or k == 0) else Paragraph(c, CELLC) for k, c in enumerate(row)] for r, row in enumerate(rows)]
    t = Table(data, colWidths=[cw] * n)
    st_ = [("GRID", (0, 0), (-1, -1), 0.5, RULE), ("BACKGROUND", (0, 0), (-1, 0), LIGHT), ("BACKGROUND", (0, 0), (0, -1), LIGHT),
           ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]
    for (i, j) in path:
        st_ += [("BACKGROUND", (j + 1, i + 1), (j + 1, i + 1), PATHF), ("BOX", (j + 1, i + 1), (j + 1, i + 1), 1.2, GREEN)]
    t.setStyle(TableStyle(st_))
    return t

def align_table(al):
    top, bot, ops = al[:3]
    OPN = {"d": "del", "i": "ins", "s": "sub", " ": ""}
    col = {"d": RED, "i": PURPLE, "s": ORANGE, " ": GREY}
    data = [[Paragraph(f"<b>{c}</b>", CELLC) for c in top], [Paragraph(f"<b>{c}</b>", CELLC) for c in bot],
            [Paragraph(f'<font color="{col[o].hexval()}"><b>{OPN[o]}</b></font>', CELLC) for o in ops]]
    t = Table(data, colWidths=[11 * mm] * len(top))
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, 1), 0.5, RULE), ("BACKGROUND", (0, 0), (-1, 0), HexColor("#E3ECF7")),
                           ("BACKGROUND", (0, 1), (-1, 1), HexColor("#FBE4E1")), ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    return t

def grid_dp_pic(G, M, path):
    n = len(G); s = 34; d = Drawing(W, n * s + 30)
    for k, (title, show) in enumerate([("cost of entering each cell", "G"), ("M = cheapest cost to reach the cell", "M")]):
        x0 = 40 + k * 230; y0 = 8
        d.add(String(x0 + n * s / 2, n * s + 16, title, fontName="Body-B", fontSize=8, fillColor=NAVY, textAnchor="middle"))
        for i in range(n):
            for j in range(n):
                on = (i, j) in path
                d.add(Rect(x0 + j * s, y0 + (n - 1 - i) * s, s, s, fillColor=PATHF if on else colors.white, strokeColor=GREEN if on else RULE,
                           strokeWidth=1.2 if on else 0.6))
                v = G[i][j] if show == "G" else M[i][j]
                d.add(String(x0 + j * s + s / 2, y0 + (n - 1 - i) * s + s / 2 - 4, str(v), fontName="Body-B", fontSize=10,
                             fillColor=NAVY if show == "M" else colors.black, textAnchor="middle"))
        d.add(String(x0 - 4, y0 + (n - 1) * s + s / 2 - 3, "start", fontName="Body-I", fontSize=7, fillColor=GREY, textAnchor="end"))
        d.add(String(x0 + n * s + 4, y0 + s / 2 - 3, "goal", fontName="Body-I", fontSize=7, fillColor=GREY))
    return d

# ================================================================ story
doc = make_doc(OUT, "Week 6  ·  Distances and dynamic programming", "Week 6: Distance Measures and Dynamic Programming - Revision notes",
               "Metrics, L1/L2/L-infinity, Jaccard, cosine, Hamming, edit distance, dynamic programming, Tutorial 2 and Lab 2")
S_ = []
S_ += [Cover("ICT 2210Y(3)  ·  SEMESTER 1  ·  WEEK 6", "Distance Measures", "and Dynamic Programming",
             "How far apart are two points, sets, documents or strings? And how to compute it fast",
             "Revision notes  ·  Distance Measures lecture, Tutorial 2, Lab 2, AIMA 22.1-22.2, Jurafsky & Martin 2.5"),
       Spacer(1, 12)]
S_.append(P("What you must be able to do (catalogue learning outcomes)", H2))
S_ += bullets([f"{BOX} <b>Apply dynamic programming in AI</b> (e.g. reinforcement learning, path finding, NLP).",
               f"{BOX} <b>Implement dynamic programming for the edit-distance measure</b> in NLP.",
               f"{BOX} Choose and compute the right <b>distance measure</b>, including distances used as heuristics (week 4)."])
S_.append(P("How these notes are colour-coded", H2))
S_ += [legend_table(), Spacer(1, 8)]
S_.append(P("Contents", H2))
TOC = [["1", "Distances as heuristics (A* recap)"], ["2", "What makes a distance a metric"], ["3", "Distances between vectors: L1, L2, L∞, Minkowski"],
       ["4", "Sets and strings: Jaccard, Dice, Hamming"], ["5", "Cosine similarity and cosine distance"],
       ["6", "Tutorial 2 worked (Jaccard, k-grams, cosine)"], ["7", "Choosing a measure"], ["8", "Edit distance with insertions and deletions"],
       ["9", "Dynamic programming: the idea"], ["10", "Minimum edit distance by dynamic programming"], ["11", "Lecture exercise: STALL → TABLE"],
       ["12", "Dynamic programming beyond NLP: path finding and RL"], ["13", "Lab 2: three implementations and a plagiarism check"],
       ["14", "Exam technique"], ["15", "Revision questions"], ["16", "Practice problems, with answers"], ["17", "One-page summary"]]
S_ += [toc_table(TOC), Spacer(1, 8)]
S_.append(box("lect", "What to expect", bullets([
    "Neither past paper has an edit-distance question yet, but the lecture leaves <b>two exercises blank</b> (abcdef/bdaefc and STALL/TABLE): "
    "both are worked in full here. A DP table with its backtrace is the natural exam question for the catalogue outcome.",
    "Distances reappear in the <b>2026 final exam</b>: Q3(b) is 1-nearest-neighbour on categorical data (Hamming distance, section 4) and Q3(c) "
    "is k-means with Manhattan distance.",
    "Always <b>state the convention</b>: substitution cost 1 or 2, and which cosine distance (1 − cos or the angle)."])))

# ---------------------------------------------------------------- 1
S_ += section(1, "Distances as heuristics (A* recap)", "slides 2-4  ·  week 4")
S_.append(P("A* pops the node with the lowest f(n) = g(n) + h(n). On a grid, the heuristic h is a <b>distance</b> to the goal, and which "
            "distance is admissible depends on how the agent may move:", BODY))
S_.append(table([["Allowed moves", "Admissible heuristic", "Why"],
                 ["4 directions (up, down, left, right)", "<b>Manhattan</b> distance (L1)", "each move changes one coordinate by 1"],
                 ["8 directions, diagonal costs 1", "<b>Chebyshev / diagonal</b> distance (L∞)", "a diagonal move fixes both coordinates at once"],
                 ["any direction", "<b>Euclidean</b> distance (L2)", "the straight line is the shortest possible"]],
                [52 * mm, 56 * mm, W - 108 * mm], head_color=TEAL))
S_.append(Spacer(1, 4))
S_.append(fig(grid_distances(), "Figure 1. The lecture's example: a = (2, 7), b = (6, 4). The same pair is 7, 5 or 4 apart depending on the measure."))
S_.append(box("tip", "\"Good\" vs perfect paths (slide 3)", "You may trade optimality for speed by reweighting: f = g + w·h with w &gt; 1 "
              "(weighted A*) expands fewer nodes but can return a path up to w times the optimum. Using L1 on an 8-direction grid has the same "
              "effect: it overestimates, so A* is faster but no longer guaranteed optimal."))

# ---------------------------------------------------------------- 2
S_ += section(2, "What makes a distance a metric", "slide 5")
S_.append(box("def", "The four metric axioms", [
    table([["", "Axiom", "In words"],
           ["M1", "d(a, b) ≥ 0", "non-negativity"],
           ["M2", "d(a, b) = 0 if and only if a = b", "identity: zero only for the same object"],
           ["M3", "d(a, b) = d(b, a)", "symmetry"],
           ["M4", "d(a, b) ≤ d(a, c) + d(c, b)", "triangle inequality: no shortcut through a third point"]],
          [12 * mm, 60 * mm, inner_w() - 72 * mm], head_color=NAVY)]))
S_.append(table([["Measure", "Metric?", "Note"],
                 ["L1, L2, L∞ (any Lp with p ≥ 1)", "yes", ""],
                 ["Jaccard distance 1 − J", "yes", "M1-M3 are easy; M4 \"requires more effort\" (slide) but holds"],
                 ["Hamming, edit distance (unit costs)", "yes", "edit distance with substitution cost 2 is also a metric"],
                 ["Cosine distance 1 − cos θ", "<b>no</b>", "breaks M4 (see the box below), and M2: cos(a, 10a) = 1, so d = 0 for a ≠ 10a"],
                 ["Angle θ = arccos(cos)", "yes, between directions", "but still 0 for vectors pointing the same way"]],
                [58 * mm, 30 * mm, W - 88 * mm], head_color=TEAL))
S_.append(Spacer(1, 4))
S_.append(box("deeper", "Why 1 − cos θ is not a true metric", [
    P(f"Take a = (1, 0), b = (1, 1), c = (0, 1). Then d(a, c) = 1 − cos 90° = <b>1</b>, but d(a, b) + d(b, c) = 2 × (1 − cos 45°) = "
      f"<b>{cd(CA, CB) + cd(CB, CC):.3f}</b>. Going via b is \"shorter\" than going directly: the triangle inequality fails.", BODY),
    P("The angle itself (90° = 45° + 45°) does satisfy it. That is why some texts define the cosine distance as the angle θ ∈ [0, π], "
      "which is the range the lecture slide quotes. 1 − cos θ is still useful for ranking documents; it is just not a metric.", BODY)]))

# ---------------------------------------------------------------- 3
S_ += section(3, "Distances between vectors: L1, L2, L∞, Minkowski", "slides 6-10")
S_.append(box("def", "The Lp family (Minkowski distance)", [
    P("L<sub>p</sub>(a, b) = ( Σ |a<sub>i</sub> − b<sub>i</sub>|<super>p</super> )<super>1/p</super>", BODY),
    table([["p", "Name", "Formula", "(2, 7) vs (6, 4)"],
           ["1", "Manhattan, city block, taxicab", "Σ |a<sub>i</sub> − b<sub>i</sub>|", "4 + 3 = <b>7</b>"],
           ["2", "Euclidean", f"{SQRT}Σ (a<sub>i</sub> − b<sub>i</sub>)²", f"{SQRT}(16 + 9) = <b>5</b>"],
           ["∞", "Chebyshev, chessboard", "max |a<sub>i</sub> − b<sub>i</sub>|", "max(4, 3) = <b>4</b>"]],
          [10 * mm, 50 * mm, 48 * mm, inner_w() - 108 * mm], head_color=NAVY),
    P("Always L∞ ≤ L2 ≤ L1. The slide's second figure, a(5, 5) and b(9, 8), has the same differences (4, 3), so the same three answers.", BODY)]))
S_.append(fig(unit_balls(), "Figure 2. All points at distance 1 from the centre (the \"unit circle\") under each measure: a diamond, a circle and a square."))
S_.append(box("tip", "Exam habit", "Write the coordinate differences first (|2 − 6| = 4, |7 − 4| = 3), then combine them: add (L1), square-add-root (L2) "
              "or take the largest (L∞). Most mistakes come from mixing signs before taking absolute values."))

# ---------------------------------------------------------------- 4
S_ += section(4, "Sets and strings: Jaccard, Dice, Hamming", "slides 11-13, 22-23  ·  Tutorial 2")
S_.append(box("def", "Jaccard similarity and distance", [
    P("J(A, B) = |A ∩ B| / |A ∪ B|  (between 0 and 1).  Jaccard <b>distance</b> d<sub>J</sub> = 1 − J(A, B).", BODY),
    P("Sets ignore order and repetition. Documents become sets of words, of word k-grams, or of character k-grams (shingles).", BODY)]))
S_.append(fig(venn(), "Figure 3. Tutorial 2 Q1(a): A = {0, 1, 2, 5, 6}, B = {0, 2, 3, 5, 7, 9}."))
S_.append(table([["Measure", "Formula", "Example"],
                 ["Sørensen-Dice", "2|A ∩ B| / (|A| + |B|)", f"Tutorial sets: 2 × 3 / (5 + 6) = <b>{fv(dice(TA, TB))}</b> ≈ {float(dice(TA, TB)):.3f} (Jaccard 3/8)"],
                 ["Hamming", "number of positions where two equal-length strings differ", "karolin vs kathrin: r/t, o/h, l/r differ: <b>3</b>"],
                 ["Hamming on records", "number of attributes that differ", "used for categorical data (2026 exam Q3(b), below)"]],
                [30 * mm, 66 * mm, W - 96 * mm], head_color=TEAL))
S_.append(Spacer(1, 4))
hrows = [["Row", "Buying", "Maint", "Lug_boot", "Safety", "Class", "Hamming to x1"]]
for k, r in enumerate(CARS):
    hrows.append([str(k + 1), r[0], r[1], r[2], r[3], r[4], f"<b>{HAMS[0][k]}</b>" if HAMS[0][k] == 1 else str(HAMS[0][k])])
S_.append(KeepTogether([P("Exam link: 2026 final, Q3(b), 1-nearest neighbour with Hamming distance", H3),
                        P(f"x1 = ({', '.join(CTEST[0])}). Count the attributes that differ from each training row:", BODY),
                        table(hrows, [12 * mm, 26 * mm, 26 * mm, 26 * mm, 24 * mm, 18 * mm, W - 132 * mm], head_color=NAVY),
                        Spacer(1, 3),
                        P("Rows 6 and 10 are both at distance 1, and both are <b>yes</b>: 1-NN predicts yes. For x2 = (low, medium, small, high) the only "
                          "row at distance 1 is row 2 (yes). The full question is worked in the week 12 notes.", BODY)]))

# ---------------------------------------------------------------- 5
S_ += section(5, "Cosine similarity and cosine distance", "slides 14-21")
S_.append(box("def", "Cosine similarity", [
    P("cos θ = a·b / (‖a‖ ‖b‖), between −1 and 1 (between 0 and 1 for counts). It compares <b>direction only</b>, not length.", BODY),
    P("Two distance conventions: <b>1 − cos θ</b> ∈ [0, 2], or the <b>angle θ = arccos(cos θ)</b> ∈ [0, π]. Say which one you use.", BODY)]))
S_.append(box("warn", "Errors in the slides", bullets([
    "The formula slide defines d<sub>cos</sub> = 1 − cos θ but then says d ∈ [0, π]: that range belongs to the angle definition.",
    "A later slide writes θ = arccos(1 − p1·p2 / (‖p1‖‖p2‖)). The correct formula is θ = arccos(p1·p2 / (‖p1‖‖p2‖)).",
    "The worked example computes 1 − s = 1/2 and then says \"θ is 60 degrees, so that is the cosine distance\". Both numbers are right "
    "for their own definition; give both."])))
S_.append(table([["Vectors", "a·b", "‖a‖, ‖b‖", "cos θ", "1 − cos θ", "θ"],
                 ["x = (1, 2, −1), y = (2, 1, 1) (lecture)", "2 + 2 − 1 = 3", f"{SQRT}6, {SQRT}6", "3/6 = 0.5", "0.5", "60°"],
                 ["(3, −1, 2), (−2, 3, 1) (lecture exercise)", "−6 − 3 + 2 = −7", f"{SQRT}14, {SQRT}14", "−0.5", "1.5", "120°"]],
                [56 * mm, 26 * mm, 22 * mm, 20 * mm, 20 * mm, W - 144 * mm], head_color=TEAL))
S_.append(Spacer(1, 6))
S_.append(P("Why documents need cosine: the lecture's Sachin / Dhoni example", H3))
S_.append(P("Word counts for (Dhoni, Cricket, Sachin): Ds (Sachin article) = (10, 50, 200), DD (Dhoni article) = (200, 50, 10), "
            "Dd = (20, 5, 1), a short extract of DD.", BODY))
S_.append(table([["Pair", "\"Common words\" (sum of the smaller counts)", "Cosine similarity", "Verdict"],
                 ["Ds, DD", str(COMMON["sd"]), f"{COSD['sd']:.4f}", "different topics"],
                 ["Ds, Dd", str(COMMON["ss"]), f"{COSD['ss']:.4f}", "different topics"],
                 ["DD, Dd", str(COMMON["dd"]), "1.0", "<b>same topic</b> (Dd = DD / 10)"]],
                [24 * mm, 66 * mm, 30 * mm, W - 120 * mm], head_color=NAVY))
S_.append(Spacer(1, 3))
S_.append(fig(angle_pic(), "Figure 4. Counting common words says Ds and DD are the most similar pair (70), only because both are long. "
                           "Cosine ignores length and finds that DD and its extract Dd point the same way."))

# ---------------------------------------------------------------- 6
S_ += section(6, "Tutorial 2 worked (Jaccard, k-grams, cosine)", "Tutorial2.pdf")
S_.append(P("Q1(a): A ∩ B = {0, 2, 5}, A ∪ B = {0, 1, 2, 3, 5, 6, 7, 9}: <b>JS = 3/8 = 0.375</b> (Jaccard distance 0.625).", BODY))
S_.append(P("Q1(b): the 2-gram (word pair) set of each document", H3))
S_.append(table([["Doc", "Text", "Its 2-grams"]] +
                [[f"D{k}", DOCS[k], ", ".join(f"[{a} {b}]" for a, b in G2[k])] for k in range(1, 5)],
                [12 * mm, 52 * mm, W - 64 * mm], head_color=TEAL))
S_.append(Spacer(1, 3))
S_.append(table([["Pair", "Shared 2-grams", "|∩| / |∪|", "JS"]] +
                [[f"D{i}, D{j}", ", ".join(f"[{a} {b}]" for a, b in sorted(G2S[i] & G2S[j])) or "none",
                  f"{len(G2S[i] & G2S[j])} / {len(G2S[i] | G2S[j])}", f"<b>{fv(JSP[(i, j)])}</b>" + (f" ≈ {float(JSP[(i, j)]):.3f}" if JSP[(i, j)] not in (0,) and JSP[(i, j)].denominator not in (1, 8) else "")]
                 for i, j in PAIRS],
                [22 * mm, 70 * mm, 28 * mm, W - 120 * mm], head_color=NAVY))
S_.append(Spacer(1, 4))
S_.append(box("warn", "Error in the tutorial sheet", "The sheet's list of 2-grams for D1 ∪ D2 ∪ D3 ∪ D4 contains [Sam Sam] and [am I], which occur in no "
              "single document: they only appear if the four documents are glued into one text (and then [ham I] is missing). The true union of the "
              f"documents' 2-gram sets has <b>{len(UNION)}</b> elements. Use each document's own set, as above."))
S_.append(P("Q1(c): cosine between the two context vectors of \"like\" (CBOW, window r = 2)", H3))
S_.append(table([["Coordinates", "I", "am", "Sam", "do", "not", "like", "green", "eggs", "and", "ham", "them"],
                 ["v1 (... do not <b>like</b> green eggs ...)"] + [str(x) for x in V1],
                 ["v2 (... do not <b>like</b> them Sam ...)"] + [str(x) for x in V2]],
                [52 * mm] + [(W - 52 * mm) / 11] * 11, head_color=TEAL))
S_.append(Spacer(1, 3))
S_.append(P("v1·v2 = 2 (do, not), ‖v1‖ = ‖v2‖ = √4 = 2, so <b>cos θ = 2 / 4 = 0.5</b>: cosine distance 1 − 0.5 = <b>0.5</b>, angle θ = <b>60°</b> (π/3). "
            "The two uses of \"like\" share half their context.", BODY))

# ---------------------------------------------------------------- 7
S_ += section(7, "Choosing a measure", "the lecture's summary tables, condensed")
S_.append(table([["Measure", "Works on", "Good for", "Weakness"],
                 ["Euclidean (L2)", "numeric vectors", "geometry, k-means, k-NN with scaled features", "sensitive to scale and to outliers"],
                 ["Manhattan (L1)", "numeric vectors", "grids (4 moves), high dimensions", "not rotation-invariant"],
                 ["Chebyshev (L∞)", "numeric vectors", "grids with diagonal moves, warehouse robots", "only the largest difference counts"],
                 ["Minkowski (Lp)", "numeric vectors", "one formula covering the three above", "p must be chosen"],
                 ["Cosine", "count / embedding vectors", "documents, word vectors (length-free)", "ignores magnitude; 1 − cos not a metric"],
                 ["Hamming", "equal-length strings, records", "bit errors, categorical attributes", "strings must have equal length"],
                 ["Jaccard / Dice", "sets (words, shingles)", "near-duplicate and plagiarism detection", "ignores order and counts"],
                 ["Edit (Levenshtein)", "strings of any length", "spelling correction, MT/ASR scoring, DNA", "O(nm): slow on long texts"]],
                [30 * mm, 34 * mm, 56 * mm, W - 120 * mm], head_color=NAVY))

# ---------------------------------------------------------------- 8
S_ += section(8, "Edit distance with insertions and deletions", "slides 24-28")
S_.append(box("def", "Insert/delete distance and the LCS", [
    P("With only <b>insertions and deletions</b> (no substitutions), the edit distance is", BODY),
    P("<b>d(a, b) = |a| + |b| − 2 |LCS(a, b)|</b>,", BODY),
    P("where LCS is the <b>longest common subsequence</b>: letters in the same order, not necessarily adjacent. Keep the LCS; delete the "
      "other letters of a and insert the other letters of b.", BODY)]))
S_.append(table([["a → b", "LCS", "|a| + |b| − 2|LCS|", "Distance", "Levenshtein (sub 1), for comparison"]] +
                [[f"{a} → {b}", lcs(a, b)[1] if (a, b) != ("aba", "bab") else "ab or ba", f"{len(a)} + {len(b)} − {2 * lcs(a, b)[0]}",
                  f"<b>{v}</b>", str(edit(a, b, 1)[-1][-1])] for (a, b), v in INDEL.items()],
                [36 * mm, 26 * mm, 36 * mm, 20 * mm, W - 118 * mm], head_color=TEAL))
S_.append(Spacer(1, 4))
S_.append(box("warn", "Error in the slides", "The slide gives d(cart, score) = 4. With insertions and deletions only, LCS = \"cr\" (length 2), so "
              "d = 4 + 5 − 4 = <b>5</b>. With unit-cost substitutions it is 3. No convention gives 4. The title \"Longest Common Sequence\" should "
              "read <b>Subsequence</b>."))
S_.append(box("exam", "The lecture exercise: abcdef vs bdaefc", f"An LCS is <b>{lcs('abcdef', 'bdaefc')[1]}</b> (length 4), so d = 6 + 6 − 8 = <b>4</b>: "
              "2 deletions and 2 insertions, as written in class. mines → smiles = 3: insert s, delete n, insert l. "
              "Pros and cons (slide): fine for short strings such as spelling correction; too slow for whole documents; \"d &gt; 3 is pretty large\"."))

# ---------------------------------------------------------------- 9
S_ += section(9, "Dynamic programming: the idea", "slides 29-31  ·  Lab 2")
S_.append(P("<b>Dynamic programming (DP)</b> solves a problem by combining solutions to smaller <b>subproblems</b>, solving each subproblem "
            "<b>once</b> and storing the answer in a table. It applies when a problem has:", BODY))
S_ += bullets(["<b>Optimal substructure</b>: the best solution is built from best solutions of subproblems (the edit distance of two strings "
               "comes from the edit distances of their prefixes).",
               "<b>Overlapping subproblems</b>: a plain recursion meets the same subproblem again and again."])
S_.append(P("How much repetition? The lab's plain recursive edit distance makes three recursive calls per step, whether or not the letters match. "
            "Counting the calls for two strings of length n:", BODY))
S_.append(table([["n (both strings)", "Calls by the plain recursion", "Table cells for DP, (n + 1)²"]] +
                [[str(n), f"{c:,}", f"{t:,}"] for n, c, t in CALLS_T],
                [40 * mm, 60 * mm, W - 100 * mm], head_color=TEAL))
S_.append(Spacer(1, 4))
S_.append(P("For Lab 2's 'Shakespeare' vs 'shake spear' (11 letters each) the recursion makes <b>67,570,078 calls</b>; DP fills <b>144 cells</b>. "
            "Exponential becomes polynomial (slide 31: \"avoid solving a subproblem several times\").", BODY))
S_.append(table([["Style", "How", "Lab 2 function"],
                 ["Top-down with memoisation", "the recursion, plus a dictionary of answers already computed", "edDistRecursiveMemo"],
                 ["Bottom-up (tabulation)", "fill a table from the smallest subproblems upward; no recursion", "the numpy version you write"]],
                [44 * mm, 86 * mm, W - 130 * mm], head_color=NAVY))
S_.append(Spacer(1, 4))
S_.append(box("deeper", "Where the name and the idea come from", [
    P("Richard Bellman developed DP in the 1950s for multi-stage decision problems. His <b>principle of optimality</b>: whatever the first decision, "
      "the remaining decisions must be optimal for the state it leads to. That one sentence is the recurrence of every DP in this module: "
      "edit distance (week 6), shortest paths (section 12), and value iteration for MDPs (week 16).", BODY),
    P("The same pattern also drives the Viterbi algorithm (speech recognition, part-of-speech tagging) and sequence alignment in biology "
      "(Needleman-Wunsch, 1970), which is edit distance with biological scores.", BODY)]))

# ---------------------------------------------------------------- 10
S_ += section(10, "Minimum edit distance by dynamic programming", "slides 32-38")
S_.append(box("def", "The edit-distance DP (learn the four parts)", [
    P("<b>Search view</b>: initial state = the source word; operators = insert, delete, substitute; goal = the target word; path cost = the "
      "number (or total cost) of edits. DP finds the cheapest path without searching.", BODY),
    P("<b>D(i, j)</b> = the distance between the first i letters of the source and the first j letters of the target.", BODY),
    table([["Step", "Rule"],
           ["Initialisation", "D(i, 0) = i (delete everything);  D(0, j) = j (insert everything)"],
           ["Recurrence", "D(i, j) = min{ D(i−1, j) + 1 (deletion),  D(i, j−1) + 1 (insertion),  D(i−1, j−1) + (0 if the letters match, "
                          "else the substitution cost) }"],
           ["Termination", "D(n, m) is the distance"],
           ["Backtrace", "from (n, m), follow a cell that produced the minimum back to (0, 0); read the alignment"]],
          [26 * mm, inner_w() - 26 * mm], head_color=NAVY)]))
S_.append(fig(recurrence_pic(), "Figure 5. Each cell needs only its three neighbours: above-left (substitute or match), above (delete), left (insert)."))
S_.append(box("warn", "Which costs? \"Levenshtein\" means different things", "The slides (following Jurafsky &amp; Martin) call the version "
              "with <b>substitution cost 2</b> \"Levenshtein\": D(intention, execution) = <b>8</b>. Most other texts, Lab 2 and NLTK use cost 1 for "
              "everything: D = <b>5</b>. Always write the substitution cost at the top of your table."))
S_.append(KeepTogether([P("The lecture's table: INTENTION → EXECUTION, substitution cost 2", H3),
                        dp_table("INTENTION", "EXECUTION", IE2, IE_AL[3]),
                        P("Figure 6. Green cells: the backtrace path from D(9, 9) = 8 back to D(0, 0). Every cell matches the lecture's table.", CAP)]))
S_.append(KeepTogether([P("Reading the alignment from the backtrace", H3), align_table(IE_AL), Spacer(1, 3),
                        P("Cost: delete I (1) + substitute N→E (2) + T→X (2) + insert C (1) + substitute N→U (2) = <b>8</b>. "
                          "With cost-1 substitutions the same alignment costs 5, which is the cost-1 distance.", BODY)]))
S_.append(box("exam", "Performance (slide 38)", "Time <b>O(nm)</b> (one constant-time step per cell), space <b>O(nm)</b> for the table "
              "(O(min(n, m)) if you only need the number and keep two rows), backtrace <b>O(n + m)</b>. Applications on the slides: spelling "
              "correction, scoring machine translation and speech recognition (word-level substitutions, insertions, deletions), "
              "named-entity coreference, and DNA sequence alignment."))

# ---------------------------------------------------------------- 11
S_ += section(11, "Lecture exercise: STALL → TABLE", "slide 39  ·  left blank in the lecture")
S_.append(P("<i>Compute the Levenshtein distance D(STALL, TABLE) and give the backtrace.</i> The slides' \"Levenshtein\" uses substitution cost 2:", BODY))
S_.append(KeepTogether([dp_table("STALL", "TABLE", ST2, ST_AL2[3], cw=14 * mm),
                        P("Figure 7. Substitution cost 2: D(5, 5) = 4. The last row is 5 4 3 4 3 4.", CAP)]))
S_.append(KeepTogether([align_table(ST_AL2), Spacer(1, 3),
                        P("Delete S (1), T = T, A = A, insert B (1), L = L, substitute L → E (2): total <b>4</b>. "
                          "(Deleting that L and inserting E also costs 2: a second optimal alignment.)", BODY)]))
S_.append(KeepTogether([P("The same exercise with substitution cost 1", H3), dp_table("STALL", "TABLE", ST1, ST_AL1[3], cw=14 * mm),
                        P("Figure 8. Substitution cost 1: D(5, 5) = 3, by the same alignment (1 + 1 + 1).", CAP)]))
S_.append(box("tip", "Filling a table quickly by hand", bullets([
    "Write # and 0, 1, 2, ... along the top row and the left column first.",
    "Fill row by row. In each cell write the three candidates in pencil (diagonal, above + 1, left + 1) and keep the smallest.",
    "On a match the diagonal is free: copy the above-left value; it is always the minimum.",
    "Check: neighbouring cells never differ by more than 1 along a row or column."])))

# ---------------------------------------------------------------- 12
S_ += section(12, "Dynamic programming beyond NLP: path finding and RL", "outcome 1")
S_.append(P("The catalogue names reinforcement learning and path finding too. Both use the same recurrence: <b>the value of a state is the best "
            "one-step choice plus the value of where it leads</b> (Bellman's equation).", BODY))
S_.append(P("Path finding on a grid (moves right or down)", H3))
S_.append(P("M(i, j) = cost(i, j) + min(M(i−1, j), M(i, j−1)). Fill the table from the top-left; the bottom-right cell is the cheapest total.", BODY))
S_.append(fig(grid_dp_pic(GRID, GM, GPATH), f"Figure 9. Cheapest route from the top-left to the bottom-right costs {GM[3][3]} (green). "
                                           "16 cells are computed once each, instead of trying all 20 routes."))
S_.append(P("Shortest paths to a goal: repeated relaxation (Bellman-Ford = value iteration with costs)", H3))
POS = {"S": (20, 40), "A": (130, 90), "B": (130, 0), "G": (240, 40)}
gd = graph(W, 110, POS, [(u, v, c) for u in BG for v, c in BG[u]], start="S", goals={"G"}, x0=90, y0=8)
S_.append(fig(gd, "Figure 10. V(s) = min over arcs (c(s, s') + V(s')), with V(G) = 0. Repeat until nothing changes."))
S_.append(KeepTogether([table([["Iteration k", "V(S)", "V(A)", "V(B)", "V(G)"]] +
                [[str(k)] + [("∞" if VIT[k][s] == INF else str(VIT[k][s])) for s in "SABG"] for k in range(len(VIT))],
                [30 * mm] + [(W - 30 * mm) / 4] * 4, head_color=TEAL), Spacer(1, 3),
                        P("V(S) first becomes 5 (via B), then improves to <b>4</b> once V(A) = 3 is known (S → A → B → G). In week 16 the same update, with "
            "probabilities and rewards, is <b>value iteration</b> for MDPs: V(s) = max<sub>a</sub> Σ P(s' | s, a) [R + γ V(s')].", BODY)]))

# ---------------------------------------------------------------- 13
S_ += section(13, "Lab 2: three implementations and a plagiarism check", "Lab2_DP.pdf")
S_.append(P("Problem 1 asks you to run, time and compare three versions of edit distance (every operation costs 1). All three listings below were "
            "executed while building these notes and return 3 for 'Shakespeare' vs 'shake spear' (S → s, insert a space, delete the final e).", BODY))
S_.append(P("(a) Plain recursion (given)", H3)); S_.append(code_block(LST_REC)); S_.append(Spacer(1, 4))
S_.append(P("(b) Top-down with memoisation (given)", H3)); S_.append(code_block(LST_MEMO)); S_.append(Spacer(1, 4))
S_.append(P("(c) Bottom-up DP with numpy (the practice task)", H3)); S_.append(code_block(LST_DP)); S_.append(Spacer(1, 4))
S_.append(box("warn", "Error in the lab sheet", "The sheet prints <font face=\"Mono\">D = zeros((param1,param2, dtype=int)</font> with a misplaced "
              "parenthesis. Write <font face=\"Mono\">numpy.zeros((len(x)+1, len(y)+1), dtype=int)</font>. The header (\"CSE3090Y, 2018\") is from "
              "an older module; the content still applies."))
S_.append(box("exam", "What do you deduce? (Problem 1)", "The plain recursion makes 67,570,078 calls (about 10 s here; times vary by machine). The "
              "memoised version computes each of the at most 11 × 11 = 121 prefix pairs once and answers instantly, as does the bottom-up table (144 cells). "
              "<b>Reusing subproblem answers (memoisation / DP) turns an exponential algorithm into an O(mn) one.</b>"))
S_.append(KeepTogether([P("Problem 2: which sentence was plagiarised? (S1 = \"It might help to re-install Python if possible.\")", H3),
                        table([["Sentence", "Edit distance", "Jaccard dist. (characters)", "Jaccard dist. (words)"]] +
                              [[f"S{k}: {S[k]}", f"<b>{v[0]}</b>" if k == 2 else str(v[0]), f"{v[1]:.4f}".rstrip("0").rstrip(".") if v[1] else "<b>0</b>",
                                f"{v[2]:.4f}".rstrip("0").rstrip(".") if v[2] else "<b>0</b>"] for k, v in LAB2.items()],
                              [80 * mm, 24 * mm, 34 * mm, W - 138 * mm], head_color=TEAL)]))
S_.append(Spacer(1, 4))
S_.append(box("exam", "Model answer (Problem 2)", bullets([
    "(a) By edit distance <b>S2</b> is closest (14 edits): a light rewording of S1. S4 looks unrelated (32) because its words are shuffled.",
    "(b) Jaccard ignores order: <b>S4 uses exactly the same words (and characters) as S1</b>, so its distance is 0.",
    "(c) S1 and S4 are the most similar as sets: S4 is a reordered copy that edit distance misses. Use edit distance for near-identical "
    "strings and Jaccard on words for reordered content; character sets are too coarse (S5 scores only 0.23).",
    "Strip punctuation before splitting into words: with a plain .split(), 'possible.' and 'possible' differ and S4 scores 0.4 instead of 0."])))

# ---------------------------------------------------------------- 14
S_ += section(14, "Exam technique", "how a distance / DP question is marked")
S_.append(box("exam", "Recipe for an edit-distance question", bullets([
    "<b>1. State the costs</b>: insert 1, delete 1, substitute 1 or 2 (or not allowed).",
    "<b>2. Draw the grid</b>: source down the side, target along the top, # first; fill row 0 and column 0 with 0, 1, 2, ...",
    "<b>3. Fill row by row</b> with the recurrence; you may show the three candidates for a few cells to prove you know it.",
    "<b>4. Backtrace</b> from the bottom-right cell; shade or arrow the path.",
    "<b>5. Write the alignment</b> as two rows with * for gaps and d / i / s underneath; check that the costs add up to D(n, m)."])))
S_.append(box("tip", "Common ways to lose marks", bullets([
    "Not saying which substitution cost you used (5 and 8 are both \"right\" for intention/execution).",
    "Confusing the subsequence (letters in order, gaps allowed) with a substring (adjacent letters).",
    "Mixing up the two cosine distances, or forgetting that cosine ignores length.",
    "For Jaccard, counting repeated words twice: convert to <b>sets</b> first.",
    "Taking differences without absolute values in L1 or L∞."])))

# ---------------------------------------------------------------- 15
S_ += section(15, "Revision questions", "cover the right-hand column and test yourself")
QA = [
    ("State the four metric axioms.", "M1-M4", "Non-negative; zero only for identical objects; symmetric; triangle inequality d(a, b) ≤ d(a, c) + d(c, b)."),
    ("Which heuristic for a 4-direction grid? 8-direction?", "L1, L∞", "Manhattan (L1) for 4 directions; Chebyshev/diagonal (L∞) for 8 directions with diagonal cost 1."),
    ("L1, L2, L∞ of (2, 7) and (6, 4)?", "4 and 3", "7, 5 and 4."),
    ("What is the Minkowski distance?", "p", "(Σ|ai − bi|^p)^(1/p): p = 1 Manhattan, 2 Euclidean, ∞ Chebyshev."),
    ("Define the Jaccard similarity and distance.", "∩ / ∪", "J = |A∩B| / |A∪B|; distance 1 − J."),
    ("Tutorial Q1(a) JS?", "3/8", "A∩B = {0, 2, 5}, A∪B has 8 elements: 3/8 = 0.375."),
    ("Sørensen-Dice for the same sets?", "2|∩|", "2 × 3 / (5 + 6) = 6/11 ≈ 0.545."),
    ("What is the Hamming distance?", "Positions", "The number of positions (or attributes) where two equal-length strings (records) differ. karolin/kathrin = 3."),
    ("Define cosine similarity.", "Direction", "a·b / (‖a‖‖b‖); compares direction, ignores length."),
    ("The two cosine distances?", "1 − cos, θ", "1 − cos θ ∈ [0, 2], or the angle θ ∈ [0, π]. The lecture example gives 0.5 and 60°."),
    ("Is 1 − cos θ a metric?", "No", "It breaks the triangle inequality: (1,0), (1,1), (0,1) gives 1 > 0.586."),
    ("Why use cosine for documents?", "Length", "Long documents share many words by size alone; cosine compares proportions (DD and its extract Dd: cos = 1)."),
    ("Insert/delete edit distance formula?", "LCS", "|a| + |b| − 2|LCS(a, b)|."),
    ("abcdef vs bdaefc (insert/delete)?", "4", "LCS bdef (length 4): 6 + 6 − 8 = 4 (2 deletions, 2 insertions)."),
    ("What is wrong with d(cart, score) = 4?", "5", "LCS cr: 4 + 5 − 4 = 5 with insert/delete; 3 with substitutions. Never 4."),
    ("Two conditions for dynamic programming?", "Sub-problems", "Optimal substructure and overlapping subproblems."),
    ("Memoisation vs tabulation?", "Top-down", "Memoisation: recursion + cache (top-down). Tabulation: fill a table from the base cases (bottom-up)."),
    ("Edit-distance recurrence?", "Three", "D(i, j) = min(D(i−1, j) + 1, D(i, j−1) + 1, D(i−1, j−1) + (0 or sub cost))."),
    ("Initialisation and termination?", "Edges", "D(i, 0) = i, D(0, j) = j; the answer is D(n, m)."),
    ("D(intention, execution)?", "5 or 8", "5 with substitution cost 1; 8 with cost 2 (the slides' \"Levenshtein\")."),
    ("D(STALL, TABLE)?", "4 or 3", "4 with substitution cost 2, 3 with cost 1: delete S, insert B, L → E."),
    ("Complexity of edit distance?", "nm", "Time O(nm), space O(nm) (or two rows), backtrace O(n + m)."),
    ("Calls made by the plain recursion for 11 × 11 letters?", "67 million", "67,570,078, against 144 table cells: exponential vs polynomial."),
    ("Lab 2: which sentence was plagiarised?", "Two answers", "S2 by edit distance (14); S4 by Jaccard (0: same words, reordered)."),
    ("DP in path finding?", "Bellman", "V(s) = min over arcs (c + V(s')); repeat until stable (Bellman-Ford). With probabilities: value iteration (week 16)."),
    ("Applications of edit distance?", "Spell", "Spelling correction, MT/ASR evaluation (WER), coreference, DNA alignment."),
]
S_.append(qa_table(QA))

# ---------------------------------------------------------------- 16
S_ += section(16, "Practice problems", "answers on the next page, checked by code")
S_ += bullets([f"<b>P1.</b> Compute L1, L2 and L∞ between p = {PP} and q = {PQ}.",
               "<b>P2.</b> Using character 2-grams (bigrams), compute the Jaccard and Dice similarity of \"night\" and \"nacht\".",
               "<b>P3.</b> Cosine similarity of (3, 4) and (4, 3)? Both distances?",
               "<b>P4.</b> Fill the edit-distance table for kitten → sitting with substitution cost 1, give the backtrace and the alignment. "
               "What is the distance with substitution cost 2?",
               "<b>P5.</b> SUNDAY → SATURDAY: find an LCS and the insert/delete distance. What is the cost-1 Levenshtein distance?",
               "<b>P6.</b> Cheapest right/down path through the grid below (cost of entering each cell, start top-left, end bottom-right)."])
S_.append(table([[str(v) for v in r] for r in PGRID], [12 * mm] * 3, head=False, zebra=False))
S_.append(PageBreak())
S_.append(P("Answers", H2))
dd = diffs(PP, PQ)
S_.append(P(f"<b>P1.</b> Differences |1 − 4| = 3, |−2 − 2| = 4, |3 − (−1)| = 4. L1 = 3 + 4 + 4 = <b>11</b>; L2 = √(9 + 16 + 16) = √41 ≈ <b>{L2(PP, PQ):.2f}</b>; "
            "L∞ = <b>4</b>.", BODY))
S_.append(P(f"<b>P2.</b> night → {{ni, ig, gh, ht}}, nacht → {{na, ac, ch, ht}}. Shared: {{ht}}. Jaccard = 1/7 ≈ 0.143; Dice = 2 × 1 / (4 + 4) = <b>1/4</b>.", BODY))
S_.append(P("<b>P3.</b> (3·4 + 4·3) / (5 × 5) = 24/25 = <b>0.96</b>: 1 − cos = 0.04; angle ≈ 16.3°.", BODY))
S_.append(KeepTogether([P(f"<b>P4.</b> kitten → sitting, substitution cost 1: D = <b>{KS1[-1][-1]}</b>. With cost 2: <b>{KS2[-1][-1]}</b>.", BODY),
                        dp_table("kitten", "sitting", KS1, KS_AL[3], cw=13 * mm), Spacer(1, 3), align_table(KS_AL), Spacer(1, 3),
                        P("Substitute k → s, substitute e → i, insert g: 1 + 1 + 1 = 3. With cost 2 a substitution costs the same as a deletion plus an "
                          "insertion, so the same two changes cost 2 + 2 and the insertion 1: total 5.", BODY)]))
S_.append(P(f"<b>P5.</b> LCS = <b>{SS_L[1]}</b> (length 5): insert/delete distance 6 + 8 − 10 = <b>4</b> (insert A, insert T, delete N, insert R). "
            f"Levenshtein (cost 1) = <b>3</b>: insert A, insert T, substitute N → R.", BODY))
pg_path = []
S_.append(P(f"<b>P6.</b> Table M (row by row): {' / '.join(' '.join(str(v) for v in r) for r in PGM)}. Cheapest cost <b>{PGM[2][2]}</b>: "
            "2 → 1 → 1 → 1 → 2 (right, down, right, down).", BODY))

# ---------------------------------------------------------------- 17
S_.append(PageBreak())
S_ += section(17, "One-page summary", "pin this up")
L = [P("<b>Metrics</b>", H3)] + bullets([
    "M1 ≥ 0; M2 = 0 iff same; M3 symmetric; M4 triangle.", "1 − cos is NOT a metric; the angle is."], s=SMALL) + \
    [P("<b>Vectors</b>", H3)] + bullets([
    "L1 = Σ|d|, L2 = √Σd², L∞ = max|d|; L∞ ≤ L2 ≤ L1.", "(2,7)-(6,4): 7, 5, 4. Grid heuristics: L1 (4 moves), L∞ (8 moves)."], s=SMALL) + \
    [P("<b>Sets and strings</b>", H3)] + bullets([
    "Jaccard |∩|/|∪|; Dice 2|∩|/(|A|+|B|); Hamming = positions differing.", "Tutorial: 3/8; 2-gram JS 1/3, 0, 1/8, 0, 2/7, 3/11."], s=SMALL) + \
    [P("<b>Cosine</b>", H3)] + bullets([
    "cos = a·b/(‖a‖‖b‖); distances 1 − cos or θ.", "Lecture 0.5 and 60°; exercise −0.5 and 120°; CBOW like 0.5.",
    "Documents: cosine ignores length (DD vs Dd = 1)."], s=SMALL)
R_ = [P("<b>Edit distance</b>", H3)] + bullets([
    "Insert/delete only: |a| + |b| − 2|LCS|.", "D(i,0) = i, D(0,j) = j; D(i,j) = min(above+1, left+1, diag + 0/sub).",
    "intention → execution: 5 (sub 1), 8 (sub 2).", "STALL → TABLE: 3 (sub 1), 4 (sub 2).",
    "O(nm) time and space; backtrace O(n + m)."], s=SMALL) + \
    [P("<b>Dynamic programming</b>", H3)] + bullets([
    "Optimal substructure + overlapping subproblems.", "Memoisation (top-down) or tabulation (bottom-up).",
    "11 × 11 letters: 67,570,078 calls vs 144 cells.", "Path finding: V(s) = min(c + V(s')); RL: value iteration (week 16)."], s=SMALL) + \
    [P('<font color="#B83280"><b>The logic</b></font>', H3)] + bullets([
    "Each measure encodes what \"similar\" means: position, overlap, direction or edits.", "DP = recursion + a table, so nothing is computed twice."], s=SMALL)
S_ += [summary_table(L, R_), Spacer(1, 8)]
S_.append(P("<b>Further reading.</b> D. Jurafsky &amp; J. H. Martin, <i>Speech and Language Processing</i>, 3rd ed. draft, ch. 2.5 (minimum edit distance) · "
            "Russell &amp; Norvig, <i>AIMA</i>, 4th ed., ch. 22.1-22.2 (n-gram models) · J. M. Phillips, <i>Mathematical Foundations for Data Analysis</i>, "
            "ch. 4 (distances; the source of Tutorial 2) · Leskovec, Rajaraman &amp; Ullman, <i>Mining of Massive Datasets</i>, ch. 3 (Jaccard, shingling) · "
            "Harvard CS50 AI and MIT 6.006 lectures on dynamic programming.", TINY))

doc.build(S_)
print("wrote", OUT)
