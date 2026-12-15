# Builds the printable Week 10 revision notes (A4 PDF): probability, Bayes' rule, Bayesian networks, d-separation,
# inference by enumeration, certainty factors and decisions under uncertainty.
# Run from the repo root:  python3 -I tools/notes/build_week10_pdf.py
# Every probability is computed here by exact enumeration over the network's joint distribution and asserted
# (the same values are reproduced in tools/verify_sources.py, "WEEK 10 NOTES"). Every independence claim is decided by a
# d-separation checker AND confirmed numerically on the network's own tables.

import os, sys, math, random
from itertools import product
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from notelib import *   # noqa: F401,F403
from reportlab.graphics.shapes import Polygon, Circle, Ellipse
import notelib

LOGIC = "¬∧∨⇒⇔⇐∀∃⊨⊢⊭≡≢≠∴∈∉⊆⊂∪⊤⊥□✗○θₙ"
_BAD = {c: sym(c) for c in LOGIC}
class _GP(notelib.Paragraph):
    def __init__(self, text, *a, **k):
        for c, r in _BAD.items(): text = text.replace(c, r)
        super().__init__(text, *a, **k)
notelib.Paragraph = _GP
Paragraph = _GP

OUT = os.path.join(ROOT, "semester-1", "week-10-probabilistic-reasoning", "Week10_Bayesian_Networks_Revision.pdf")
GREEN = HexColor("#2F855A"); PALEG = HexColor("#DDF0DA"); PALEA = HexColor("#FFF5E0"); PALER = HexColor("#FDE2E2")
T, F = True, False

# ================================================================ Bayesian-network engine (exact enumeration)
class BN:
    """nodes: list of (name, parents, cpt) with cpt a dict {parent-value tuple: P(node = true)} (key () for a root)."""
    def __init__(self, nodes):
        self.nodes = nodes; self.names = [n for n, _, _ in nodes]
        self.par = {n: p for n, p, _ in nodes}; self.cpt = {n: c for n, _, c in nodes}
    def p_node(self, n, val, asg):
        pt = self.cpt[n][tuple(asg[x] for x in self.par[n])]
        return pt if val else 1 - pt
    def joint(self, asg): return math.prod(self.p_node(n, asg[n], asg) for n in self.names)
    def P(self, query, evidence=None):
        evidence = evidence or {}; num = den = 0.0
        for vals in product((T, F), repeat=len(self.names)):
            asg = dict(zip(self.names, vals))
            if any(asg[k] != v for k, v in evidence.items()): continue
            p = self.joint(asg); den += p
            if all(asg[k] == v for k, v in query.items()): num += p
        return num / den
    def params(self): return sum(2 ** len(p) for p in self.par.values())
    def children(self, n): return [m for m in self.names if n in self.par[m]]
    def ancestors(self, xs):
        out, stack = set(xs), list(xs)
        while stack:
            for p in self.par[stack.pop()]:
                if p not in out: out.add(p); stack.append(p)
        return out
    def dsep(self, X, Y, Z):
        """X ⊥ Y | Z  by the moralised ancestral graph (Lauritzen): keep ancestors of X∪Y∪Z, marry co-parents,
        drop directions, delete Z; independent iff X and Y are disconnected."""
        keep = self.ancestors(set(X) | set(Y) | set(Z)); adj = {n: set() for n in keep}
        for n in keep:
            ps = [p for p in self.par[n] if p in keep]
            for p in ps: adj[n].add(p); adj[p].add(n)
            for a in ps:
                for b in ps:
                    if a != b: adj[a].add(b)
        seen, stack = set(X), list(X)
        while stack:
            for m in adj[stack.pop()]:
                if m not in seen and m not in Z: seen.add(m); stack.append(m)
        return not (seen & set(Y))
    def indep_numeric(self, X, Y, Z):
        """True iff P(x | y, z) = P(x | z) for every value combination (single variables X, Y; Z a list)."""
        for zv in product((T, F), repeat=len(Z)):
            ev = dict(zip(Z, zv))
            try: base = self.P({X: T}, ev)
            except ZeroDivisionError: continue
            for yv in (T, F):
                e2 = dict(ev); e2[Y] = yv
                try:
                    if abs(self.P({X: T}, e2) - base) > 1e-9: return False
                except ZeroDivisionError: pass
        return True
def r(x, k=5): return round(x, k)
def f3(x): return f"{x:.3f}"

# ================================================================ 1. probability review (lecture joint table)
JT = {(0, 0): .20, (0, 1): .08, (1, 0): .70, (1, 1): .02}       # P(S, R)
PR1 = JT[(0, 1)] + JT[(1, 1)]
P_S_given_R = (JT[(0, 1)] / PR1, JT[(1, 1)] / PR1); P_S = (JT[(0, 0)] + JT[(0, 1)], JT[(1, 0)] + JT[(1, 1)])
assert [r(x, 4) for x in P_S_given_R] == [0.8, 0.2] and [r(x, 4) for x in P_S] == [0.28, 0.72]
P_R = JT[(0, 1)] + JT[(1, 1)]
INDEP_SR = all(abs(JT[(s, rr)] - P_S[s] * (P_R if rr else 1 - P_R)) < 1e-12 for s in (0, 1) for rr in (0, 1))
assert not INDEP_SR

# ================================================================ 2. Bayes' rule: base rates
PREV, SENS, FPR = 0.01, 0.90, 0.05
P_POS = PREV * SENS + (1 - PREV) * FPR; P_D_POS = PREV * SENS / P_POS
assert r(P_POS, 4) == 0.0585 and r(P_D_POS, 5) == 0.15385
P_D_POS2 = P_D_POS * SENS / (P_D_POS * SENS + (1 - P_D_POS) * FPR)      # a second independent positive test
assert r(P_D_POS2, 4) == 0.7660
NF = 10000; NF_SICK = round(NF * PREV); NF_TP = round(NF_SICK * SENS); NF_FP = round((NF - NF_SICK) * FPR)
assert (NF_SICK, NF_TP, NF_FP) == (100, 90, 495) and abs(NF_TP / (NF_TP + NF_FP) - P_D_POS) < 1e-12

# ================================================================ 3-4. alarm network
ALARM = BN([("B", [], {(): .001}), ("E", [], {(): .002}),
            ("A", ["B", "E"], {(T, T): .95, (T, F): .94, (F, T): .29, (F, F): .001}),
            ("J", ["A"], {(T,): .9, (F,): .05}), ("M", ["A"], {(T,): .7, (F,): .01})])
A_JOINT = ALARM.P({"B": F, "E": F, "A": T, "J": T, "M": T}); A_PJ = ALARM.P({"J": T}); A_PA = ALARM.P({"A": T})
A_BJM = ALARM.P({"B": T}, {"J": T, "M": T}); A_BJNM = ALARM.P({"B": T}, {"J": T, "M": F})
assert r(A_JOINT, 8) == 0.00062811 and r(A_PJ, 8) == 0.05213898 and r(A_PA, 8) == 0.00251644
assert r(A_BJM, 5) == 0.28417 and r(A_BJNM, 5) == 0.00513
assert ALARM.params() == 10 and 2 ** 5 - 1 == 31
# the unnormalised pieces for P(B | j, ¬m) (shown in the worked answer)
UNB = sum(ALARM.joint({"B": T, "E": e, "A": a, "J": T, "M": F}) for e in (T, F) for a in (T, F))
UNNB = sum(ALARM.joint({"B": F, "E": e, "A": a, "J": T, "M": F}) for e in (T, F) for a in (T, F))
assert abs(UNB / (UNB + UNNB) - A_BJNM) < 1e-12
# explaining away on the alarm
A_BA = ALARM.P({"B": T}, {"A": T}); A_BAE = ALARM.P({"B": T}, {"A": T, "E": T})
assert r(A_BA, 4) == 0.3736 and r(A_BAE, 4) == 0.0033 and A_BAE < A_BA
P_A_B = ALARM.P({"A": T}, {"B": T}); P_J_B = ALARM.P({"J": T}, {"B": T})
assert r(P_A_B, 5) == 0.94002 and r(P_J_B, 5) == 0.84902

# ================================================================ 5-6. local structures and d-separation
def chainbn(): return BN([("A", [], {(): .3}), ("B", ["A"], {(T,): .8, (F,): .1}), ("C", ["B"], {(T,): .7, (F,): .2})])
def forkbn(): return BN([("B", [], {(): .3}), ("A", ["B"], {(T,): .8, (F,): .1}), ("C", ["B"], {(T,): .7, (F,): .2})])
def collbn(): return BN([("A", [], {(): .3}), ("C", [], {(): .4}), ("B", ["A", "C"], {(T, T): .9, (T, F): .6, (F, T): .5, (F, F): .05}),
                        ("D", ["B"], {(T,): .8, (F,): .1})])
LOCAL = []
for name, bn, obs_sets in [("chain A → B → C", chainbn(), [[], ["B"]]), ("fork A ← B → C", forkbn(), [[], ["B"]]),
                           ("collider A → B ← C", collbn(), [[], ["B"], ["D"]])]:
    for Z in obs_sets:
        ds = bn.dsep(["A"], ["C"], Z); num = bn.indep_numeric("A", "C", Z); assert ds == num, (name, Z)
        LOCAL.append((name, Z, ds))
assert [d for *_, d in LOCAL] == [False, True, False, True, True, False, False]
# the lecture's diamond: A → B, A → D, B → C, D → C
DIA = BN([("A", [], {(): .4}), ("B", ["A"], {(T,): .7, (F,): .2}), ("D", ["A"], {(T,): .6, (F,): .3}),
          ("C", ["B", "D"], {(T, T): .9, (T, F): .5, (F, T): .4, (F, F): .1})])
DQ = [("B", "D", []), ("B", "D", ["A"]), ("B", "D", ["A", "C"]), ("A", "C", []), ("A", "C", ["B"]), ("A", "C", ["B", "D"])]
DR = []
for x, y, z in DQ:
    ds = DIA.dsep([x], [y], z); assert ds == DIA.indep_numeric(x, y, z), (x, y, z); DR.append(ds)
assert DR == [False, True, False, False, False, True]

# ================================================================ 7. chain rule on A, B → C → D, and the exercise
CR = BN([("A", [], {(): .3}), ("B", [], {(): .6}), ("C", ["A", "B"], {(T, T): .9, (T, F): .5, (F, T): .4, (F, F): .1}), ("D", ["C"], {(T,): .7, (F,): .2})])
assert CR.dsep(["D"], ["A", "B"], ["C"]) and CR.dsep(["A"], ["B"], []) and CR.params() == 8
ok = True
for vals in product((T, F), repeat=4):
    a = dict(zip("ABCD", vals))
    pabcd = CR.P(a); pabc = CR.P({k: a[k] for k in "ABC"}); pab = CR.P({"A": a["A"], "B": a["B"]})
    ok &= abs(pabcd - (pabcd / pabc) * (pabc / pab) * pab) < 1e-12
    ok &= abs(pabcd / pabc - CR.P({"D": a["D"]}, {"C": a["C"]})) < 1e-12 and abs(pab - CR.P({"A": a["A"]}) * CR.P({"B": a["B"]})) < 1e-12
assert ok
EXC_EDGES = [("D", "C"), ("D", "B"), ("C", "B"), ("D", "A"), ("C", "A"), ("B", "A")]
EXC_PARAMS = 1 + 2 + 4 + 8; assert EXC_PARAMS == 2 ** 4 - 1

# ================================================================ 8-9. icy road (I → W, I → H)
ICY = BN([("I", [], {(): .7}), ("W", ["I"], {(T,): .8, (F,): .1}), ("H", ["I"], {(T,): .8, (F,): .1})])
I_W = ICY.P({"W": T}); I_IW = ICY.P({"I": T}, {"W": T}); I_HW = ICY.P({"H": T}, {"W": T}); I_HWNI = ICY.P({"H": T}, {"W": T, "I": F})
I_IWNH = ICY.P({"I": T}, {"W": T, "H": F}); I_H = ICY.P({"H": T})
assert r(I_W, 4) == 0.59 and r(I_IW, 5) == 0.94915 and r(I_HW, 5) == 0.76441 and r(I_HWNI, 4) == 0.1 and r(I_IWNH, 5) == 0.80576
assert r(I_H, 4) == 0.59
SLIDE_HW = 0.95 * 0.8 + 0.05 * 0.1; assert r(SLIDE_HW, 3) == 0.765
EN_NUM = ICY.joint({"I": T, "W": T, "H": F}); EN_OTH = ICY.joint({"I": F, "W": T, "H": F})
assert r(EN_NUM, 3) == 0.112 and r(EN_OTH, 3) == 0.027
# rejection sampling (Beyond box), fixed seed
rng = random.Random(10); acc = hit = 0
for _ in range(20000):
    i = rng.random() < .7; w = rng.random() < (.8 if i else .1)
    if w: acc += 1; hit += i
SAMPLED = hit / acc; assert abs(SAMPLED - I_IW) < 0.01

# ================================================================ 10. LA sprinkler exercise (Holmes's and Watson's lawns)
LA = BN([("S", [], {(): .1}), ("R", [], {(): .2}), ("H", ["R", "S"], {(T, T): 1.0, (T, F): 1.0, (F, T): .9, (F, F): .1}),
         ("W", ["R"], {(T,): 1.0, (F,): .2})])
LAV = {"P(S, R, H, W)": LA.P({"S": T, "R": T, "H": T, "W": T}), "P(H)": LA.P({"H": T}), "P(R | H)": LA.P({"R": T}, {"H": T}),
       "P(S | H)": LA.P({"S": T}, {"H": T}), "P(W | H)": LA.P({"W": T}, {"H": T}), "P(R | W, H)": LA.P({"R": T}, {"W": T, "H": T}),
       "P(S | W, H)": LA.P({"S": T}, {"W": T, "H": T})}
assert [r(v, 5) for v in LAV.values()] == [0.02, 0.344, 0.5814, 0.26744, 0.66512, 0.87413, 0.15035]
LA_UNR = sum(LA.joint({"S": s, "R": T, "H": T, "W": T}) for s in (T, F)); LA_UNNR = sum(LA.joint({"S": s, "R": F, "H": T, "W": T}) for s in (T, F))
assert r(LA_UNR, 4) == 0.2 and r(LA_UNNR, 4) == 0.0288

# ================================================================ 11. Tutorial 7: the student network
STU = BN([("I", [], {(): .7}), ("H", [], {(): .6}), ("G", ["I"], {(T,): .8, (F,): .5}),
          ("U", ["I", "H"], {(T, T): .9, (T, F): .3, (F, T): .5, (F, F): .1}),
          ("E", ["G", "U"], {(T, T): .9, (T, F): .5, (F, T): .7, (F, F): .3})])
SV = [STU.P({"I": T, "H": T, "G": T, "U": T, "E": T}), STU.P({"G": T}), STU.P({"U": T}), STU.P({"I": T}, {"G": T}), STU.P({"E": T})]
assert [r(v, 5) for v in SV] == [0.27216, 0.71, 0.564, 0.78873, 0.6676]
P_GU = STU.P({"G": T, "U": T}); assert r(P_GU, 4) == 0.4206 and r(SV[1] * SV[2], 5) == 0.40044
SHORT = SV[1] * SV[2] * .9 + SV[1] * (1 - SV[2]) * .5 + (1 - SV[1]) * SV[2] * .7 + (1 - SV[1]) * (1 - SV[2]) * .3
assert abs(SHORT - SV[4]) < 1e-12      # the shortcut works ONLY because the E table is additive (0.9-0.5 = 0.7-0.3)
STU_Q = [("I", "H", []), ("I", "H", ["E"]), ("G", "U", ["I"]), ("G", "U", ["I", "E"]), ("G", "H", []), ("I", "E", ["G", "U"])]
STU_R = []
for x, y, z in STU_Q:
    ds = STU.dsep([x], [y], z); assert ds == STU.indep_numeric(x, y, z), (x, y, z); STU_R.append(ds)
assert STU_R == [True, False, True, False, True, True]

# ================================================================ 12. final exam 2026 Q2(c)
FLU = BN([("I", [], {(): .75}), ("C", ["I"], {(T,): .2, (F,): .5}), ("F", ["I"], {(T,): .7, (F,): .25}),
          ("A", ["C", "F"], {(T, T): .3, (T, F): .25, (F, T): .1, (F, F): .35})])
FV = [FLU.P({"C": T}), FLU.P({"I": T}, {"C": T}), FLU.P({"F": T}, {"C": T}), FLU.P({"I": F}, {"C": T})]
assert [f3(v) for v in FV] == ["0.275", "0.545", "0.495", "0.455"]
assert FLU.dsep(["F"], ["C"], ["I"]) and FLU.indep_numeric("F", "C", ["I"])
FLU_NI_C = sum(FLU.joint({"I": F, "C": T, "F": f, "A": a}) for f in (T, F) for a in (T, F)); assert r(FLU_NI_C, 6) == 0.125

# ================================================================ Orion practice-bank corrections that can be re-checked here
CLOUDY = BN([("C", [], {(): .5}), ("S", ["C"], {(T,): .1, (F,): .5}), ("R", ["C"], {(T,): .8, (F,): .2}),
             ("W", ["S", "R"], {(T, T): .99, (T, F): .9, (F, T): .9, (F, F): 0.0})])
CAR = BN([("B", [], {(): .05}), ("F", [], {(): .1}), ("S", ["B", "F"], {(T, T): .01, (T, F): .02, (F, T): .03, (F, F): .95}),
          ("L", ["B"], {(T,): .02, (F,): .98}), ("G", ["F"], {(T,): .1, (F,): .9})])
assert not CLOUDY.dsep(["S"], ["R"], []) and not CLOUDY.indep_numeric("S", "R", []) and CLOUDY.dsep(["S"], ["R"], ["C"]) \
    and CLOUDY.indep_numeric("S", "R", ["C"])
assert CAR.dsep(["L"], ["G"], []) and CAR.indep_numeric("L", "G", []) and not CAR.dsep(["L"], ["G"], ["S"])

# ================================================================ 13. certainty factors (MYCIN)
def cf_comb(a, b):
    if a >= 0 and b >= 0: return a + b * (1 - a)
    if a < 0 and b < 0: return a + b * (1 + a)
    return (a + b) / (1 - min(abs(a), abs(b)))
def mb_md(ph, phe):
    if phe > ph: return (phe - ph) / (1 - ph), 0.0
    if phe < ph: return 0.0, (ph - phe) / ph
    return 0.0, 0.0
MB1, MD1 = mb_md(0.2, 0.6); MB2, MD2 = mb_md(0.2, 0.05)
assert (r(MB1, 4), MD1) == (0.5, 0.0) and (MB2, r(MD2, 4)) == (0.0, 0.75)
CF_R1 = 0.7 * min(0.8, 0.6); CF_R2 = 0.5 * 1.0; CF_12 = cf_comb(CF_R1, CF_R2); CF_R3 = -0.4 * 1.0; CF_ALL = cf_comb(CF_12, CF_R3)
assert r(CF_R1, 4) == 0.42 and r(CF_12, 4) == 0.71 and r(CF_ALL, 4) == 0.5167
assert abs(cf_comb(CF_R2, CF_R1) - CF_12) < 1e-12                      # order does not matter
assert r(cf_comb(-0.3, -0.5), 4) == -0.65 and r(cf_comb(0.7, -0.7), 4) == 0.0
# the criticism: CFs ignore the prior. Same CF, very different posteriors
POST_A = 0.2 + MB1 * (1 - 0.2); POST_B = 0.01 + 0.5 * (1 - 0.01)
assert r(POST_A, 4) == 0.6 and r(POST_B, 4) == 0.505

# ================================================================ 14. decisions: expected utility and the value of information
PRAIN = 0.3
UT = {("take", T): 70, ("take", F): 80, ("leave", T): 0, ("leave", F): 100}
def eu(act, p): return p * UT[(act, T)] + (1 - p) * UT[(act, F)]
EU0 = {a: eu(a, PRAIN) for a in ("take", "leave")}; BEST0 = max(EU0, key=EU0.get)
assert (r(EU0["take"], 4), r(EU0["leave"], 4), BEST0) == (77, 70, "take")
FC_R, FC_NR = 0.8, 0.1      # P(forecast rain | rain), P(forecast rain | dry)
P_FC = PRAIN * FC_R + (1 - PRAIN) * FC_NR; P_R_FC = PRAIN * FC_R / P_FC; P_R_NFC = PRAIN * (1 - FC_R) / (1 - P_FC)
EU_FC = {a: eu(a, P_R_FC) for a in ("take", "leave")}
EU_NFC = {a: eu(a, P_R_NFC) for a in ("take", "leave")}
BEST_FC, BEST_NFC = max(EU_FC, key=EU_FC.get), max(EU_NFC, key=EU_NFC.get)
EU_INFO = P_FC * EU_FC[BEST_FC] + (1 - P_FC) * EU_NFC[BEST_NFC]; VPI = EU_INFO - EU0[BEST0]
assert r(P_FC, 4) == 0.31 and r(P_R_FC, 4) == 0.7742 and r(P_R_NFC, 4) == 0.087 and (BEST_FC, BEST_NFC) == ("take", "leave")
assert r(EU_INFO, 4) == 85.4 and r(VPI, 4) == 8.4
P_EQ = 20 / 90; assert abs(eu("take", P_EQ) - eu("leave", P_EQ)) < 1e-9          # indifference point: 80 - 10p = 100 - 100p

# ================================================================ practice
PP1 = 0.02 * 0.95 / (0.02 * 0.95 + 0.98 * 0.10); assert r(PP1, 5) == 0.16239
PP5 = (ICY.P({"I": T}, {"H": T}), ICY.P({"W": T}, {"H": T, "I": T}), ICY.P({"W": T}, {"H": T}))
assert r(PP5[0], 5) == 0.94915 and r(PP5[1], 4) == 0.8 and r(PP5[2], 5) == 0.76441
PP6 = [0.9 * min(0.7, 0.5)]; PP6.append(0.6 * 0.8); PP6.append(cf_comb(PP6[0], PP6[1])); PP6.append(cf_comb(PP6[2], -0.5))
assert [r(x, 4) for x in PP6] == [0.45, 0.48, 0.714, 0.428]
PP7 = (0.4 * 100 + 0.6 * -40, 10.0, 50 / 140); assert PP7[0] == 16 and r(PP7[2], 4) == 0.3571
PP4 = BN([("A", [], {(): .5}), ("B", [], {(): .5}), ("C", ["A", "B"], {(T, T): .5, (T, F): .5, (F, T): .5, (F, F): .5}),
          ("D", ["C"], {(T,): .5, (F,): .5}), ("E", ["C"], {(T,): .5, (F,): .5})])
assert PP4.params() == 10 and PP4.dsep(["D"], ["E"], ["C"]) and not PP4.dsep(["A"], ["B"], ["D"]) and PP4.dsep(["A"], ["B"], [])

# ================================================================ figures
def pair(a, b, wa=190):
    t = Table([[a, b]], colWidths=[wa, W - wa])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (0, 0), 6),
                           ("RIGHTPADDING", (1, 0), (1, 0), 0), ("LEFTPADDING", (1, 0), (1, 0), 6)]))
    return t
def fig(drawing, caption): return KeepTogether([drawing, P(caption, CAP)])
def S(t, x, y, size=8.5, col=colors.black, font="Body", anchor="middle"):
    return String(x, y, t, fontName=font, fontSize=size, fillColor=col, textAnchor=anchor)
def bn_fig(width, height, nodes, edges, cpts=(), rad=13, shade=(), extra=None):
    """nodes {name: (x, y, caption)}; edges [(u, v)]; cpts [(x, y, w, lines)]; shade = observed nodes."""
    d = Drawing(width, height)
    for x, y, w, lines in cpts:
        h = len(lines) * 10.2 + 6
        d.add(Rect(x, y - h, w, h, rx=3, ry=3, fillColor=PALEA, strokeColor=AMBER, strokeWidth=0.7))
        for k, t in enumerate(lines):
            d.add(S(t, x + 5, y - 11 - k * 10.2, 7.4, colors.black if k else AMBER, "Body-B" if k == 0 else "Body", "start"))
    for u, v in edges:
        x1, y1 = nodes[u][:2]; x2, y2 = nodes[v][:2]; L = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        arrow(d, x1 + ux * rad, y1 + uy * rad, x2 - ux * (rad + 1), y2 - uy * (rad + 1), col=NAVY, w=1.3, head=6)
    for n, spec in nodes.items():
        x, y, cap = spec[:3]; side = spec[3] if len(spec) > 3 else "b"; obs = n in shade
        d.add(Circle(x, y, rad, fillColor=NAVY if obs else LIGHT, strokeColor=NAVY, strokeWidth=1.3))
        d.add(S(n, x, y - 4, 11, colors.white if obs else NAVY, "Body-B"))
        if cap and side == "b": d.add(S(cap, x, y - rad - 10, 7.2, GREY, "Body-I"))
        elif cap and side == "r": d.add(S(cap, x + rad + 4, y - 3, 7.2, GREY, "Body-I", "start"))
        elif cap: d.add(S(cap, x - rad - 4, y - 3, 7.2, GREY, "Body-I", "end"))
    if extra: extra(d)
    return d

def alarm_fig():
    nodes = {"B": (150, 150, "Burglary"), "E": (350, 150, "Earthquake"), "A": (250, 95, "Alarm"), "J": (160, 32, "JohnCalls"), "M": (340, 32, "MaryCalls")}
    cpts = [(20, 172, 82, ["P(B)", "0.001"]), (402, 172, 82, ["P(E)", "0.002"]),
            (2, 128, 98, ["P(A | B, E)", "b, e: 0.95", "b, ¬e: 0.94", "¬b, e: 0.29", "¬b, ¬e: 0.001"]),
            (20, 60, 82, ["P(J | A)", "a: 0.90", "¬a: 0.05"]), (402, 60, 82, ["P(M | A)", "a: 0.70", "¬a: 0.01"])]
    return bn_fig(W, 180, nodes, [("B", "A"), ("E", "A"), ("A", "J"), ("A", "M")], cpts)

def local_fig():
    d = Drawing(W, 120); rad = 12
    def node(x, y, n, obs=False, cap=""):
        d.add(Circle(x, y, rad, fillColor=NAVY if obs else LIGHT, strokeColor=NAVY, strokeWidth=1.2))
        d.add(S(n, x, y - 4, 10, colors.white if obs else NAVY, "Body-B"))
    def ar(x1, y1, x2, y2):
        L = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / L, (y2 - y1) / L
        arrow(d, x1 + ux * rad, y1 + uy * rad, x2 - ux * (rad + 1), y2 - uy * (rad + 1), col=NAVY, w=1.2, head=5)
    cols = [(84, "Causal chain", "A → B → C", "blocked when B is observed"), (252, "Common cause (fork)", "A ← B → C", "blocked when B is observed"),
            (420, "Common effect (collider)", "A → B ← C", "OPEN only when B or a descendant is observed")]
    for cx, t, f, rule in cols:
        d.add(S(t, cx, 108, 9, NAVY, "Body-B")); d.add(S(rule, cx, 6, 7.4, RED if "OPEN" in rule else GREY, "Body-I"))
    node(30, 60, "A"); node(84, 60, "B", True); node(138, 60, "C"); ar(30, 60, 84, 60); ar(84, 60, 138, 60)
    node(200, 40, "A"); node(252, 80, "B", True); node(304, 40, "C"); ar(252, 80, 200, 40); ar(252, 80, 304, 40)
    node(368, 80, "A"); node(420, 50, "B"); node(472, 80, "C"); node(420, 18 + 6, "D"); ar(368, 80, 420, 50); ar(472, 80, 420, 50); ar(420, 50, 420, 24)
    for x in (168, 336): d.add(Line(x, 12, x, 104, strokeColor=RULE, strokeWidth=0.8))
    return d

def diamond_fig():
    nodes = {"A": (90, 110, ""), "B": (40, 62, ""), "D": (140, 62, ""), "C": (90, 14, "")}
    return bn_fig(180, 126, nodes, [("A", "B"), ("A", "D"), ("B", "C"), ("D", "C")])

def chain_fig():
    nodes = {"A": (40, 100, ""), "B": (120, 100, ""), "C": (80, 55, ""), "D": (80, 12, "")}
    left = bn_fig(170, 120, nodes, [("A", "C"), ("B", "C"), ("C", "D")])
    return left

def exercise_fig():
    nodes = {"D": (40, 100, ""), "C": (140, 100, ""), "B": (40, 18, ""), "A": (140, 18, "")}
    return bn_fig(180, 120, nodes, EXC_EDGES)

def icy_fig():
    nodes = {"I": (250, 92, "Icy roads", "r"), "W": (160, 26, "Watson crashes"), "H": (340, 26, "Holmes crashes")}
    cpts = [(300, 116, 70, ["P(I)", "0.7"]), (20, 58, 90, ["P(W | I)", "i: 0.8", "¬i: 0.1"]), (392, 58, 90, ["P(H | I)", "i: 0.8", "¬i: 0.1"])]
    return bn_fig(W, 120, nodes, [("I", "W"), ("I", "H")], cpts)

def la_fig():
    nodes = {"R": (150, 92, "Rain", "l"), "S": (340, 92, "Sprinkler", "r"), "W": (90, 26, "Watson's lawn wet"), "H": (250, 26, "Holmes's lawn wet")}
    cpts = [(20, 116, 70, ["P(R)", "0.2"]), (392, 116, 70, ["P(S)", "0.1"]),
            (322, 62, 108, ["P(H | R, S)", "r, s: 1.0    r, ¬s: 1.0", "¬r, s: 0.9   ¬r, ¬s: 0.1"]), (2, 68, 62, ["P(W | R)", "r: 1.0", "¬r: 0.2"])]
    return bn_fig(W, 122, nodes, [("R", "W"), ("R", "H"), ("S", "H")], cpts)

def stu_fig():
    nodes = {"I": (150, 150, "Intelligent", "l"), "H": (350, 150, "Hard worker", "r"), "G": (100, 85, "Good test taker", "r"), "U": (300, 85, "Understands material", "r"),
             "E": (200, 22, "High exam score")}
    cpts = [(20, 178, 70, ["P(I)", "0.7"]), (412, 178, 70, ["P(H)", "0.6"]), (2, 58, 70, ["P(G | I)", "i: 0.8", "¬i: 0.5"]),
            (390, 112, 112, ["P(U | I, H)", "i, h: 0.9     i, ¬h: 0.3", "¬i, h: 0.5   ¬i, ¬h: 0.1"]),
            (300, 44, 112, ["P(E | G, U)", "g, u: 0.9     g, ¬u: 0.5", "¬g, u: 0.7   ¬g, ¬u: 0.3"])]
    return bn_fig(W, 184, nodes, [("I", "G"), ("I", "U"), ("H", "U"), ("G", "E"), ("U", "E")], cpts)

def flu_fig():
    nodes = {"I": (250, 110, ""), "C": (170, 62, ""), "F": (330, 62, ""), "A": (250, 16, "")}
    cpts = [(290, 132, 62, ["P(I)", "0.75"]), (40, 90, 80, ["P(C | I)", "i: 0.2", "¬i: 0.5"]), (382, 90, 84, ["P(F | I)", "i: 0.7", "¬i: 0.25"]),
            (300, 34, 120, ["P(A | C, F)", "c, f: 0.3     c, ¬f: 0.25", "¬c, f: 0.1   ¬c, ¬f: 0.35"])]
    return bn_fig(W, 130, nodes, [("I", "C"), ("I", "F"), ("C", "A"), ("F", "A")], cpts)

def tree_fig():
    """Natural-frequency tree for the medical test."""
    d = Drawing(W, 118)
    def bx(x, y, w, lines, fill, stroke): rbox(d, x - w / 2, y - 13, w, 26, fill, stroke, lines, size=7.8)
    bx(60, 60, 96, [f"{NF:,} people", "tested"], LIGHT, NAVY)
    bx(200, 92, 104, [f"{NF_SICK} have it", f"prevalence {PREV:.0%}"], PALER, RED)
    bx(200, 28, 104, [f"{NF - NF_SICK:,} do not", ""], PALEG, GREEN)
    bx(350, 106, 108, [f"{NF_TP} test +", f"sensitivity {SENS:.0%}"], PALER, RED)
    bx(350, 66, 108, [f"{NF_SICK - NF_TP} test −", "missed"], colors.white, GREY)
    bx(350, 26, 108, [f"{NF_FP} test +", f"false-positive rate {FPR:.0%}"], PALEA, AMBER)
    for (x1, y1, x2, y2) in [(108, 60, 148, 92), (108, 60, 148, 28), (252, 92, 296, 106), (252, 92, 296, 66), (252, 28, 296, 26)]:
        arrow(d, x1, y1, x2, y2, col=GREY, w=1, head=5)
    d.add(S("P(disease | +) =", 462, 78, 8.6, NAVY, "Body-B"))
    d.add(S(f"{NF_TP} / ({NF_TP} + {NF_FP})", 462, 64, 8.6, colors.black))
    d.add(S(f"= {P_D_POS:.1%}", 462, 48, 11, RED, "Body-B"))
    return d

def decision_fig():
    d = Drawing(W, 120)
    d.add(Rect(10, 50, 22, 22, fillColor=LIGHT, strokeColor=NAVY, strokeWidth=1.2)); d.add(S("decide", 21, 40, 7.2, GREY))
    for k, (act, y) in enumerate((("take umbrella", 92), ("leave it", 28))):
        arrow(d, 32, 61, 140, y, col=NAVY, w=1.1, head=5); d.add(S(act, 70, (61 + y) / 2 + (10 if k == 0 else -16), 7.8, NAVY, "Body-B"))
        d.add(Circle(152, y, 11, fillColor=PALEA, strokeColor=AMBER, strokeWidth=1.1)); d.add(S("?", 152, y - 3, 9, AMBER, "Body-B"))
        for j, (wx, pr, yy) in enumerate((("rain", PRAIN, y + 16), ("dry", 1 - PRAIN, y - 16))):
            ut = UT[("take" if k == 0 else "leave", j == 0)]
            arrow(d, 163, y, 250, yy, col=GREY, w=0.9, head=4)
            d.add(S(f"{wx}  {pr:.1f}", 205, (y + yy) / 2 + (4 if j == 0 else -10), 7.2, GREY))
            d.add(S(f"U = {ut}", 256, yy - 3, 8, colors.black, anchor="start"))
        d.add(S(f"EU = {EU0['take' if k == 0 else 'leave']:.0f}", 330, y - 3, 9, RED if k == 0 else GREY, "Body-B", "start"))
    d.add(S("MEU: pick the largest EU", 400, 66, 7.8, NAVY, "Body-I", "start"))
    d.add(S(f"→ take the umbrella ({EU0['take']:.0f} > {EU0['leave']:.0f})", 400, 52, 7.8, RED, "Body-B", "start"))
    return d

# ================================================================ document
doc = make_doc(OUT, "Week 10  ·  Bayesian networks", "Week 10: Probabilistic Reasoning and Bayesian Networks - Revision notes",
               "ICT 2210Y(3) revision notes: probability, Bayes' rule, Bayesian networks, d-separation, enumeration, certainty factors, utility")
S_ = []
S_ += [Cover("ICT 2210Y(3)  ·  SEMESTER 1  ·  WEEK 10", "Probabilistic Reasoning:", "Bayesian Networks",
             "Bayes' rule, conditional independence, d-separation, enumeration, certainty factors and utility",
             "Sources: AI_Bayesian_Nets (B Durgahee), Tutorial 7, final exam 2026 Q2(c), Orion Ch 4, AIMA Ch 12-13, 16"),
       Spacer(1, 10)]
S_.append(P("<b>Learning outcomes for this week</b> (from the module catalogue):", BODY))
S_ += bullets([f"{BOX} <b>Make probabilistic inferences with Bayes' theorem</b>: the probability of a hypothesis given evidence.",
               f"{BOX} <b>Compute probabilities in a Bayesian network</b>: joint entries, marginals and posteriors by enumeration.",
               f"{BOX} <b>Explain decisions under uncertainty</b>: Bayes' theorem, utility, and certainty factors."])
S_.append(Spacer(1, 2))
S_.append(P("<b>How the boxes work</b>", H3))
S_ += [legend_table(), Spacer(1, 8)]
TOC = [("1", "Probability review"), ("2", "Bayes' rule and base rates"), ("3", "What a Bayesian network is"),
       ("4", "The alarm network: three kinds of question"), ("5", "Chain, fork and collider"), ("6", "D-separation"),
       ("7", "The chain rule, derived"), ("8", "Icy roads: Bayes' rule in a network"), ("9", "Inference by enumeration"),
       ("10", "The LA sprinkler exercise, solved"), ("11", "Tutorial 7: the student network"), ("12", "Final exam 2026 Q2(c), worked"),
       ("13", "Certainty factors (MYCIN)"), ("14", "Decisions: expected utility"), ("15", "Beyond: exact vs approximate inference"),
       ("16", "Exam technique"), ("17", "Revision questions"), ("18", "Practice problems (answers after)"), ("19", "One-page summary")]
def toc2(items, w=W / 2 - 8):
    t = Table([[Paragraph(f'<font name="Body-B" color="{NAVY.hexval()}">{a}</font>', CELL), Paragraph(b, CELL)] for a, b in items],
              colWidths=[8 * mm, w - 8 * mm])
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.3, RULE), ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]))
    return t
S_.append(P("<b>Contents</b>", H3))
_h = (len(TOC) + 1) // 2
_toc = Table([[toc2(TOC[:_h]), toc2(TOC[_h:])]], colWidths=[W / 2, W / 2])
_toc.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
S_ += [_toc, Spacer(1, 6)]
S_.append(box("exam", "Why this week matters", "Bayesian networks are a full 17-20 mark question every year: Tutorial 7 is the 20-mark Orion question "
              "word for word, and the final exam 2026 Q2(c) was 17 marks. The recipe in section 9 answers every part; section 16 lists how marks are given."))

# ---------------------------------------------------------------- 1
S_ += section(1, "Probability review", "lecture slides  ·  AIMA 12.2-12.4")
S_.append(P("A <b>random variable</b> takes values with probabilities; a <b>joint distribution</b> gives the probability of every combination. "
            "The lecture's example: two Boolean variables S and R."))
JROWS = [["", "R = 0", "R = 1", "P(S) (marginal)"],
         ["S = 0", f"{JT[(0, 0)]:.2f}", f"{JT[(0, 1)]:.2f}", f"{P_S[0]:.2f}"], ["S = 1", f"{JT[(1, 0)]:.2f}", f"{JT[(1, 1)]:.2f}", f"{P_S[1]:.2f}"],
         ["P(R)", f"{1 - P_R:.2f}", f"{P_R:.2f}", "1.00"]]
S_.append(KeepTogether([table(JROWS, [70, 80, 80, 110]),
                        P(f"Table 1. Joint P(S, R) with its margins. Conditional: P(S | R = 1) = (0.08, 0.02) / {P_R:.2f} = "
                          f"({P_S_given_R[0]:.1f}, {P_S_given_R[1]:.1f}). S and R are {'independent' if INDEP_SR else 'not independent'}: "
                          f"P(S = 1, R = 1) = 0.02 but P(S = 1)P(R = 1) = {P_S[1] * P_R:.3f}.", CAP)]))
S_.append(table([["Rule", "Formula", "Use it to"],
                 ["Sum rule (marginalisation)", "P(x) = Σ<sub>y</sub> P(x, y)", "get rid of a variable you do not care about"],
                 ["Conditional probability", "P(x | y) = P(x, y) / P(y)", "restrict to the world where y happened"],
                 ["Product rule", "P(x, y) = P(x | y) P(y)", "build a joint from pieces"],
                 ["Chain rule", "P(x<sub>1</sub>, ..., x<sub>n</sub>) = Π<sub>i</sub> P(x<sub>i</sub> | x<sub>1</sub>, ..., x<sub>i-1</sub>)", "the product rule applied n times"],
                 ["Independence", "P(x, y) = P(x) P(y), i.e. P(x | y) = P(x)", "multiply instead of storing a joint"],
                 ["Conditional independence", "P(x, y | z) = P(x | z) P(y | z), i.e. P(x | y, z) = P(x | z)", "what a Bayes net is built from"],
                 ["Normalisation", "P(x | e) = α P(x, e), α = 1 / P(e)", "skip computing P(e): divide by the total at the end"]],
                [120, 220, W - 340]))
S_.append(Spacer(1, 6))
S_.append(box("def", "Inference-task vocabulary (lecture)", "For X = (S, R, T, A) with evidence T = 1, A = 1: the <b>evidence</b> variables are observed; the "
              "<b>query</b> is P(R | T = 1, A = 1); every other variable (here S) is <b>hidden</b> and is summed out. The two challenges are "
              "<b>modelling</b> (a compact joint: Bayes nets) and <b>algorithms</b> (enumeration, variable elimination, sampling)."))

# ---------------------------------------------------------------- 2
S_ += section(2, "Bayes' rule and base rates", "lecture slides  ·  AIMA 12.5")
S_.append(P("From the product rule written both ways, P(h, e) = P(h | e) P(e) = P(e | h) P(h), so"))
S_.append(P("<b>P(h | e) = P(e | h) P(h) / P(e)</b>,   with   P(e) = P(e | h) P(h) + P(e | ¬h) P(¬h).", st("bf", parent=BODY, alignment=TA_CENTER, textColor=NAVY, fontSize=10.5)))
S_.append(P("It turns <b>causal</b> knowledge, P(effect | cause), which is stable and easy to estimate, into <b>diagnostic</b> knowledge, P(cause | effect), "
            "which is what we want: from an observed event to its likely cause."))
S_.append(P(f"<b>Worked: a screening test.</b> A disease affects {PREV:.0%} of people. The test detects it {SENS:.0%} of the time and gives a false positive "
            f"{FPR:.0%} of the time. P(+) = {SENS} × {PREV} + {FPR} × {1 - PREV:.2f} = {P_POS:.4f}, so "
            f"<b>P(disease | +) = {PREV * SENS:.4f} / {P_POS:.4f} = {P_D_POS:.4f}</b>: only about 15%."))
S_.append(fig(tree_fig(), "Figure 1. The same calculation as natural frequencies out of 10,000 people: most positives come from the large healthy group."))
S_.append(box("deeper", "Go deeper: the logic behind it  ·  the base-rate fallacy", [
    "Most people (and, in Gigerenzer's studies, many doctors) answer \"90%\" here, confusing P(+ | disease) with P(disease | +). The prior matters: "
    "when the disease is rare, even a small false-positive rate on the healthy majority swamps the true positives.",
    f"Evidence accumulates: yesterday's posterior is today's prior. A second, independent positive test raises the probability from "
    f"{P_D_POS:.3f} to <b>{P_D_POS2:.3f}</b> (checked). This is why screening is followed by a confirmatory test."]))

# ---------------------------------------------------------------- 3
S_ += section(3, "What a Bayesian network is", "lecture slides  ·  AIMA 13.1-13.2  ·  Pearl 1988")
S_.append(P("A full joint over n Boolean variables needs 2<super>n</super> − 1 numbers. A <b>Bayesian network</b> stores it compactly, using "
            "conditional independence. It is:"))
S_ += bullets(["a <b>directed acyclic graph</b> (DAG): one node per random variable, an arrow X → Y meaning \"X directly influences Y\";",
               "one <b>conditional probability table</b> (CPT) per node: P(node | its parents). A Boolean node with k Boolean parents needs 2<super>k</super> numbers "
               "(only the \"true\" column; \"false\" is 1 minus it);",
               "the meaning: <b>P(x<sub>1</sub>, ..., x<sub>n</sub>) = Π<sub>i</sub> P(x<sub>i</sub> | parents(X<sub>i</sub>))</b>. Each node is "
               "conditionally independent of its non-descendants given its parents."])
S_.append(fig(alarm_fig(), f"Figure 2. Pearl's burglar alarm (the lecture's and Orion's tables). It stores {ALARM.params()} numbers instead of the "
              f"full joint's {2 ** 5 - 1}."))
S_.append(box("beyond", "History and uses", "Bayes (essay published by Price, 1763) and Laplace (1774) gave the rule; Judea Pearl introduced Bayesian networks "
              "(1985 paper, 1988 book) and received the 2011 Turing Award. Uses: medical diagnosis (the lecture's liver-disorder network), fault-finding, "
              "spam filters (naive Bayes, week 12), and as the basis of causal inference."))

# ---------------------------------------------------------------- 4
S_ += section(4, "The alarm network: three kinds of question", "lecture slides  ·  Orion Ch 4")
S_.append(table([["Kind of question", "Example", "How", "Answer (computed)"],
                 ["Every variable fixed", "P(¬b, ¬e, a, j, m)", "multiply one entry from each CPT:<br/>0.999 × 0.998 × 0.001 × 0.9 × 0.7", f"{A_JOINT:.8f}"],
                 ["Some hidden, no evidence", "P(j)", "sum the joint over the hidden B, E, A (M sums to 1)", f"{A_PJ:.8f}"],
                 ["Evidence", "P(b | j, m)", "compute P(b, j, m) and P(¬b, j, m), then normalise", f"{A_BJM:.5f}"],
                 ["Evidence (the slide's story)", "P(b | j, ¬m)", "the same, with Mary's \"false\" column", f"{A_BJNM:.5f}"]],
                [100, 80, 230, W - 410]))
S_.append(Spacer(1, 4))
S_.append(box("lect", "The slide's question, answered", [
    "\"John calls but Mary doesn't call. Is there a burglar?\" The slides pose P(b | j, ¬m) and leave it. Summing over e and a:",
    f"P(b, j, ¬m) = {UNB:.4e},  P(¬b, j, ¬m) = {UNNB:.4e},  so  P(b | j, ¬m) = {UNB:.4e} / {UNB + UNNB:.4e} = <b>{A_BJNM:.5f}</b>. "
    f"With both calling it is {A_BJM:.3f}: Mary's silence is strong evidence against an alarm."]))
S_.append(box("warn", "Rounding on the slide", f"The lecture writes P(¬b, ¬e, a, j, m) as 0.00062; exactly it is {A_JOINT:.8f} (0.000628). Keep 3 significant "
              "figures in small products."))

# ---------------------------------------------------------------- 5
S_ += section(5, "Chain, fork and collider", "lecture slides  ·  AIMA 13.2")
S_.append(P("Every path in a network is made of three local shapes. Whether evidence \"flows\" through the middle node B depends on whether B is observed "
            "(shaded):"))
S_.append(fig(local_fig(), "Figure 3. The three structures. Chains and forks are blocked by observing the middle; a collider is the opposite."))
LROWS = [["Structure", "Observed", "A and C independent?", "Checked by", "Everyday reading"]]
READ = {("chain A → B → C", ()): "a cause predicts its distant effect", ("chain A → B → C", ("B",)): "once B is known, A adds nothing about C",
        ("fork A ← B → C", ()): "two effects of one cause are correlated", ("fork A ← B → C", ("B",)): "knowing the cause screens them off",
        ("collider A → B ← C", ()): "two independent causes", ("collider A → B ← C", ("B",)): "explaining away",
        ("collider A → B ← C", ("D",)): "a descendant of B also opens it"}
for name, Z, ds in LOCAL:
    LROWS.append([name, ", ".join(Z) or "nothing", f"{TICK} independent" if ds else f"{CROSS} dependent", "d-sep + numbers", READ[(name, tuple(Z))]])
S_.append(table(LROWS, [100, 60, 100, 74, W - 334]))
S_.append(Spacer(1, 6))
S_.append(box("deeper", "Go deeper: the logic behind it  ·  explaining away, in numbers", [
    f"On the alarm: P(b | a) = <b>{A_BA:.4f}</b>. Add the evidence that there was an earthquake: P(b | a, e) = <b>{A_BAE:.4f}</b>. The earthquake "
    "already explains the alarm, so the burglary becomes unlikely again, although B and E were independent before anything was observed.",
    "This is why the collider rule is the odd one out: observing a common effect <b>creates</b> a dependence between its causes."]))
S_.append(box("warn", "Two garbled lines on the slides", ["Common effect: \"Without knowing B, finding A does not tell us anything about B\" should end "
              "\"... about <b>C</b>\".", "Causal chain: \"Transmit evidence from A to C through, unless ...\" means: evidence flows from A to C <b>through B</b>, "
              "unless B is instantiated."]))

# ---------------------------------------------------------------- 6
S_ += section(6, "D-separation", "lecture slides  ·  Pearl 1988")
S_.append(box("def", "Definition (lecture)", "X and Y are <b>d-separated</b> by evidence E if <b>every</b> undirected path between them is blocked: some node V on "
              "it is either (a) in a chain or fork with V observed, or (b) a collider with neither V nor any descendant of V observed. "
              "<b>Theorem</b>: if X and Y are d-separated given E then P(X | Y, E) = P(X | E)."))
DROWS = [["Question", "Paths", "Verdict (checked)"]]
DWHY = ["B ← A → D open (A unobserved); B → C ← D blocked", "fork at A blocked; collider at C blocked", "collider C observed: B → C ← D opens",
        "A → B → C open", "A → B → C blocked, A → D → C still open", "both chains blocked"]
for (x, y, z), ds, why in zip(DQ, DR, DWHY):
    DROWS.append([f"{x} ⊥ {y}" + (f" | {', '.join(z)}" if z else ""), why, f"{TICK} independent" if ds else f"{CROSS} dependent"])
S_.append(KeepTogether([P("<b>The lecture's diamond</b> (A → B, A → D, B → C, D → C): A-B-C and A-D-C are serial, B-A-D diverging, B-C-D converging.", BODY),
                        pair(diamond_fig(), table(DROWS, [70, 160, W - 190 - 6 - 230]))]))
S_.append(P("Each verdict is decided by an algorithm (the moralised ancestral graph: keep the ancestors of the variables involved, join co-parents, drop "
            "the arrows, delete the evidence, test connectivity) <b>and</b> confirmed numerically on a version of the network with concrete tables.", SMALL))
S_.append(box("exam", "Independence questions: name the trail", "Never just answer \"independent\". Write: the shape (chain / fork / collider), the middle "
              "node, whether it (or a descendant) is observed, and therefore open or blocked, for <b>every</b> trail. No arithmetic is needed."))
S_.append(box("warn", "The Orion practice bank's \"why\" column is unreliable", [
    "Every verdict in the Orion tables is right, but the shape and explanation are auto-generated and sometimes wrong. Corrected:",
    "<b>Q5</b> S, R knowing nothing: dependent through the <b>fork</b> S ← C → R (not \"collider\"); independent given C (both checked here). "
    "<b>Q9</b> L, M: dependent through the fork L ← S → M. <b>Q13</b> C, B: the fork C ← X → B. <b>Q15</b> G, P: the fork G ← R → P.",
    "<b>Q15</b> F, P given Y: dependent because Y is an observed collider on F → G → Y ← P (not \"chain, blocked\"). "
    "<b>Q7</b> L, G: the only trail L ← B → S ← F → G has an unobserved collider S, so independent (the text's \"open\" is wrong; checked here). "
    "<b>Q14</b> M, A given D: dependent because observing D opens M → D ← T → A.",
    "Display glitches: write 0.2 and 0.3, not 0.19999999999999996 and 0.30000000000000004."]))

# ---------------------------------------------------------------- 7
S_ += section(7, "The chain rule, derived", "lecture slides")
S_.append(KeepTogether([P("For the network A → C ← B, C → D, the lecture derives the factorisation step by step, each step justified by a d-separation:", BODY),
    pair(chain_fig(), table([["Step", "Justification"],
                             ["P(ABCD) = P(D | ABC) P(ABC)", "product rule"],
                             ["= P(D | C) P(ABC)", "D d-separated from A, B given C"],
                             ["= P(D | C) P(C | AB) P(AB)", "product rule"],
                             ["= P(D | C) P(C | AB) P(A) P(B)", "A d-separated from B (collider C unobserved)"]], [150, W - 190 - 6 - 150]))]))
S_.append(P(f"Checked on all 16 rows of a concrete version: each line equals the previous one. The network stores {CR.params()} numbers instead of 15."))
S_.append(KeepTogether([P("<b>Lecture exercise (unanswered on the slide):</b> draw the network for P(ABCD) = P(D) P(C | D) P(B | CD) P(A | BCD).", BODY),
    pair(exercise_fig(), P("Each factor P(X | parents) gives X its parents: C ← D; B ← C, D; A ← B, C, D. The result is the <b>fully connected</b> DAG "
                           f"with 6 arrows and {EXC_PARAMS} = 2<super>4</super> − 1 parameters: it asserts <b>no</b> independence at all. Any ordering of the "
                           "chain rule gives a valid, but possibly useless, network. A good network follows <b>causal</b> order (causes before effects), "
                           "which leaves out the most arrows.", BODY))]))

# ---------------------------------------------------------------- 8
S_ += section(8, "Icy roads: Bayes' rule in a network", "lecture slides")
S_.append(P("<i>Inspector Smith is waiting for Holmes and Watson, who are driving separately. His secretary says Watson has crashed. \"The roads must be "
            "icy: Holmes will crash too.\" \"No, the roads are not icy,\" she says. What should he believe?</i>", SMALL))
S_.append(fig(icy_fig(), "Figure 4. A fork: icy roads cause both crashes."))
S_.append(table([["Quantity", "Working", "Value (computed)"],
                 ["P(W)", "0.7 × 0.8 + 0.3 × 0.1", f"{I_W:.2f}"],
                 ["P(I | W)", "0.56 / 0.59  (Bayes' rule)", f"{I_IW:.5f}  (slide: .95)"],
                 ["P(H | W)", "P(I | W) × 0.8 + P(¬I | W) × 0.1 = (0.448 + 0.003) / 0.59", f"{I_HW:.5f}"],
                 ["P(H | W, ¬I)", "H d-separated from W given I, so = P(H | ¬I)", f"{I_HWNI:.1f}"]],
                [80, 250, W - 330]))
S_.append(Spacer(1, 6))
S_.append(box("warn", "P(H | W) = 0.765 on the slide is a rounding artefact", [f"The slide uses the rounded 0.95 / 0.05: 0.95 × 0.8 + 0.05 × 0.1 = "
              f"{SLIDE_HW:.3f}. Exactly, (0.8 × 0.56 + 0.1 × 0.03) / 0.59 = 0.451 / 0.59 = <b>{I_HW:.4f}</b>. Carry fractions, round at the end.",
              f"The slide also says P(H) is \"raised from .59\" without having computed P(H); by symmetry P(H) = {I_H:.2f}. And \"H: Homes had an accident\" "
              "means Holmes."]))

# ---------------------------------------------------------------- 9
S_ += section(9, "Inference by enumeration", "lecture slides  ·  AIMA 13.3")
S_.append(P("<b>The recipe</b> for any query P(X | e) in a small network:"))
S_ += bullets(["<b>1. Conditional probability</b>: P(X | e) = P(X, e) / P(e) = α P(X, e).",
               "<b>2. Marginalise</b> the hidden variables y: P(X, e) = Σ<sub>y</sub> P(X, e, y).",
               "<b>3. Chain rule</b>: write each joint term as the product of one CPT entry per node.",
               "<b>4. Compute</b> both P(x, e) and P(¬x, e), then <b>normalise</b>: α = 1 / (sum of the two). Check the answers add to 1."])
S_.append(P(f"<b>Lecture's worked example</b>: P(I | W, ¬H). Here nothing is hidden. P(i, w, ¬h) = 0.7 × 0.8 × 0.2 = {EN_NUM:.3f}; "
            f"P(¬i, w, ¬h) = 0.3 × 0.1 × 0.9 = {EN_OTH:.3f}. So P(i | w, ¬h) = {EN_NUM:.3f} / ({EN_NUM:.3f} + {EN_OTH:.3f}) = <b>{I_IWNH:.3f}</b>. "
            "The secretary's news that Holmes did <i>not</i> crash lowers icy from 0.949 to 0.806."))
S_.append(box("warn", "Numerator on the enumeration slide", "Line 2 writes P(I = 1 | W = 1, H = 0) / P(W = 1, H = 0). The numerator must be the "
              "<b>joint</b> P(I = 1, W = 1, H = 0). The final 0.806 is correct."))
S_.append(box("tip", "Barren nodes", "A hidden variable with no observed descendant sums to 1 and can be dropped before you start. In P(j) on the alarm, "
              "M disappears; in the 2026 exam (section 12), node A disappears from every part."))

# ---------------------------------------------------------------- 10
S_ += section(10, "The LA sprinkler exercise, solved", "lecture slides  ·  unanswered there")
S_.append(P("<i>Holmes's lawn (H) is wet if it rained (R) or his sprinkler (S) ran; Watson's lawn (W) has no sprinkler.</i> Find the seven quantities.", SMALL))
S_.append(fig(la_fig(), "Figure 5. The LA network (after Pearl). R is the common cause of both lawns; R and S are both causes of H."))
LAWHY = ["0.1 × 0.2 × 1.0 × 1.0", "Σ<sub>r,s</sub> P(r) P(s) P(h | r, s)", "0.2 / 0.344  (P(r, h) = 0.2 × 1.0)", "(0.02 + 0.072) / 0.344",
         "Σ<sub>r</sub> P(r | h) P(w | r)", f"{LA_UNR:.4f} / ({LA_UNR:.4f} + {LA_UNNR:.4f})", "Σ<sub>r</sub> P(s, r, w, h) / P(w, h)"]
S_.append(table([["Query", "Working", "Value (computed)"]] + [[k, w, f"{v:.5f}"] for (k, v), w in zip(LAV.items(), LAWHY)], [90, 250, W - 340]))
S_.append(Spacer(1, 6))
S_.append(box("deeper", "Go deeper: the logic behind it  ·  two effects of one piece of evidence", [
    f"Seeing Holmes's wet lawn raises both causes: rain from 0.2 to {LAV['P(R | H)']:.3f} and the sprinkler from 0.1 to {LAV['P(S | H)']:.3f}. "
    f"Then seeing Watson's lawn wet too makes rain likely ({LAV['P(R | W, H)']:.3f}) and so <b>explains away</b> the sprinkler, which drops to "
    f"{LAV['P(S | W, H)']:.3f}: the collider R → H ← S at work."]))

# ---------------------------------------------------------------- 11
S_ += section(11, "Tutorial 7: the student network", "Tutorial7.pdf  ·  = the Orion past paper")
S_.append(P("<i>An instructor wants to determine whether a student has understood the material, based on exam score.</i> Tutorial 7 is the Orion "
            "past-paper question word for word: same network, same tables, same five parts.", SMALL))
S_.append(fig(stu_fig(), "Figure 6. The student network with its tables."))
S_.append(table([["Part", "Asked", "Working", "Value (computed)"],
                 ["(i)", "P(i, h, g, u, e)", "0.7 × 0.6 × 0.8 × 0.9 × 0.9", f"{SV[0]:.5f}"],
                 ["(ii)", "P(g)", "0.7 × 0.8 + 0.3 × 0.5", f"{SV[1]:.2f}"],
                 ["(iii)", "P(u)", "Σ<sub>i,h</sub> P(i) P(h) P(u | i, h) = .378 + .084 + .090 + .012", f"{SV[2]:.3f}"],
                 ["(iv)", "P(i | g)", "0.56 / 0.71", f"{SV[3]:.5f}"],
                 ["(v)", "P(e)", "Σ<sub>g,u</sub> P(g, u) P(e | g, u), with P(g, u) = Σ<sub>i</sub> P(i) P(g | i) Σ<sub>h</sub> P(h) P(u | i, h)", f"{SV[4]:.4f}"]],
                [34, 80, 290, W - 404]))
S_.append(Spacer(1, 6))
S_.append(box("warn", "Part (v): G and U are NOT independent", [
    f"They share the parent I, so P(g, u) = {P_GU:.4f} but P(g) P(u) = {SV[1] * SV[2]:.5f}. Using P(g) P(u) is wrong in principle.",
    "It happens to give the right answer here only because E's table is additive (0.9 − 0.5 = 0.7 − 0.3 = 0.4), so P(e) depends on P(g) and P(u) "
    "separately (checked). Change one entry of E's table and the shortcut fails. Do the full sum."]))
SROWS = [["Question", "Verdict (checked)", "Reason"]]
SWHY = ["only trail I → U ← H; collider U unobserved", "E is a descendant of the collider U: opens it", "fork at I blocked; collider E unobserved",
        "observing the collider E opens G → E ← U", "G ← I → U ← H: collider U unobserved", "every trail from I to E passes through G or U, observed"]
for (x, y, z), ds, why in zip(STU_Q, STU_R, SWHY):
    SROWS.append([f"{x} ⊥ {y}" + (f" | {', '.join(z)}" if z else ""), f"{TICK} independent" if ds else f"{CROSS} dependent", why])
S_.append(KeepTogether([P("<b>Independence in the student network</b> (a likely extra part):", BODY), table(SROWS, [90, 100, W - 190])]))

# ---------------------------------------------------------------- 12
S_ += section(12, "Final exam 2026 Q2(c), worked", "20 May 2026  ·  17 marks  ·  3 d.p.")
S_.append(fig(flu_fig(), "Figure 7. The exam's network: I → C, I → F, C → A, F → A (letters as on the paper; I is influenza)."))
S_.append(table([["Part", "Asked", "Working", "Answer"],
                 ["(i) 2", "P(C)", "0.75 × 0.2 + 0.25 × 0.5 = 0.15 + 0.125", f3(FV[0])],
                 ["(ii) 3", "P(I | C)", "0.15 / 0.275  (Bayes' rule) = 6/11", f3(FV[1])],
                 ["(iii) 5", "P(F | C)", "Σ<sub>i</sub> P(i | C) P(F | i), since F ⊥ C | I:  (0.15 × 0.7 + 0.125 × 0.25) / 0.275 = 0.13625 / 0.275", f3(FV[2])],
                 ["(iv) 7", "P(¬I | C)", "P(¬I, C) = Σ<sub>f</sub> Σ<sub>a</sub> P(¬I) P(C | ¬I) P(f | ¬I) P(a | C, f) = 0.25 × 0.5 × 1 × 1 = 0.125;  "
                  "P(I, C) = 0.15;  α = 1 / 0.275", f3(FV[3])]],
                [40, 56, 340, W - 436]))
S_.append(Spacer(1, 6))
S_.append(box("exam", "Where the marks are", ["A's table is a <b>distractor</b> in every part: A is a barren node. In (iv) still write the full double sum and "
              "show Σ<sub>a</sub> P(a | C, f) = 1 and Σ<sub>f</sub> P(f | ¬I) = 1: the 7 marks reward the chain rule and the marginalisation, not just 0.455.",
              "Sanity check: (iv) = 1 − (ii) = 5/11. Give 3 decimal places as asked."]))

# ---------------------------------------------------------------- 13
S_ += section(13, "Certainty factors (MYCIN)", "catalogue outcome  ·  not in the slides  ·  links to week 8")
S_.append(P("MYCIN (Shortliffe and Buchanan, Stanford, 1975) diagnosed blood infections with about 450 rules. Doctors found probabilities hard to give, so "
            "each rule and fact carries a <b>certainty factor</b> CF in [−1, 1]: +1 certainly true, −1 certainly false, 0 no information."))
S_.append(table([["Piece", "Definition", "Example (computed)"],
                 ["Measure of belief", "MB(h, e) = (P(h | e) − P(h)) / (1 − P(h)) if evidence raises h", f"P(h) = 0.2, P(h | e) = 0.6: MB = {MB1:.2f}"],
                 ["Measure of disbelief", "MD(h, e) = (P(h) − P(h | e)) / P(h) if evidence lowers h", f"P(h) = 0.2, P(h | e) = 0.05: MD = {MD2:.2f}"],
                 ["Certainty factor", "CF = MB − MD", "+0.5 and −0.75 above"],
                 ["Premise with AND / OR", "CF(e1 ∧ e2) = min;  CF(e1 ∨ e2) = max", "min(0.8, 0.6) = 0.6"],
                 ["Through a rule", "CF(h) = CF(rule) × max(0, CF(premise))", "0.7 × 0.6 = 0.42"],
                 ["Two rules, both ≥ 0", "CF1 + CF2 (1 − CF1)", "0.42 + 0.5 × 0.58 = 0.71"],
                 ["Both < 0", "CF1 + CF2 (1 + CF1)", f"−0.3, −0.5 → {cf_comb(-0.3, -0.5):.2f}"],
                 ["Opposite signs", "(CF1 + CF2) / (1 − min(|CF1|, |CF2|))", f"0.71, −0.4 → {CF_ALL:.4f}"]],
                [100, 210, W - 310]))
S_.append(Spacer(1, 6))
S_.append(box("tip", "Worked chain (the week 8 example, extended)", [
    "R1: IF fever AND cough THEN flu (CF 0.7), with CF(fever) = 0.8, CF(cough) = 0.6 → 0.7 × min(0.8, 0.6) = <b>0.42</b>.  "
    "R2: IF aches THEN flu (0.5), aches certain → <b>0.5</b>.  Combined: 0.42 + 0.5 × 0.58 = <b>0.71</b> (either order gives the same; checked).",
    f"R3: IF vaccinated THEN flu (−0.4), vaccinated certain → −0.4.  Final: (0.71 − 0.4) / (1 − 0.4) = <b>{CF_ALL:.4f}</b>."]))
S_.append(box("deeper", "Go deeper: the logic behind it  ·  why CFs fell out of favour", [
    "CFs are <b>modular</b>: each rule is applied on its own, with no table over all the variables. That is their appeal and their flaw. "
    "Heckerman (1986) showed the combination rules are consistent with probability only under strong independence assumptions that rarely hold.",
    f"They also ignore the <b>prior</b>. MB = 0.5 can mean P(h) going from 0.2 to {POST_A:.2f} or from 0.01 to {POST_B:.3f}; the CF cannot tell these apart. "
    "Bayesian networks keep the modularity (one table per node) and fix both problems, which is why they replaced CFs."]))

# ---------------------------------------------------------------- 14
S_ += section(14, "Decisions: expected utility", "catalogue outcome  ·  AIMA 16.1-16.6")
S_.append(P("Probabilities say what to <b>believe</b>; <b>utilities</b> say what we <b>want</b>. A rational agent chooses the action with the "
            "<b>maximum expected utility</b> (MEU): EU(a) = Σ<sub>s</sub> P(s | a, e) U(s)."))
S_.append(fig(decision_fig(), f"Figure 8. Umbrella decision with P(rain) = {PRAIN}: EU(take) = 0.3 × 70 + 0.7 × 80 = {EU0['take']:.0f}; "
              f"EU(leave) = 0.7 × 100 = {EU0['leave']:.0f}."))
S_.append(P(f"<b>Adding evidence with Bayes' rule.</b> A forecast says \"rain\" with P(fr | rain) = {FC_R}, P(fr | dry) = {FC_NR}. "
            f"P(fr) = {P_FC:.2f}; P(rain | fr) = {P_R_FC:.4f}; P(rain | no fr) = {P_R_NFC:.4f}. Recomputing: with a rain forecast, "
            f"EU(take) = {EU_FC['take']:.2f} vs EU(leave) = {EU_FC['leave']:.2f}, so <b>{BEST_FC}</b>; without one, EU(take) = {EU_NFC['take']:.2f} vs "
            f"EU(leave) = {EU_NFC['leave']:.2f}, so <b>{BEST_NFC}</b>."))
S_.append(box("deeper", "Go deeper: the logic behind it  ·  what is information worth?", [
    f"Deciding after the forecast earns {P_FC:.2f} × {EU_FC[BEST_FC]:.2f} + {1 - P_FC:.2f} × {EU_NFC[BEST_NFC]:.2f} = <b>{EU_INFO:.1f}</b>, against "
    f"{EU0[BEST0]:.0f} without it. The <b>value of the forecast</b> is the difference, <b>{VPI:.1f}</b> utility units: the most it is worth "
    "paying for. Information has value only if it can change the decision.",
    f"Indifference point: taking and leaving tie when 80 − 10p = 100 − 100p, p = {P_EQ:.3f}. Above that probability of rain, take the umbrella."]))

# ---------------------------------------------------------------- 15
S_ += section(15, "Beyond: exact vs approximate inference", "AIMA 13.3-13.4")
S_.append(box("beyond", "Variable elimination and complexity", [
    "Enumeration recomputes the same products many times: O(2<super>n</super>) for n variables. <b>Variable elimination</b> sums out one hidden variable "
    "at a time and stores the intermediate <b>factors</b> (dynamic programming, week 6). On a <b>polytree</b> (at most one path between any two nodes) "
    "it is linear in the size of the network; in general, exact inference is <b>NP-hard</b> (#P-hard)."]))
S_.append(box("beyond", "Approximate inference by sampling", [
    f"<b>Rejection sampling</b>: draw samples in topological order from the CPTs, discard those that disagree with the evidence, count. On the icy road, "
    f"20,000 samples (fixed seed) give P(I | W) ≈ <b>{SAMPLED:.3f}</b> against the exact {I_IW:.3f}. Rare evidence wastes most samples, so "
    "<b>likelihood weighting</b> fixes the evidence and weights each sample instead; <b>Gibbs sampling</b> (MCMC, named on the slides) resamples one "
    "variable at a time given its Markov blanket.",
    "<b>Markov chains</b> and <b>hidden Markov models</b> extend networks over time (AIMA 14); <b>naive Bayes</b> (week 12) is the network "
    "Class → each feature, with all features independent given the class."]))

# ---------------------------------------------------------------- 16
S_ += section(16, "Exam technique", "how a Bayes-net question is marked")
S_ += bullets(["<b>List each variable with its parents</b>, then write the factorisation P(...) = Π P(x | parents) before any numbers.",
               "<b>Classify the question</b>: all variables fixed (multiply), hidden only (sum), or evidence (sum, then normalise).",
               "<b>Name the hidden variables</b> you sum over, and drop barren nodes with a sentence saying why.",
               "<b>Write \"false\" entries as 1 − p</b> explicitly: P(¬e | g, u) = 1 − 0.9 = 0.1.",
               "<b>Show both unnormalised numbers</b>, then α; check the posterior and its complement add to 1.",
               "<b>Keep exact fractions or 5+ digits</b> until the end; round to the requested places (3 d.p. in 2026).",
               "<b>Independence</b>: shape, middle node, observed or not, open or blocked, for every trail; no calculation.",
               "<b>Bayes' rule</b>: write P(e) = P(e | h)P(h) + P(e | ¬h)P(¬h) in full; the base rate is usually where marks are lost."])
S_.append(box("exam", "Marks seen", "Tutorial 7 / Orion: 20 marks, five parts (joint, two marginals, a posterior, a two-level marginal). Final 2026 Q2(c): "
              "17 marks (2 + 3 + 5 + 7). Naive Bayes (2026 Q3(a), 10 marks) is the same machinery: see week 12."))

# ---------------------------------------------------------------- 17
S_ += section(17, "Revision questions", "cover the right-hand column and test yourself")
QA = [("State Bayes' rule with its denominator expanded.", "total probability", "P(h | e) = P(e | h)P(h) / [P(e | h)P(h) + P(e | ¬h)P(¬h)]."),
      ("Why is P(disease | +) small for a rare disease?", "base rate", "False positives from the large healthy group outnumber the true positives."),
      ("What does an arrow in a Bayes net mean?", "direct", "Direct influence: the child's CPT is conditioned on the parent."),
      ("How many numbers does a Boolean node with k parents need?", "rows", "2<super>k</super> (one P(true) per parent combination)."),
      ("Alarm network vs full joint: how many numbers?", "1+1+4+2+2", "10 vs 2<super>5</super> − 1 = 31."),
      ("Write the joint of a Bayes net.", "product", "P(x<sub>1</sub>..x<sub>n</sub>) = Π P(x<sub>i</sub> | parents(X<sub>i</sub>))."),
      ("Three kinds of query?", "fixed, hidden, evidence", "Everything fixed: multiply. Hidden: sum. Evidence: sum both, normalise."),
      ("P(b | j, m) on the alarm?", "0.28", f"{A_BJM:.5f}."),
      ("P(b | j, ¬m)?", "the slide's story", f"{A_BJNM:.5f}: Mary's silence is strong evidence of no alarm."),
      ("When is a chain A → B → C blocked?", "middle", "When B is observed."),
      ("When is a collider A → B ← C open?", "opposite", "When B or one of its descendants is observed."),
      ("What is explaining away?", "two causes", "Observing an effect makes its independent causes dependent: one cause lowers the other."),
      ("Give P(b | a) and P(b | a, e).", "alarm", f"{A_BA:.4f} and {A_BAE:.4f}."),
      ("Define d-separation.", "every path", "Every path is blocked given E (an observed chain/fork middle, or an unobserved collider with no observed descendant)."),
      ("What does the network P(D)P(C|D)P(B|CD)P(A|BCD) assert?", "fully connected", "No independences: it has all 6 arrows and 15 parameters."),
      ("Icy roads: P(I | W)?", "0.56 / 0.59", f"{I_IW:.5f}."),
      ("Icy roads: P(H | W), exactly?", "not .765", f"0.451 / 0.59 = {I_HW:.5f}."),
      ("Why is P(H | W, ¬I) = P(H | ¬I)?", "fork", "H and W are d-separated given I."),
      ("The four steps of enumeration?", "C, M, C, N", "Conditional probability, marginalise, chain rule, normalise."),
      ("What is a barren node?", "sums to 1", "A hidden node with no observed descendants; it can be removed."),
      ("LA exercise: P(S | H) and P(S | W, H)?", "falls", f"{LAV['P(S | H)']:.4f} then {LAV['P(S | W, H)']:.4f} (explaining away)."),
      ("Student network P(e)?", "full sum", f"{SV[4]:.4f}."),
      ("Exam 2026: P(C), P(I | C), P(F | C), P(¬I | C)?", "3 d.p.", "0.275, 0.545, 0.495, 0.455."),
      ("Define MB and MD.", "relative change", "MB = (P(h|e) − P(h)) / (1 − P(h)); MD = (P(h) − P(h|e)) / P(h); CF = MB − MD."),
      ("Combine CFs 0.42 and 0.5.", "both positive", "0.42 + 0.5 × 0.58 = 0.71."),
      ("A main criticism of CFs?", "prior", "They ignore priors and assume independence; inconsistent with probability (Heckerman)."),
      ("What is the MEU principle?", "expected", "Choose the action maximising Σ P(outcome) × U(outcome)."),
      ("Value of information?", "changes decisions", "EU when deciding after seeing the evidence minus EU without it; zero if it cannot change the choice.")]
S_.append(qa_table(QA))

# ---------------------------------------------------------------- 18
S_ += section(18, "Practice problems", "answers on the next page, checked by code")
S_ += bullets(["<b>P1.</b> 2% of patients have a condition. A test has sensitivity 95% and a 10% false-positive rate. Find P(condition | +).",
               "<b>P2.</b> On the alarm network, find P(a | b) and P(j | b).",
               "<b>P3.</b> In the student network (Figure 6), decide: (a) I ⊥ H; (b) I ⊥ H | E; (c) G ⊥ U | I; (d) G ⊥ U | I, E.",
               "<b>P4.</b> Draw the network for P(A) P(B) P(C | A, B) P(D | C) P(E | C). How many numbers does it need? Is D ⊥ E | C? Is A ⊥ B | D?",
               "<b>P5.</b> Icy roads: find P(I | H), P(W | H, I) and P(W | H).",
               "<b>P6.</b> CFs: R1: IF x AND y THEN h (0.9), CF(x) = 0.7, CF(y) = 0.5. R2: IF z THEN h (0.6), CF(z) = 0.8. R3: IF w THEN h (−0.5), w certain. "
               "Find the CF of h after each rule.",
               "<b>P7.</b> Invest: +100 in a boom (P = 0.4), −40 in a bust. Savings: +10 either way. Which has the higher EU? At what P(boom) do they tie?"])
S_.append(PageBreak())
S_.append(P("<b>Answers to the practice problems</b>", H2))
S_ += bullets([f"<b>P1.</b> P(+) = 0.95 × 0.02 + 0.10 × 0.98 = 0.117; P(c | +) = 0.019 / 0.117 = <b>{PP1:.4f}</b>.",
               f"<b>P2.</b> P(a | b) = Σ<sub>e</sub> P(e) P(a | b, e) = 0.002 × 0.95 + 0.998 × 0.94 = <b>{P_A_B:.5f}</b>. "
               f"P(j | b) = P(a | b) × 0.9 + P(¬a | b) × 0.05 = <b>{P_J_B:.5f}</b>.",
               f"<b>P3.</b> (a) <b>{'independent' if STU_R[0] else 'dependent'}</b>; (b) <b>{'independent' if STU_R[1] else 'dependent'}</b> (E is a descendant "
               f"of the collider U); (c) <b>{'independent' if STU_R[2] else 'dependent'}</b>; (d) <b>{'independent' if STU_R[3] else 'dependent'}</b> "
               "(observed collider E). All four checked numerically."])
S_.append(KeepTogether([pair(bn_fig(190, 118, {"A": (40, 100, ""), "B": (150, 100, ""), "C": (95, 60, ""), "D": (50, 16, ""), "E": (140, 16, "")},
                                    [("A", "C"), ("B", "C"), ("C", "D"), ("C", "E")]),
                             P(f"<b>P4.</b> 1 + 1 + 4 + 2 + 2 = <b>{PP4.params()}</b> numbers (vs 31). D ⊥ E | C: <b>yes</b> (fork at C, observed). "
                               "A ⊥ B | D: <b>no</b>: D is a descendant of the collider C, so observing it opens A → C ← B. (A ⊥ B with nothing observed: yes.)", BODY))]))
S_ += bullets([f"<b>P5.</b> By symmetry P(I | H) = <b>{PP5[0]:.5f}</b>. P(W | H, I) = P(W | I) = <b>{PP5[1]:.1f}</b> (d-separated by I). "
               f"P(W | H) = <b>{PP5[2]:.5f}</b>, the same as P(H | W).",
               f"<b>P6.</b> R1: 0.9 × min(0.7, 0.5) = <b>{PP6[0]:.2f}</b>. R2: 0.6 × 0.8 = {PP6[1]:.2f}, combined 0.45 + 0.48 × 0.55 = <b>{PP6[2]:.3f}</b>. "
               f"R3: (0.714 − 0.5) / (1 − 0.5) = <b>{PP6[3]:.3f}</b>.",
               f"<b>P7.</b> EU(invest) = 0.4 × 100 + 0.6 × (−40) = <b>{PP7[0]:.0f}</b>; EU(savings) = <b>{PP7[1]:.0f}</b>: invest. "
               f"Tie when 140p − 40 = 10, p = <b>{PP7[2]:.3f}</b>."])

# ---------------------------------------------------------------- 19
S_.append(PageBreak())
S_ += section(19, "One-page summary", "pin this up")
SB = st("sb", parent=BUL, fontSize=8.3, leading=10.4)
L = [P("<b>Probability and networks</b>", H3)] + bullets([
    "Sum rule, product rule, chain rule; P(x | e) = α P(x, e).",
    "Bayes: P(h | e) = P(e | h)P(h) / P(e). Mind the base rate (test: 15%).",
    "Bayes net = DAG + one CPT per node; joint = Π P(x | parents).",
    "k Boolean parents → 2^k numbers. Alarm: 10 vs 31.",
    "Chain and fork: blocked by observing the middle.",
    "Collider: blocked until it or a descendant is observed (explaining away).",
    "D-separated ⇒ conditionally independent.",
    "Enumeration: conditional prob → marginalise → chain rule → normalise.",
    "Barren nodes sum to 1: drop them.",
    "Alarm: P(b | j, m) = 0.284; P(b | j, ¬m) = 0.005.",
    "Icy: P(W) = .59, P(I | W) = .949, P(H | W) = .764 (not .765), P(I | W, ¬H) = .806."], SB)
R_ = [P("<b>Worked answers and decisions</b>", H3)] + bullets([
    "LA: P(H) = .344, P(R | H) = .581, P(S | H) = .267, P(S | W, H) = .150.",
    "Tutorial 7: .27216, .71, .564, .78873, .6676 (G, U dependent).",
    "Exam 2026: .275, .545, .495, .455 (A is barren).",
    "CF = MB − MD in [−1, 1]; AND = min, OR = max; rule: CF × premise.",
    "Combine: a + b(1 − a); a + b(1 + a); (a + b)/(1 − min|.|).",
    "CFs ignore priors; Bayes nets replaced them.",
    "MEU: EU(a) = Σ P(s) U(s); pick the largest.",
    "Umbrella: 77 vs 70 → take; forecast worth 8.4.",
    "Exact inference NP-hard in general; sampling approximates it.",
    "Orion's \"why\" column: verdicts right, shapes often wrong."], SB)
S_ += [summary_table(L, R_), Spacer(1, 8)]
S_.append(P("Further reading: AIMA (Russell and Norvig, 4th ed.) Ch 12-13 and 16; Pearl, <i>Probabilistic Reasoning in Intelligent Systems</i> (1988); "
            "Koller and Friedman, <i>Probabilistic Graphical Models</i> (2009); Stanford CS221 and Berkeley CS188 notes on Bayes nets. Every number in "
            "these notes is computed by tools/notes/build_week10_pdf.py.", SMALL))

doc.build(S_)
print("wrote", OUT)
