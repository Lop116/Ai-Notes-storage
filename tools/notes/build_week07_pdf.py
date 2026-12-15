# Builds the printable Week 7 revision notes (A4 PDF): propositional and first-order logic, the representation half.
# Run from the repo root:  python3 -I tools/notes/build_week07_pdf.py
# Every truth table, model count, verdict and countermodel is computed in this file (a small truth-table engine and a
# finite-domain FOL model checker) and checked (assert) against the results recorded in tools/verify_sources.py
# ("LOGIC (truth tables)", "LECTURE: Propositional logic", "HANDOUT: Essential translation to FOL", "IMAGE: AIMA Fig 7.11",
# "TUTORIAL 4", "WEEK 7 NOTES"). The Python listing is executed here too, so the printed code is known to run.

import os, sys, io, contextlib
from itertools import product, combinations
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from notelib import *   # noqa: F401,F403
from reportlab.graphics.shapes import Polygon, Circle, Ellipse
import notelib

# Liberation Sans lacks most logic symbols (and draws a few others as boxes): route them all through the DejaVu symbol
# font in every Paragraph so the notation looks the same everywhere.
LOGIC = "¬∧∨⇒⇔∀∃⊨⊢⊭≡≢≠∴∈∉⊆∪⊕⊤⊥"
_BAD = {c: sym(c) for c in LOGIC}
class _GP(notelib.Paragraph):
    def __init__(self, text, *a, **k):
        for c, r in _BAD.items(): text = text.replace(c, r)
        super().__init__(text, *a, **k)
notelib.Paragraph = _GP
Paragraph = _GP

OUT = os.path.join(ROOT, "semester-1", "week-07-logical-representation", "Week07_Logic_Representation_Revision.pdf")
GREEN = HexColor("#2F855A"); PALEG = HexColor("#DDF0DA"); PALER = HexColor("#FBE3E0"); PALEP = HexColor("#FCE4F1")

# ================================================================ propositional engine
TF = (True, False)
def imp(a, b): return (not a) or b
def iff(a, b): return a == b
def envs(atoms): return [dict(zip(atoms, v)) for v in product(TF, repeat=len(atoms))]   # T-first, textbook order
def models(f, atoms): return [e for e in envs(atoms) if f(e)]
def valid(f, atoms): return all(f(e) for e in envs(atoms))
def satisfiable(f, atoms): return any(f(e) for e in envs(atoms))
def equiv(f, g, atoms): return all(f(e) == g(e) for e in envs(atoms))
def first_diff(f, g, atoms): return next((e for e in envs(atoms) if f(e) != g(e)), None)
def entails(kb, q, atoms): return all(q(e) for e in models(kb, atoms))
def status(f, atoms):
    return "valid" if valid(f, atoms) else ("satisfiable" if satisfiable(f, atoms) else "unsatisfiable")
def tv(b): return "T" if b else "F"
def show(e, names=None): return ", ".join(f"{(names or {}).get(k, k)} = {tv(v)}" for k, v in e.items())

def tfc(v, bold=False):
    col = GREEN.hexval() if v else RED.hexval()
    return Paragraph(f'<font name="Body-B" color="{col}">{tv(v)}</font>', CELLC)

def tt_flow(atoms, cols, names=None, hl=None, cw=None, hl_col=PALEG, sep=True):
    """A truth table: one row per assignment, atoms first, then the computed columns. hl(env) shades a row."""
    names = names or {}
    head = [Paragraph(names.get(a, a), st("tth", parent=HEAD, alignment=TA_CENTER)) for a in atoms] + \
           [Paragraph(h, st("tth2", parent=HEAD, alignment=TA_CENTER)) for h, _ in cols]
    rows, extra = [head], []
    for i, e in enumerate(envs(atoms), 1):
        rows.append([tfc(e[a]) for a in atoms] + [tfc(f(e)) for _, f in cols])
        if hl and hl(e): extra.append(("BACKGROUND", (0, i), (-1, i), hl_col))
    n = len(atoms) + len(cols)
    cw = cw or [W / n] * n
    if sep: extra.append(("LINEAFTER", (len(atoms) - 1, 0), (len(atoms) - 1, -1), 1.6, NAVY))
    return table(rows, cw, zebra=False, extra=[("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 1.6),
                                                ("BOTTOMPADDING", (0, 0), (-1, -1), 1.6)] + extra)

# ================================================================ finite-domain FOL engine
class M:
    """A first-order model: a domain of objects and an interpretation of each predicate as a set of tuples."""
    def __init__(self, dom, **preds):
        self.D = list(dom); self.R = {k: {t if isinstance(t, tuple) else (t,) for t in v} for k, v in preds.items()}
    def __getattr__(self, name):
        R = self.__dict__["R"]
        if name in R: return lambda *args: tuple(args) in R[name]
        raise AttributeError(name)
def A(m, f): return all(f(x) for x in m.D)
def E(m, f): return any(f(x) for x in m.D)
def subsets(xs): return [set(c) for r in range(len(xs) + 1) for c in combinations(xs, r)]

def toc_table2(items, w=W / 2 - 8):
    t = Table([[Paragraph(f'<font name="Body-B" color="{NAVY.hexval()}">{a}</font>', CELL), Paragraph(b, CELL)] for a, b in items],
              colWidths=[8 * mm, w - 8 * mm])
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.3, RULE), ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]))
    return t

def fig(drawing, caption): return KeepTogether([drawing, P(caption, CAP)])
def S(t, x, y, size=8.5, col=colors.black, font="Body", anchor="middle"):
    return String(x, y, t, fontName=font, fontSize=size, fillColor=col, textAnchor=anchor)

# ================================================================ 1-2. connectives, (p ∧ q) ∨ r
CONN = [("¬P", lambda e: not e["P"]), ("P ∧ Q", lambda e: e["P"] and e["Q"]), ("P ∨ Q", lambda e: e["P"] or e["Q"]),
        ("P ⇒ Q", lambda e: imp(e["P"], e["Q"])), ("P ⇔ Q", lambda e: iff(e["P"], e["Q"]))]
assert [r for r in envs("PQ") if not imp(r["P"], r["Q"])] == [{"P": True, "Q": False}]     # ⇒ false only at T, F
assert equiv(lambda e: imp(e["P"], e["Q"]), lambda e: (not e["P"]) or e["Q"], "PQ")
assert equiv(lambda e: iff(e["P"], e["Q"]), lambda e: imp(e["P"], e["Q"]) and imp(e["Q"], e["P"]), "PQ")
PQR = lambda e: (e["p"] and e["q"]) or e["r"]
assert len(models(PQR, "pqr")) == 5 and len(envs("pqr")) == 2 ** 3

# ================================================================ 3. Tutorial 4 Q2 model counts (4 symbols A-D)
Q2 = [("(a)", "(A ∧ B) ∨ (B ∧ C)", lambda e: (e["A"] and e["B"]) or (e["B"] and e["C"]), "B with A or C: 3 rows of A, B, C (B = T, not A = C = F)"),
      ("(b)", "A ∨ B", lambda e: e["A"] or e["B"], "3 of the 4 rows of A, B"),
      ("(c)", "A ⇔ B ⇔ C", lambda e: iff(iff(e["A"], e["B"]), e["C"]), "4 of the 8 rows of A, B, C (an even number of F)")]
Q2N = [len(models(f, "ABCD")) for _, _, f, _ in Q2]
assert Q2N == [6, 12, 8]                                                     # verify_sources "TUTORIAL 4"
assert len(models(lambda e: iff(e["A"], iff(e["B"], e["C"])), "ABCD")) == 8    # the other bracketing, ⇔ is associative

# ================================================================ 4. Wumpus world
W3 = ["P12", "P22", "P31"]
WN = {"P12": "P<sub>1,2</sub>", "P22": "P<sub>2,2</sub>", "P31": "P<sub>3,1</sub>"}
R_B11 = lambda e: not e["P12"]                 # no breeze in [1,1]  ⇒  no pit in [1,2]  (and none in [2,1])
R_B21 = lambda e: e["P22"] or e["P31"]         # breeze in [2,1]     ⇒  pit in [1,1], [2,2] or [3,1]; [1,1] is safe
WKB = lambda e: R_B11(e) and R_B21(e)
A1 = lambda e: not e["P12"]; A2 = lambda e: not e["P22"]
assert len(models(WKB, W3)) == 3 and entails(WKB, A1, W3) and not entails(WKB, A2, W3)   # verify_sources "LECTURE"
# The full AIMA KB over 7 symbols (R1-R5): still 3 models, now out of 2^7 = 128.
W7 = ["B11", "B21", "P11", "P12", "P21", "P22", "P31"]
FULL = lambda e: (not e["P11"]) and iff(e["B11"], e["P12"] or e["P21"]) and iff(e["B21"], e["P11"] or e["P22"] or e["P31"]) \
    and (not e["B11"]) and e["B21"]
FULLN = len(models(FULL, W7))
assert FULLN == 3 and len(envs(W7)) == 128 and entails(FULL, lambda e: not e["P12"], W7) and not entails(FULL, lambda e: not e["P22"], W7)
# Practice P4: breeze in [1,1], none in [2,1]; with / without "the agent stood in [2,1] and lived" (¬P2,1)
W4 = ["P12", "P21", "P22", "P31"]
P4KB = lambda e: (e["P12"] or e["P21"]) and not (e["P22"] or e["P31"])
P4KB2 = lambda e: P4KB(e) and not e["P21"]
P4N, P4N2 = len(models(P4KB, W4)), len(models(P4KB2, W4))
assert (P4N, P4N2) == (3, 1) and entails(P4KB2, lambda e: e["P12"], W4) and not entails(P4KB, lambda e: e["P12"], W4)

TT_SRC = '''from itertools import product

def tt_entails(kb, query, symbols):
    """KB |= query  iff  the query is true in every model of the KB."""
    for values in product([True, False], repeat=len(symbols)):
        model = dict(zip(symbols, values))
        if kb(model) and not query(model):
            return False          # a model of the KB where the query fails
    return True

# Wumpus: no breeze in [1,1], breeze in [2,1]; pits possible only in [1,2], [2,2], [3,1]
syms = ["P12", "P22", "P31"]
kb = lambda m: (not m["P12"]) and (m["P22"] or m["P31"])
print(tt_entails(kb, lambda m: not m["P12"], syms))   # alpha1: no pit in [1,2]
print(tt_entails(kb, lambda m: not m["P22"], syms))   # alpha2: no pit in [2,2]
'''
_buf = io.StringIO()
with contextlib.redirect_stdout(_buf): exec(TT_SRC, {})
assert _buf.getvalue().split() == ["True", "False"]

# ================================================================ 5. English → propositional (Orion Ch02 table)
p_, q_ = (lambda e: e["P"]), (lambda e: e["Q"])
TRANS = [("P only if Q", "P ⇒ Q", lambda e: imp(e["P"], e["Q"]), "Q ⇒ P", lambda e: imp(e["Q"], e["P"])),
         ("P if Q", "Q ⇒ P", lambda e: imp(e["Q"], e["P"]), "P ⇒ Q", lambda e: imp(e["P"], e["Q"])),
         ("P is necessary for Q", "Q ⇒ P", lambda e: imp(e["Q"], e["P"]), "P ⇒ Q", lambda e: imp(e["P"], e["Q"])),
         ("P is sufficient for Q", "P ⇒ Q", lambda e: imp(e["P"], e["Q"]), "Q ⇒ P", lambda e: imp(e["Q"], e["P"])),
         ("P if and only if Q", "P ⇔ Q", lambda e: iff(e["P"], e["Q"]), "P ⇒ Q", lambda e: imp(e["P"], e["Q"])),
         ("P unless Q", "P ∨ Q  (≡ ¬Q ⇒ P)", lambda e: e["P"] or e["Q"], "Q ⇒ ¬P", lambda e: imp(e["Q"], not e["P"])),
         ("No P without Q", "P ⇒ Q", lambda e: imp(e["P"], e["Q"]), "Q ⇒ P", lambda e: imp(e["Q"], e["P"])),
         ("Neither P nor Q", "¬P ∧ ¬Q", lambda e: not e["P"] and not e["Q"], "¬P ∨ ¬Q", lambda e: not e["P"] or not e["Q"]),
         ("Not both P and Q", "¬(P ∧ Q)", lambda e: not (e["P"] and e["Q"]), "¬P ∧ ¬Q", lambda e: not e["P"] and not e["Q"]),
         ("P, otherwise Q", "¬P ⇒ Q  (≡ P ∨ Q)", lambda e: imp(not e["P"], e["Q"]), "P ⊕ Q (exactly one)", lambda e: e["P"] != e["Q"])]
TRANS_ROWS = []
for eng, right, fr, wrong, fw in TRANS:
    d = first_diff(fr, fw, "PQ"); assert d is not None
    TRANS_ROWS.append((eng, right, wrong, f"{show(d)}: right {tv(fr(d))}, wrong {tv(fw(d))}"))
assert equiv(lambda e: e["P"] or e["Q"], lambda e: imp(not e["Q"], e["P"]), "PQ")
# Orion Q11: ((S∧W)⇒O) ∧ (¬(S∧W)⇒I) vs the usual wrong answer with ¬S∧¬W
Q11 = lambda e: imp(e["S"] and e["W"], e["O"]) and imp(not (e["S"] and e["W"]), e["I"])
Q11W = lambda e: imp(e["S"] and e["W"], e["O"]) and imp(not e["S"] and not e["W"], e["I"])
_d11 = {"S": True, "W": False, "O": True, "I": False}
assert Q11(_d11) != Q11W(_d11) and not equiv(Q11, Q11W, "SWOI")

# ================================================================ 6. equivalence laws
ABG = "abg"
a_, b_, g_ = (lambda e: e["a"]), (lambda e: e["b"]), (lambda e: e["g"])
FIG711 = [("(α ∧ β) ≡ (β ∧ α)", "commutativity of ∧", lambda e: e["a"] and e["b"], lambda e: e["b"] and e["a"]),
          ("(α ∨ β) ≡ (β ∨ α)", "commutativity of ∨", lambda e: e["a"] or e["b"], lambda e: e["b"] or e["a"]),
          ("((α ∧ β) ∧ γ) ≡ (α ∧ (β ∧ γ))", "associativity of ∧", lambda e: (e["a"] and e["b"]) and e["g"], lambda e: e["a"] and (e["b"] and e["g"])),
          ("((α ∨ β) ∨ γ) ≡ (α ∨ (β ∨ γ))", "associativity of ∨", lambda e: (e["a"] or e["b"]) or e["g"], lambda e: e["a"] or (e["b"] or e["g"])),
          ("¬(¬α) ≡ α", "double-negation elimination", lambda e: not (not e["a"]), lambda e: e["a"]),
          ("(α ⇒ β) ≡ (¬β ⇒ ¬α)", "contraposition", lambda e: imp(e["a"], e["b"]), lambda e: imp(not e["b"], not e["a"])),
          ("(α ⇒ β) ≡ (¬α ∨ β)", "implication elimination", lambda e: imp(e["a"], e["b"]), lambda e: (not e["a"]) or e["b"]),
          ("(α ⇔ β) ≡ ((α ⇒ β) ∧ (β ⇒ α))", "biconditional elimination", lambda e: iff(e["a"], e["b"]), lambda e: imp(e["a"], e["b"]) and imp(e["b"], e["a"])),
          ("¬(α ∧ β) ≡ (¬α ∨ ¬β)", "de Morgan", lambda e: not (e["a"] and e["b"]), lambda e: (not e["a"]) or (not e["b"])),
          ("¬(α ∨ β) ≡ (¬α ∧ ¬β)", "de Morgan", lambda e: not (e["a"] or e["b"]), lambda e: (not e["a"]) and (not e["b"])),
          ("(α ∧ (β ∨ γ)) ≡ ((α ∧ β) ∨ (α ∧ γ))", "distributivity of ∧ over ∨", lambda e: e["a"] and (e["b"] or e["g"]), lambda e: (e["a"] and e["b"]) or (e["a"] and e["g"])),
          ("(α ∨ (β ∧ γ)) ≡ ((α ∨ β) ∧ (α ∨ γ))", "distributivity of ∨ over ∧", lambda e: e["a"] or (e["b"] and e["g"]), lambda e: (e["a"] or e["b"]) and (e["a"] or e["g"]))]
assert len(FIG711) == 12 and all(equiv(l, r, ABG) for _, _, l, r in FIG711)
EXTRA = [("α ∨ (α ∧ β) ≡ α   and   α ∧ (α ∨ β) ≡ α", "absorption", lambda e: e["a"] or (e["a"] and e["b"]), a_),
         ("α ∧ α ≡ α   and   α ∨ α ≡ α", "idempotence", lambda e: e["a"] and e["a"], a_),
         ("α ∨ ¬α ≡ True   and   α ∧ ¬α ≡ False", "negation (excluded middle, contradiction)", lambda e: e["a"] or not e["a"], lambda e: True),
         ("α ∧ True ≡ α   and   α ∨ False ≡ α", "identity", lambda e: e["a"] and True, a_),
         ("α ∨ True ≡ True   and   α ∧ False ≡ False", "domination", lambda e: e["a"] or True, lambda e: True),
         ("¬(α ⇒ β) ≡ α ∧ ¬β", "negated implication", lambda e: not imp(e["a"], e["b"]), lambda e: e["a"] and not e["b"]),
         ("(α ⇔ β) ≡ (α ∧ β) ∨ (¬α ∧ ¬β)", "equivalence, second form", lambda e: iff(e["a"], e["b"]), lambda e: (e["a"] and e["b"]) or (not e["a"] and not e["b"])),
         ("(α ∧ β) ⇒ γ ≡ α ⇒ (β ⇒ γ)", "exportation", lambda e: imp(e["a"] and e["b"], e["g"]), lambda e: imp(e["a"], imp(e["b"], e["g"])))]
assert all(equiv(l, r, ABG) for _, _, l, r in EXTRA)
assert equiv(lambda e: e["a"] and (e["a"] or e["b"]), a_, ABG) and equiv(lambda e: e["a"] and not e["a"], lambda e: False, ABG)
FAKE = [("(α ⇒ β) ≡ (β ⇒ α)", "the converse", lambda e: imp(e["a"], e["b"]), lambda e: imp(e["b"], e["a"])),
        ("(α ⇒ β) ≡ (¬α ⇒ ¬β)", "the inverse", lambda e: imp(e["a"], e["b"]), lambda e: imp(not e["a"], not e["b"])),
        ("¬(α ∧ β) ≡ (¬α ∧ ¬β)", "half a de Morgan", lambda e: not (e["a"] and e["b"]), lambda e: (not e["a"]) and (not e["b"])),
        ("¬(α ⇒ β) ≡ (¬α ⇒ ¬β)", "negating each part", lambda e: not imp(e["a"], e["b"]), lambda e: imp(not e["a"], not e["b"]))]
GREEK = {"a": "α", "b": "β", "g": "γ"}
FAKE_ROWS = []
for law, name, l, r in FAKE:
    d = first_diff(l, r, "ab"); assert d is not None
    FAKE_ROWS.append((law, name, f"{show(d, GREEK)}: left {tv(l(d))}, right {tv(r(d))}"))
# Tutorial 4 Q3.1
Q31 = [("p ∨ (p ∧ q) ≡ p", "absorption", lambda e: e["p"] or (e["p"] and e["q"]), lambda e: e["p"]),
       ("¬(p ∨ (¬p ∧ q)) ≡ ¬p ∧ ¬q", "de Morgan, distributivity, negation, identity", lambda e: not (e["p"] or (not e["p"] and e["q"])), lambda e: not e["p"] and not e["q"]),
       ("(p ∧ q) ⇒ r ≡ p ⇒ (q ⇒ r)", "exportation", lambda e: imp(e["p"] and e["q"], e["r"]), lambda e: imp(e["p"], imp(e["q"], e["r"]))),
       ("¬(p ⇒ q) ≡ p ∧ ¬q", "implication elimination, de Morgan, double negation", lambda e: not imp(e["p"], e["q"]), lambda e: e["p"] and not e["q"])]
assert all(equiv(l, r, "pqr") for _, _, l, r in Q31)

# ================================================================ 7. validity: Tutorial 4 Q4 (AIMA Ex 7.10)
Q4 = [("a", "Smoke ⇒ Smoke", lambda e: imp(e["S"], e["S"])),
      ("b", "Smoke ⇒ Fire", lambda e: imp(e["S"], e["F"])),
      ("c", "(Smoke ⇒ Fire) ⇒ (¬Smoke ⇒ ¬Fire)", lambda e: imp(imp(e["S"], e["F"]), imp(not e["S"], not e["F"]))),
      ("d", "Smoke ∨ Fire ∨ ¬Fire", lambda e: e["S"] or e["F"] or not e["F"]),
      ("e", "((Smoke ∧ Heat) ⇒ Fire) ⇔ ((Smoke ⇒ Fire) ∨ (Heat ⇒ Fire))", lambda e: iff(imp(e["S"] and e["H"], e["F"]), imp(e["S"], e["F"]) or imp(e["H"], e["F"]))),
      ("f", "(Smoke ⇒ Fire) ⇒ ((Smoke ∧ Heat) ⇒ Fire)", lambda e: imp(imp(e["S"], e["F"]), imp(e["S"] and e["H"], e["F"]))),
      ("g", "Big ∨ Dumb ∨ (Big ⇒ Dumb)", lambda e: e["B"] or e["D"] or imp(e["B"], e["D"])),
      ("h", "(Big ∧ Dumb) ∨ ¬Dumb", lambda e: (e["B"] and e["D"]) or not e["D"])]
Q4ATOMS = {"a": "S", "b": "SF", "c": "SF", "d": "SF", "e": "SHF", "f": "SHF", "g": "BD", "h": "BD"}
QN = {"S": "Smoke", "F": "Fire", "H": "Heat", "B": "Big", "D": "Dumb"}
Q4V = {k: status(f, Q4ATOMS[k]) for k, _, f in Q4}
assert [k for k, v in Q4V.items() if v == "valid"] == list("adefg") and [k for k, v in Q4V.items() if v == "satisfiable"] == list("bch")
Q4CM = {k: next(e for e in envs(Q4ATOMS[k]) if not f(e)) for k, _, f in Q4 if Q4V[k] != "valid"}
assert Q4CM["b"] == {"S": True, "F": False} and Q4CM["c"] == {"S": False, "F": True} and Q4CM["h"] == {"B": False, "D": True}
# validity / satisfiability / entailment links (deduction theorem, refutation)
assert all(valid(f, Q4ATOMS[k]) == (not satisfiable(lambda e, f=f: not f(e), Q4ATOMS[k])) for k, _, f in Q4)
assert entails(WKB, A1, W3) == valid(lambda e: imp(WKB(e), A1(e)), W3) == (not satisfiable(lambda e: WKB(e) and not A1(e), W3))

# ================================================================ 8. CNF
CNF1 = (lambda e: imp(e["A"], iff(e["W"], e["B"])),
        lambda e: ((not e["A"]) or (not e["W"]) or e["B"]) and ((not e["A"]) or (not e["B"]) or e["W"]))
assert equiv(*CNF1, "AWB")
CNF2 = (lambda e: iff(e["B"], e["P"] or e["Q"]),
        lambda e: ((not e["B"]) or e["P"] or e["Q"]) and ((not e["P"]) or e["B"]) and ((not e["Q"]) or e["B"]))
assert equiv(*CNF2, "BPQ")
P3 = (lambda e: imp(e["P"] or e["Q"], e["R"]), lambda e: ((not e["P"]) or e["R"]) and ((not e["Q"]) or e["R"]))
assert equiv(*P3, "PQR")
P3W = lambda e: (not e["P"]) or (not e["Q"]) or e["R"]          # the usual slip: ¬(P ∨ Q) read as ¬P ∨ ¬Q
_d3 = first_diff(P3[0], P3W, "PQR"); assert _d3 == {"P": True, "Q": False, "R": False}

# ================================================================ practice P1, P2
P1F = lambda e: (e["A"] or e["B"]) and not e["C"]
P1N = len(models(P1F, "ABCD")); assert P1N == 6
P2a = lambda e: imp(imp(e["P"], e["Q"]) and imp(e["Q"], e["R"]), imp(e["P"], e["R"]))
P2b = lambda e: imp(e["P"] or e["Q"], e["P"])
P2c = lambda e: (e["P"] or e["Q"]) and (not e["P"]) and (not e["Q"])
assert (status(P2a, "PQR"), status(P2b, "PQ"), status(P2c, "PQ")) == ("valid", "satisfiable", "unsatisfiable")
_d2 = next(e for e in envs("PQ") if not P2b(e)); assert _d2 == {"P": False, "Q": True}

# ================================================================ FOL: Harry Potter model, quantifiers
HP = M(["harry", "minerva", "gryff", "huff"], Person=["harry", "minerva"], House=["gryff", "huff"],
       BelongsTo=[("harry", "gryff"), ("minerva", "gryff")])
c = {"Harry": "harry", "Minerva": "minerva", "Gryffindor": "gryff", "Hufflepuff": "huff"}
HPS = [("Person(Minerva)", HP.Person(c["Minerva"])), ("House(Gryffindor)", HP.House(c["Gryffindor"])),
       ("¬House(Minerva)", not HP.House(c["Minerva"])), ("BelongsTo(Minerva, Gryffindor)", HP.BelongsTo(c["Minerva"], c["Gryffindor"])),
       ("∀x BelongsTo(x, Gryffindor) ⇒ ¬BelongsTo(x, Hufflepuff)", A(HP, lambda x: imp(HP.BelongsTo(x, "gryff"), not HP.BelongsTo(x, "huff")))),
       ("∃x House(x) ∧ BelongsTo(Minerva, x)", E(HP, lambda x: HP.House(x) and HP.BelongsTo("minerva", x)))]
assert all(v for _, v in HPS)
MIN_OK = lambda m: E(m, lambda x: m.House(x) and m.BelongsTo("minerva", x))
MIN_TYPO = lambda m: E(m, lambda x: m.House(x) and not m.BelongsTo("minerva", x))
ONE = M(["minerva", "gryff"], Person=["minerva"], House=["gryff"], BelongsTo=[("minerva", "gryff")])
assert MIN_TYPO(HP) and MIN_OK(ONE) and not MIN_TYPO(ONE)        # the typo is true in HP only thanks to Hufflepuff

# ∀ goes with ⇒, ∃ goes with ∧: the two classic slips, with the model that exposes them
MIS1 = M(["ann", "rock"], Student=["ann"], Knows=[("ann", "arith")])
k1r = lambda m: A(m, lambda x: imp(m.Student(x), m.Knows(x, "arith")))
k1w = lambda m: A(m, lambda x: m.Student(x) and m.Knows(x, "arith"))
MIS2 = M(["ann", "rock"], Student=["ann"], Knows=[])
k2r = lambda m: E(m, lambda x: m.Student(x) and m.Knows(x, "arith"))
k2w = lambda m: E(m, lambda x: imp(m.Student(x), m.Knows(x, "arith")))
assert (k1r(MIS1), k1w(MIS1), k2r(MIS2), k2w(MIS2)) == (True, False, False, True)
# exercise 3: ∃y∀x vs ∀x∃y
MIS3 = M(["ann", "bob", "ai", "db"], Student=["ann", "bob"], Course=["ai", "db"], Takes=[("ann", "ai"), ("bob", "db")])
k3r = lambda m: E(m, lambda y: m.Course(y) and A(m, lambda x: imp(m.Student(x), m.Takes(x, y))))
k3w = lambda m: A(m, lambda x: imp(m.Student(x), E(m, lambda y: m.Course(y) and m.Takes(x, y))))
assert (k3r(MIS3), k3w(MIS3)) == (False, True)
# exercise 4: Goldbach, checked on the integers 0..100; the slip "∀x∃y∃z (Even(x) ∧ x > 2 ∧ ...)" says every number is even
NUM = list(range(0, 101))
prime = lambda n: n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))
gold = all(imp(x % 2 == 0 and x > 2, any(prime(y) and prime(x - y) for y in NUM if y <= x)) for x in NUM)
gold_w = all(x % 2 == 0 and x > 2 and any(prime(y) and prime(x - y) for y in NUM if y <= x) for x in NUM)
assert gold and not gold_w
# exercise 5
MIS5 = M(["ann", "bob", "ai", "search"], Student=["ann", "bob"], Course=["ai"], Takes=[("ann", "ai")], Covers=[("ai", "search")],
         Knows=[("ann", "search")])
k5r = lambda m: A(m, lambda x: A(m, lambda y: A(m, lambda z: imp(m.Student(x) and m.Takes(x, y) and m.Course(y) and m.Covers(y, z), m.Knows(x, z)))))
k5w = lambda m: A(m, lambda x: A(m, lambda y: A(m, lambda z: m.Student(x) and m.Takes(x, y) and m.Course(y) and m.Covers(y, z) and m.Knows(x, z))))
assert (k5r(MIS5), k5w(MIS5)) == (True, False)

# duality, swapping like quantifiers, and quantifier order (all relations on a 3-element domain)
D3 = ["a", "b", "c"]
PAIRS = [(x, y) for x in D3 for y in D3]
REL = [M(D3, L=[p for i, p in enumerate(PAIRS) if mask >> i & 1]) for mask in range(2 ** 9)]
assert len(REL) == 512
for m in REL:
    assert A(m, lambda x: A(m, lambda y: m.L(x, y))) == A(m, lambda y: A(m, lambda x: m.L(x, y)))
    assert E(m, lambda x: E(m, lambda y: m.L(x, y))) == E(m, lambda y: E(m, lambda x: m.L(x, y)))
    assert A(m, lambda x: m.L(x, x)) == (not E(m, lambda x: not m.L(x, x)))
    assert E(m, lambda x: m.L(x, x)) == (not A(m, lambda x: not m.L(x, x)))
    if E(m, lambda y: A(m, lambda x: m.L(x, y))): assert A(m, lambda x: E(m, lambda y: m.L(x, y)))   # ∃y∀x ⊨ ∀x∃y
ORD = [("∀x ∃y Loves(x, y)", "everyone loves someone", lambda m: A(m, lambda x: E(m, lambda y: m.L(x, y)))),
       ("∃y ∀x Loves(x, y)", "someone is loved by everyone", lambda m: E(m, lambda y: A(m, lambda x: m.L(x, y)))),
       ("∀x ∃y Loves(y, x)", "everyone is loved by someone", lambda m: A(m, lambda x: E(m, lambda y: m.L(y, x)))),
       ("∃y ∀x Loves(y, x)", "someone loves everyone", lambda m: E(m, lambda y: A(m, lambda x: m.L(y, x))))]
for (_, _, f), (_, _, g) in combinations(ORD, 2): assert any(f(m) != g(m) for m in REL)    # pairwise not equivalent
CYC = M(D3, L=[("a", "b"), ("b", "c"), ("c", "a")])          # Alice ♥ Bob ♥ Carol ♥ Alice
STAR = M(D3, L=[("a", "c"), ("b", "c"), ("c", "c")])         # everyone loves Carol
ORDV = [(f(CYC), f(STAR)) for _, _, f in ORD]
assert ORDV == [(True, True), (False, True), (True, False), (False, False)]

# handout: numerical quantities and only / all-but, checked on every subset of a 4-element domain
D4 = ["s", "p", "x", "y"]          # s = socrates, p = plato
HUM = [M(D4, H=list(sub)) for sub in subsets(D4)]
NUMQ = [("no human", "¬∃x human(x)", lambda m: not E(m, lambda x: m.H(x)), lambda n, h: n == 0),
        ("at least one", "∃x human(x)", lambda m: E(m, lambda x: m.H(x)), lambda n, h: n >= 1),
        ("at least two", "∃x ∃y (human(x) ∧ human(y) ∧ x ≠ y)", lambda m: E(m, lambda x: E(m, lambda y: m.H(x) and m.H(y) and x != y)), lambda n, h: n >= 2),
        ("at most one", "∀x ∀y (human(x) ⇒ (human(y) ⇒ x = y))", lambda m: A(m, lambda x: A(m, lambda y: imp(m.H(x), imp(m.H(y), x == y)))), lambda n, h: n <= 1),
        ("exactly one", "∃x ∀y (human(x) ∧ (human(y) ⇒ x = y))", lambda m: E(m, lambda x: A(m, lambda y: m.H(x) and imp(m.H(y), x == y))), lambda n, h: n == 1),
        ("at most two", "∀x ∀y ∀z ((human(x) ∧ human(y) ∧ x ≠ y) ⇒ (human(z) ⇒ z = x ∨ z = y))",
         lambda m: A(m, lambda x: A(m, lambda y: A(m, lambda z: imp(m.H(x) and m.H(y) and x != y, imp(m.H(z), z == x or z == y))))), lambda n, h: n <= 2),
        ("exactly two", "∃x ∃y ∀z (human(x) ∧ human(y) ∧ x ≠ y ∧ (human(z) ⇒ z = x ∨ z = y))",
         lambda m: E(m, lambda x: E(m, lambda y: A(m, lambda z: m.H(x) and m.H(y) and x != y and imp(m.H(z), z == x or z == y)))), lambda n, h: n == 2),
        ("only Socrates", "human(s) ∧ ∀x (x ≠ s ⇒ ¬human(x))", lambda m: m.H("s") and A(m, lambda x: imp(x != "s", not m.H(x))), lambda n, h: h == {"s"}),
        ("all but Socrates", "¬human(s) ∧ ∀x (x ≠ s ⇒ human(x))", lambda m: not m.H("s") and A(m, lambda x: imp(x != "s", m.H(x))), lambda n, h: h == set(D4) - {"s"}),
        ("only Socrates and Plato", "human(s) ∧ human(p) ∧ ∀x (x ≠ s ∧ x ≠ p ⇒ ¬human(x))",
         lambda m: m.H("s") and m.H("p") and A(m, lambda x: imp(x != "s" and x != "p", not m.H(x))), lambda n, h: h == {"s", "p"})]
for _, _, f, want in NUMQ:
    for m in HUM:
        h = {t[0] for t in m.R["H"]}; assert f(m) == want(len(h), h)
assert len(HUM) == 16
# "only B's are A's" ≡ "all A's are B's"; "none but ripe bananas are edible"; "not all" ≡ "some ... not"
D2 = ["u", "v"]
UNARY2 = [M(D2, A=list(a), B=list(b)) for a in subsets(D2) for b in subsets(D2)]
for m in UNARY2:
    assert A(m, lambda x: imp(m.A(x), m.B(x))) == A(m, lambda x: imp(not m.B(x), not m.A(x)))
    assert (not A(m, lambda x: imp(m.A(x), m.B(x)))) == E(m, lambda x: m.A(x) and not m.B(x))
    assert A(m, lambda x: imp(m.A(x), not m.B(x))) == (not E(m, lambda x: m.A(x) and m.B(x)))
# class test Q2(i)(5): ∀x (Student(x) ⇒ ∃y (SciFi(y) ∧ Loves(x, y))) vs the slip ∃y ∀x
CT = M(["ann", "bob", "st", "sw"], Student=["ann", "bob"], SciFi=["st", "sw"], Loves=[("ann", "st"), ("bob", "sw")])
ct_r = lambda m: A(m, lambda x: imp(m.Student(x), E(m, lambda y: m.SciFi(y) and m.Loves(x, y))))
ct_w = lambda m: E(m, lambda y: m.SciFi(y) and A(m, lambda x: imp(m.Student(x), m.Loves(x, y))))
assert (ct_r(CT), ct_w(CT)) == (True, False)
# practice P5: "No wizard trusts every goblin": both forms agree on every model of a 3-element domain
P5r = lambda m: not E(m, lambda x: m.Wz(x) and A(m, lambda y: imp(m.Gb(y), m.T(x, y))))
P5r2 = lambda m: A(m, lambda x: imp(m.Wz(x), E(m, lambda y: m.Gb(y) and not m.T(x, y))))
P5w = lambda m: A(m, lambda x: imp(m.Wz(x), A(m, lambda y: imp(m.Gb(y), not m.T(x, y)))))     # "no wizard trusts any goblin"
_n5, _diff5 = 0, None
for wz in subsets(D3):
    for gb in subsets(D3):
        for r in REL:
            m = M(D3, Wz=list(wz), Gb=list(gb), T=[t for t in r.R["L"]]); _n5 += 1
            assert P5r(m) == P5r2(m)
            if _diff5 is None and P5r(m) != P5w(m): _diff5 = m
assert _n5 == 8 * 8 * 512 and _diff5 is not None
P5X = M(["merlin", "grip", "nag"], Wz=["merlin"], Gb=["grip", "nag"], T=[("merlin", "grip")])
assert (P5r(P5X), P5w(P5X)) == (True, False)
# practice P6: evaluate the four orders in the cycle model (done above as CYC); practice P7: "only Harry is a Seeker"
P7 = lambda m: m.Sk("h") and A(m, lambda x: imp(x != "h", not m.Sk(x)))
P7W = lambda m: m.Sk("h")
D4H = ["h", "r", "g", "d"]
for sub in subsets(D4H):
    m = M(D4H, Sk=list(sub)); assert P7(m) == (sub == {"h"})
assert P7W(M(D4H, Sk=["h", "d"]))

# propositionalisation: a Student / Person / Creative KB with constants Alice and Bob
PROP = ["SA", "SB", "PA", "PB", "CA", "CB"]
PKB = lambda e: e["SA"] and e["SB"] and imp(e["SA"], e["PA"]) and imp(e["SB"], e["PB"]) and imp(e["PA"] and e["SA"], e["CA"]) \
    and imp(e["PB"] and e["SB"], e["CB"])
assert len(envs(PROP)) == 64 and entails(PKB, lambda e: e["CA"] and e["CB"], PROP) and len(models(PKB, PROP)) == 1
ATOMS10 = 3 * 10 + 10 ** 2
assert ATOMS10 == 130 and len(str(2 ** ATOMS10)) == 40

# ================================================================ figures
def agent_fig():
    d = Drawing(W, 120)
    rbox(d, 4, 38, 104, 46, HexColor("#E8F4EA"), GREEN, ["Environment", "(the Wumpus cave)"])
    rbox(d, 196, 22, 120, 78, LIGHT, NAVY, ["Knowledge base", "sentences in a", "formal language", "(background + percepts)"])
    rbox(d, 400, 38, 100, 46, HexColor("#FFF5E0"), AMBER, ["Inference engine", "domain-independent"])
    arrow(d, 108, 72, 196, 72, col=TEAL); d.add(S("TELL(KB, percept)", 152, 78, 8, TEAL, "Body-B"))
    arrow(d, 316, 72, 400, 72, col=PURPLE); d.add(S("ASK(KB, query)", 358, 78, 8, PURPLE, "Body-B"))
    arrow(d, 400, 48, 316, 48, col=PURPLE); d.add(S("answer", 358, 36, 8, PURPLE))
    arrow(d, 196, 34, 108, 46, col=RED); d.add(S("action", 152, 24, 8, RED, "Body-B"))
    d.add(S("TELL adds a sentence; ASK must return only what is entailed (⊨) by the sentences already told.", W / 2, 4, 8, GREY, "Sym"))
    return d

def ell(d, cx, cy, rx, ry, fill, stroke, label, lx=None, ly=None, col=None):
    d.add(Ellipse(cx, cy, rx, ry, fillColor=fill, strokeColor=stroke, strokeWidth=1.3, fillOpacity=0.55))
    d.add(S(label, lx if lx is not None else cx, ly if ly is not None else cy + ry - 13, 8.5, col or stroke, "Sym"))

def entail_fig():
    d = Drawing(W, 150)
    for x0, title, sub, inside in ((0, "KB ⊨ α1  (no pit in [1,2])", "M(KB) ⊆ M(α1): entailed", True),
                                   (W / 2 + 6, "KB ⊭ α2  (no pit in [2,2])", "M(KB) ⊄ M(α2): not entailed", False)):
        cx = x0 + W / 4 - 3
        d.add(Rect(x0, 20, W / 2 - 6, 118, fillColor=colors.white, strokeColor=RULE, strokeWidth=0.8, rx=6, ry=6))
        d.add(S("all 8 models of P1,2, P2,2, P3,1", cx, 126, 7.6, GREY, "Sym"))
        if inside:
            ell(d, cx, 72, 96, 44, HexColor("#D7E7F8"), NAVY, "M(α1): 4 models", ly=100)
            ell(d, cx, 64, 54, 22, PALEG, GREEN, "M(KB): 3 models", ly=60)
        else:
            ell(d, cx - 34, 72, 74, 42, HexColor("#EADCF8"), PURPLE, "M(α2): 4 models", lx=cx - 44, ly=92)
            ell(d, cx + 48, 60, 54, 22, PALEG, GREEN, "M(KB): 3", lx=cx + 70, ly=56)
        d.add(S(title, cx, 8, 8.8, NAVY, "Sym"))
    return d

def wumpus_grid():
    d = Drawing(W, 178)
    s, x0, y0 = 38, 30, 14
    info = {(1, 1): ("OK", "visited", PALEG), (2, 1): ("B", "visited", PALEG), (1, 2): ("?", "pit?", PALEP),
            (2, 2): ("?", "pit?", PALEP), (3, 1): ("?", "pit?", PALEP)}
    for i in range(1, 5):
        for j in range(1, 5):
            t = info.get((i, j)); x, y = x0 + (i - 1) * s, y0 + (j - 1) * s
            d.add(Rect(x, y, s, s, fillColor=t[2] if t else colors.white, strokeColor=GREY, strokeWidth=0.8))
            d.add(S(f"[{i},{j}]", x + s - 3, y + s - 8, 6.2, GREY, anchor="end"))
            if t:
                d.add(S(t[0], x + s / 2, y + s / 2 - 4, 11, RED if t[0] == "?" else GREEN, "Body-B"))
                d.add(S(t[1], x + s / 2, y + 4, 6.4, GREY))
    for i in range(1, 5): d.add(S(str(i), x0 + (i - 0.5) * s, y0 - 10, 7, GREY))
    for j in range(1, 5): d.add(S(str(j), x0 - 8, y0 + (j - 0.5) * s - 2, 7, GREY))
    tx = x0 + 4 * s + 24
    rules = [("R1", "¬P1,1", "no pit in the start square"), ("R2", "B1,1 ⇔ (P1,2 ∨ P2,1)", "a breeze means a pit next door"),
             ("R3", "B2,1 ⇔ (P1,1 ∨ P2,2 ∨ P3,1)", "the same rule for [2,1]"), ("R4", "¬B1,1", "percept in [1,1]: no breeze"),
             ("R5", "B2,1", "percept in [2,1]: breeze")]
    for k, (r, f_, why) in enumerate(rules):
        yy = 135 - k * 15
        d.add(S(r, tx, yy, 8.4, NAVY, "Body-B", "start")); d.add(S(f_, tx + 20, yy, 8.4, colors.black, "Sym", "start"))
        d.add(S(why, tx + 165, yy, 8, GREY, "Body-I", "start"))
    lines = [("What the agent knows", "Body-B", NAVY)] + [("", "Body", colors.black)] * 6 + [
             ("R2 + R4 give ¬P1,2 and ¬P2,1.  R1 + R3 + R5 give P2,2 ∨ P3,1.", "Sym", TEAL),
             ("Only P1,2, P2,2, P3,1 are unknown, so the lecture draws 2³ = 8 models.", "Sym", TEAL)]
    lines = lines[:1] + lines[2:]
    for k, (t, f, col) in enumerate(lines):
        d.add(S(t, tx, 150 - k * 15, 8.4 if k else 9.5, col, f, "start"))
    return d

def cnf_pipeline():
    d = Drawing(W, 66)
    steps = [("1. Remove ⇔", "α ⇔ β  →  (α ⇒ β) ∧ (β ⇒ α)"), ("2. Remove ⇒", "α ⇒ β  →  ¬α ∨ β"),
             ("3. Move ¬ inwards", "de Morgan, ¬¬α → α"), ("4. Distribute ∨ over ∧", "α ∨ (β ∧ γ) → (α ∨ β) ∧ (α ∨ γ)")]
    bw, gap = 114, 15
    for i, (t, sub) in enumerate(steps):
        x = i * (bw + gap)
        d.add(Rect(x, 14, bw, 46, rx=5, ry=5, fillColor=[LIGHT, HexColor("#E6F2F1"), HexColor("#FFF5E0"), PALEP][i],
                   strokeColor=[NAVY, TEAL, AMBER, PINK][i], strokeWidth=1.1))
        d.add(S(t, x + bw / 2, 44, 8.6, [NAVY, TEAL, AMBER, PINK][i], "Sym-B"))
        d.add(S(sub, x + bw / 2, 26, 6.6, colors.black, "Sym"))
        if i < 3: arrow(d, x + bw + 2, 37, x + bw + gap - 1, 37, col=GREY, head=5)
    d.add(S("laws used: biconditional elim. (8), implication elim. (7), de Morgan (9, 10) + double negation (5), distributivity (12)",
            W / 2, 2, 7.4, GREY))
    return d

def fol_model_fig():
    d = Drawing(W, 172)
    objs = {"o1": (190, 124, "boy wizard"), "o2": (190, 56, "professor"), "o3": (316, 124, "red house"), "o4": (316, 56, "yellow house")}
    left = [("Harry", "o1", 124), ("Minerva", "o2", 56)]
    right = [("Gryffindor", "o3", 124), ("Hufflepuff", "o4", 56)]
    d.add(S("constant symbols", 50, 158, 8.4, NAVY, "Body-B")); d.add(S("constant symbols", W - 50, 158, 8.4, NAVY, "Body-B"))
    d.add(Rect(130, 26, 246, 140, rx=10, ry=10, fillColor=HexColor("#FAFBFD"), strokeColor=NAVY, strokeWidth=1))
    d.add(S("domain (the objects)", 253, 154, 8.4, NAVY, "Body-B"))
    for cn, o, y in left:
        d.add(Rect(8, y - 9, 84, 18, rx=4, ry=4, fillColor=LIGHT, strokeColor=NAVY, strokeWidth=0.8))
        d.add(S(cn, 50, y - 3, 8.4, NAVY, "Mono")); arrow(d, 92, y, objs[o][0] - 17, objs[o][1], col=HexColor("#8DA2BB"), w=0.9, head=4)
    for cn, o, y in right:
        d.add(Rect(W - 92, y - 9, 84, 18, rx=4, ry=4, fillColor=LIGHT, strokeColor=NAVY, strokeWidth=0.8))
        d.add(S(cn, W - 50, y - 3, 8.4, NAVY, "Mono")); arrow(d, W - 92, y, objs[o][0] + 17, objs[o][1], col=HexColor("#8DA2BB"), w=0.9, head=4)
    for o, (x, y, lab) in objs.items():
        person = o in ("o1", "o2")
        d.add(Circle(x, y, 15, fillColor=PALEG if person else HexColor("#FFF5E0"), strokeColor=GREEN if person else AMBER, strokeWidth=1.2))
        d.add(S(o, x, y - 3, 8.5, colors.black, "Body-B")); d.add(S(lab, x, y - 25, 7, GREY))
    arrow(d, 207, 124, 299, 124, col=PURPLE); arrow(d, 204, 64, 302, 115, col=PURPLE)
    d.add(S("BelongsTo", 253, 129, 7.6, PURPLE, "Body-B"))
    d.add(S("BelongsTo", 268, 82, 7.6, PURPLE, "Body-B", "start"))
    d.add(S("Interpretation:   Person = {o1, o2}     House = {o3, o4}     BelongsTo = {(o1, o3), (o2, o3)}", W / 2, 8, 8.2, colors.black, "Body"))
    return d

def order_fig():
    d = Drawing(W, 150)
    names = {"a": "Alice", "b": "Bob", "c": "Carol"}
    for x0, m, title in ((0, CYC, "Model 1: Alice → Bob → Carol → Alice"), (W / 2 + 6, STAR, "Model 2: everyone loves Carol")):
        pw = W / 2 - 6
        d.add(Rect(x0, 34, pw, 112, fillColor=colors.white, strokeColor=RULE, strokeWidth=0.8, rx=6, ry=6))
        lx, rx_ = x0 + 50, x0 + pw - 50
        d.add(S("x (lover)", lx, 132, 7.6, GREY, "Body-I")); d.add(S("y (loved)", rx_, 132, 7.6, GREY, "Body-I"))
        ys = {"a": 112, "b": 82, "c": 52}
        for k, nm in names.items():
            for X in (lx, rx_):
                d.add(Circle(X, ys[k], 11, fillColor=LIGHT, strokeColor=NAVY, strokeWidth=1))
                d.add(S(nm[0], X, ys[k] - 3, 8.5, NAVY, "Body-B"))
            d.add(S(nm, lx - 16, ys[k] - 3, 7.2, GREY, anchor="end"))
        for (x, y) in sorted(m.R["L"]):
            arrow(d, lx + 11, ys[x], rx_ - 12, ys[y], col=PINK, w=1.1, head=5)
        d.add(S(title, x0 + pw / 2, 22, 8.4, NAVY, "Body-B"))
        vals = [f(m) for _, _, f in ORD]
        d.add(S(f"∀x∃y {tv(vals[0])}    ∃y∀x {tv(vals[1])}    ∀x∃y L(y,x) {tv(vals[2])}    ∃y∀x L(y,x) {tv(vals[3])}",
                x0 + pw / 2, 8, 7.8, colors.black, "Sym"))
    return d

def venn_only():
    d = Drawing(W, 116)
    cx = 150
    d.add(Ellipse(cx, 58, 118, 50, fillColor=HexColor("#EADCF8"), strokeColor=PURPLE, strokeWidth=1.2))
    d.add(Ellipse(cx + 34, 52, 46, 24, fillColor=HexColor("#F8D7D3"), strokeColor=RED, strokeWidth=1.2))
    d.add(S("bad people (B)", cx - 62, 82, 8.5, PURPLE, "Body-B")); d.add(S("ax-murderers (A)", cx + 34, 49, 8, RED, "Body-B"))
    tx = 300
    for k, (t, f, col) in enumerate([("\"Only bad people are ax-murderers\"", "Body-B", NAVY),
                                     ("= every ax-murderer is a bad person", "Body", colors.black),
                                     ("∀x (A(x) ⇒ B(x))", "Sym-B", TEAL),
                                     ("The word after \"only\" is the outer circle", "Body", colors.black),
                                     ("(the consequent); the subject is the inner one.", "Body", colors.black),
                                     ("Wrong: ∀x (B(x) ⇒ A(x)), every bad person kills.", "Sym", RED)]):
        d.add(S(t, tx, 96 - k * 15, 8.6, col, f, "start"))
    return d

def timeline():
    d = Drawing(W, 130)
    y0, xa, xb, ya, yb = 66, 14, W - 10, 1840, 1990
    X = lambda yr: xa + (yr - ya) * (xb - xa) / (yb - ya)
    d.add(Line(xa, y0, xb, y0, strokeColor=NAVY, strokeWidth=2))
    EV = [(1847, "Boole, De Morgan", "algebra of logic", 1), (1879, "Frege", "first-order logic", -1),
          (1930, "Gödel", "FOL complete", 1), (1936, "Church, Turing", "FOL undecidable", -1),
          (1956, "Logic Theorist", "38 of 52 theorems", 2), (1962, "DPLL", "SAT search", -2),
          (1965, "Robinson", "resolution", 1), (1972, "Prolog", "logic programming", -1)]
    for yr, a, b, lvl in EV:
        x = X(yr); yy = y0 + (16 if lvl > 0 else -16) * abs(lvl) + (10 if lvl > 0 else -10)
        d.add(Line(x, y0, x, yy - (4 if lvl > 0 else -8), strokeColor=RULE, strokeWidth=0.8))
        d.add(Circle(x, y0, 3, fillColor=PINK, strokeColor=PINK))
        anc, dx = {1956: ("end", 3), 1962: ("end", 3), 1965: ("start", -3), 1972: ("start", -3)}.get(yr, ("middle", 0))
        d.add(S(f"{yr}  {a}", x + dx, yy + 3, 7.4, NAVY, "Body-B", anc)); d.add(S(b, x + dx, yy - 6, 6.8, GREY, anchor=anc))
    return d

# ================================================================ document
doc = make_doc(OUT, "Week 7  ·  Logical representation", "Week 7: Propositional and First-Order Logic (representation) - Revision notes",
               "ICT 2210Y(3) revision notes: propositional logic, truth tables, equivalence, CNF, first-order logic, quantifiers, translation")
S_ = []
S_ += [Cover("ICT 2210Y(3)  ·  SEMESTER 1  ·  WEEK 7", "Propositional and", "First-Order Logic",
             "Representing knowledge: truth tables, laws, CNF, quantifiers and translation",
             "Sources: AI_logic and AI_logic_II_m (B Durgahee), FOL handout, Orion Ch01-02, Tutorials 4-5, AIMA Ch 7-8"),
       Spacer(1, 10)]
S_.append(P("<b>Learning outcomes for this week</b> (from the module catalogue and the lecture decks):", BODY))
S_ += bullets([f"{BOX} <b>Translate an English sentence into propositional logic</b>, with a key, and check it with a truth table.",
               f"{BOX} <b>Translate an English sentence into predicate (first-order) logic</b>: terms, predicates, ∀ and ∃, quantifier order.",
               f"{BOX} <b>Use the vocabulary</b>: model, KB, entailment, valid, satisfiable, literal, clause, Horn clause, CNF.",
               f"{BOX} <b>Encode a natural-language problem as a logical representation</b> (the reasoning half, inference and resolution, is week 8)."])
S_.append(Spacer(1, 4))
S_.append(P("<b>How the boxes work</b>", H3))
S_ += [legend_table(), Spacer(1, 8)]
TOC = [("1", "Logical agents: KB, TELL and ASK, models, entailment"), ("2", "Propositional syntax and the vocabulary"),
       ("3", "Truth tables: building them, counting models (Tutorial 4 Q2)"), ("4", "The Wumpus world: entailment by enumeration"),
       ("5", "English → propositional logic (Orion Ch02, Tutorial 4 Q1)"), ("6", "Equivalence laws (AIMA Fig 7.11 + Orion, Tutorial 4 Q3)"),
       ("7", "Validity and satisfiability (Tutorial 4 Q4)"), ("8", "Conjunctive normal form"),
       ("9", "Why first-order logic"), ("10", "FOL syntax: terms, predicates, sentences"),
       ("11", "Quantifiers: ∀ with ⇒, ∃ with ∧, duality, order"), ("12", "The translation handout: cues, only, any, numbers"),
       ("13", "The lecture's five translation exercises, answered"), ("14", "FOL models and propositionalisation"),
       ("15", "Past paper and Tutorial 5 translations"), ("16", "Background: where logic in AI comes from"),
       ("17", "Exam technique"), ("18", "Revision questions"), ("19", "Practice problems (answers after)"), ("20", "One-page summary")]
S_.append(P("<b>Contents</b>", H3))
_h = (len(TOC) + 1) // 2
_toc = Table([[toc_table2(TOC[:_h]), toc_table2(TOC[_h:])]], colWidths=[W / 2, W / 2])
_toc.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
S_ += [_toc, Spacer(1, 6)]
S_.append(box("warn", "Week numbers", "The lecturer's decks are titled \"Week 6: Propositional Logic and Logic Agents\" and \"Week 7: First Order Logic\". "
              "The module catalogue puts logic in weeks 7 and 8, so these notes follow the catalogue: <b>this week is representation</b>, "
              "next week (8) is reasoning (model checking, inference rules, resolution, chaining, unification)."))

# ---------------------------------------------------------------- 1
S_ += section(1, "Logical agents and the knowledge base", "AI_logic slides  ·  AIMA 7.1, 7.3")
S_.append(P("A <b>knowledge-based agent</b> keeps what it knows as <b>sentences</b> in a formal language, in a <b>knowledge base</b> (KB). "
            "The KB holds background rules, observations (percepts) and facts already worked out. The lecturer's example is Sudoku: "
            "the rules of the game, the given digits, and every digit you have deduced so far."))
S_.append(fig(agent_fig(), "Figure 1. The TELL / ASK loop (AIMA 7.1). The inference engine is the same for every domain; only the KB changes."))
S_.append(box("def", "Model, satisfies, entailment", [
    "A <b>model</b> (a \"possible world\") fixes the truth value of every symbol. With n symbols there are 2<super>n</super> models.",
    "A model <b>satisfies</b> a sentence α if α is true in it. M(α) is the set of all models of α.",
    "<b>Entailment</b>: KB ⊨ α (\"KB entails α\") means α is true in <b>every</b> model of KB, i.e. M(KB) ⊆ M(α). "
    "The more a sentence says, the fewer models it has.",
    "<b>Equivalence</b>: α ≡ β when they have exactly the same models (α ⊨ β and β ⊨ α)."]))
S_.append(box("deeper", "Go deeper: the logic behind it  ·  ⊨ is about truth, ⊢ is about proof", [
    "KB ⊨ α is a <b>semantic</b> fact: check every model. KB ⊢<sub>i</sub> α is a <b>syntactic</b> fact: procedure i can "
    "<i>derive</i> α by applying rules to the symbols, without looking at models.",
    "An inference procedure is <b>sound</b> if it derives only entailed sentences (⊢ implies ⊨): it never invents facts. "
    "It is <b>complete</b> if it can derive every entailed sentence (⊨ implies ⊢): nothing true is out of reach.",
    "Truth-table enumeration (section 4) is sound and complete for propositional logic but costs 2<super>n</super>. "
    "Week 8's resolution is also sound and complete, and usually much faster. Gödel (1930) showed first-order logic has a sound and "
    "complete proof system; Church and Turing (1936) showed no procedure can always decide entailment in it."]))

# ---------------------------------------------------------------- 2
S_ += section(2, "Propositional syntax and the vocabulary", "AI_logic slides  ·  Orion Ch02")
S_.append(P("A <b>proposition symbol</b> (an atom) stands for one whole statement that is true or false, such as P<sub>1,2</sub> "
            "\"there is a pit in [1,2]\". Sentences are built from atoms with five connectives. The lecture writes → and ↔; AIMA writes ⇒ and ⇔. "
            "They mean the same thing."))
S_.append(KeepTogether([tt_flow("PQ", CONN, cw=[50] * 2 + [(W - 100) / 5] * 5),
                        P("Table 1. The connectives, computed. P ⇒ Q is false in exactly one row: P = T and Q = F.", CAP)]))
S_.append(box("tip", "Reading ⇒ correctly", [
    "Think of P ⇒ Q as a <b>promise</b>: \"if P then Q\". The promise is broken only when P happens and Q does not. "
    "When P is false the promise is not tested, so it counts as kept (true). This is why α ⇒ β ≡ ¬α ∨ β."]))
VOC = [["Term", "Meaning", "Example"],
       ["literal", "an atom or a negated atom", "P, ¬Q"],
       ["clause", "a disjunction (∨) of literals", "¬A ∨ ¬W ∨ B"],
       ["definite clause", "a clause with <b>exactly one</b> positive literal", "¬P ∨ ¬Q ∨ R  ≡  (P ∧ Q) ⇒ R"],
       ["Horn clause", "a clause with <b>at most one</b> positive literal", "¬P ∨ ¬Q  (a goal clause), or any definite clause"],
       ["CNF", "a conjunction (∧) of clauses", "(¬A ∨ ¬W ∨ B) ∧ (¬A ∨ ¬B ∨ W)"],
       ["satisfiable", "true in <b>at least one</b> model", "A ∨ B"],
       ["valid (tautology)", "true in <b>every</b> model", "A ∨ ¬A"],
       ["unsatisfiable", "true in <b>no</b> model (a contradiction)", "A ∧ ¬A"],
       ["sentence / query", "a formula; a query is the sentence we ASK about", "¬P<sub>1,2</sub>"]]
S_.append(KeepTogether([table(VOC, [86, 190, W - 276]), P("Table 2. The lecture's vocabulary.", CAP)]))
S_.append(box("deeper", "Go deeper: the logic behind it  ·  three facts that tie the vocabulary together", [
    "1. α is valid ⇔ ¬α is unsatisfiable.  2. α ⊨ β ⇔ (α ⇒ β) is valid (the <b>deduction theorem</b>).  "
    "3. α ⊨ β ⇔ (α ∧ ¬β) is unsatisfiable (<b>proof by contradiction</b>, the basis of week 8's resolution).",
    "This file checks all three on the Wumpus KB and on all eight Tutorial 4 Q4 sentences. So one tool, a satisfiability test, "
    "answers every question: validity, entailment and equivalence. That is why SAT solvers matter so much in AI."]))

# ---------------------------------------------------------------- 3
S_ += section(3, "Truth tables and model counting", "AI_logic slides  ·  Tutorial 4 Q2")
S_.append(P("Rules from the lecture: <b>number of rows = 2<super>n</super></b> for n symbols (the extracted slide text shows \"2n\"; it is 2 to the power n), "
            "and <b>number of columns = symbols + operators</b>. List the rows in a fixed order (T before F, the last column alternating fastest) so you never miss one."))
S_.append(KeepTogether([tt_flow("pqr", [("p ∧ q", lambda e: e["p"] and e["q"]), ("(p ∧ q) ∨ r", PQR)], hl=PQR, cw=[W / 5] * 5),
                        P("Table 3. (p ∧ q) ∨ r: 3 symbols → 2³ = 8 rows; 3 symbols + 2 operators = 5 columns. "
                          "It is true in 5 rows (shaded), so it is satisfiable but not valid.", CAP)]))
S_.append(P("<b>Tutorial 4 Q2: how many models over the four symbols A, B, C, D?</b> Count models over the symbols that appear, then "
            "<b>double for every symbol that does not appear</b> (it can be T or F freely).", BODY))
S_.append(table([["", "Sentence", "Count over the symbols it uses", "× free symbols", "Models"]] +
                [[k, s, why, "×2 (D)" if k != "(b)" else "×4 (C, D)", f"<b>{n}</b>"] for (k, s, _, why), n in zip(Q2, Q2N)],
                [24, 104, 236, 70, W - 434]))
S_.append(Spacer(1, 6))
S_.append(box("exam", "How a model-count question is marked", [
    "State the symbol set (here A-D, so 16 models in total), show the count over the symbols used, and the doubling. "
    "For (c), say that ⇔ is associative, so A ⇔ (B ⇔ C) and (A ⇔ B) ⇔ C both give 8: this file checks both bracketings."]))

# ---------------------------------------------------------------- 4
S_ += section(4, "The Wumpus world: entailment by enumeration", "AI_logic slides  ·  AIMA 7.2-7.4")
S_.append(P("A 4×4 cave. A <b>breeze</b> (B) is felt next to a pit (P); a <b>stench</b> (S) next to the Wumpus (W). Symbols are indexed by "
            "square: B<sub>2,1</sub> is \"breeze in [2,1]\". The agent has felt nothing in [1,1], moved right, and felt a breeze in [2,1]."))
S_.append(fig(wumpus_grid(), "Figure 2. The situation on the slides, and the five sentences of the KB (AIMA's R1-R5)."))
S_.append(P("The slides draw the possible models as small pictures. Here is the same thing as a truth table, the gap the slides leave. "
            "Columns: the two facts the KB boils down to, the KB itself, and the two queries."))
S_.append(KeepTogether([tt_flow(W3, [("¬P1,2  (from ¬B1,1)", R_B11), ("P2,2 ∨ P3,1  (from B2,1)", R_B21), ("KB", WKB),
                                     ("α1 = ¬P1,2", A1), ("α2 = ¬P2,2", A2)], names=WN, hl=WKB, cw=[50] * 3 + [(W - 150) / 5] * 5),
                        P("Table 4. Shaded rows are the models of the KB (3 of 8). α1 is T in all three, so <b>KB ⊨ α1</b>. "
                          "α2 is F in the rows where P2,2 = T, so <b>KB ⊭ α2</b>: there may be a pit in [2,2].", CAP)]))
S_.append(fig(entail_fig(), "Figure 3. The lecture's picture in set form. Entailment is containment of model sets."))
S_.append(box("beyond", "AIMA 7.4: the full KB", [
    f"With all seven symbols of R1-R5 (B1,1, B2,1, P1,1, P1,2, P2,1, P2,2, P3,1) there are 2<super>7</super> = 128 rows, and the KB is "
    f"still true in exactly <b>{FULLN}</b> of them. The same 3 pit layouts; the extra symbols are forced. Both entailment answers are unchanged "
    "(checked in this file). AIMA's TT-ENTAILS does exactly this enumeration, recursively."]))
S_.append(KeepTogether([P("<b>The enumeration in Python.</b> This listing is run when the notes are built; it prints True then False. Lab 6 (week 8) "
                          "builds the same KB with Symbol, And, Or, Not and Implication objects.", BODY), code_block(TT_SRC.rstrip())]))
S_.append(Spacer(1, 6))

# ---------------------------------------------------------------- 5
S_ += section(5, "English → propositional logic", "Orion Ch02  ·  Tutorial 4 Q1")
S_ += bullets(["<b>Write the key first</b>, with capital letters: \"R: it is raining\". Marks are given for the key.",
               "An atom is <b>one whole statement with no connective inside</b>, and it is always positive: write ¬R, never \"R: it is not raining\".",
               "<b>Necessary goes on the right, sufficient on the left</b>: \"P only if Q\" makes Q necessary, so P ⇒ Q.",
               "Bracket compound conditions once and reuse them; read your formula back as English."])
S_.append(KeepTogether([table([["English", "Right", "Usual wrong answer", "A row that exposes it (computed)"]] + [list(r) for r in TRANS_ROWS],
                              [110, 108, 104, W - 322]),
                        P("Table 5. Orion's translation table, with the slip and the assignment where slip and answer disagree.", CAP)]))
S_.append(box("lect", "Tutorial 4 Q1 (Keanu Reeves, Kirsten Dunst, Spider-Man 2): model answers", [
    "<b>(i) \"starred together\"</b>: one atom T. \"Together\" is a relation between them; K ∧ D (\"Keanu starred\" ∧ \"Kirsten starred\") "
    "loses it, since both could star in different films. Mention both, prefer T.",
    "<b>(ii)</b> H ⇒ (¬S ∧ ¬A) with H: Keanu is Kirsten's husband, S: Kirsten is single, A: Keanu is an actress.",
    "<b>(iii)</b> ¬(K ∨ D) ≡ ¬K ∧ ¬D with K, D: Spider-Man 2 starred Keanu / Kirsten (neither ... nor).",
    "<b>(iv)</b> W ⇒ (¬C ∧ ¬M) with W: Keanu is a woman, C: Keanu is an actor, M: Keanu is married to Kirsten.",
    "Trap: \"actress\" in (ii) and \"actor\" in (iv) are <b>different statements</b>, so they need different letters (A and C)."]))
S_.append(box("tip", "Orion Q11: check a translation by finding one row", [
    "\"If S and W then O, otherwise I\" is ((S ∧ W) ⇒ O) ∧ (¬(S ∧ W) ⇒ I). The usual wrong answer writes ¬S ∧ ¬W for \"otherwise\". "
    "They differ at S = T, W = F, O = T, I = F: the right answer is F (otherwise case, I false) but the slip is T. One row is a full proof "
    "that two formulas are not equivalent."]))

# ---------------------------------------------------------------- 6
S_ += section(6, "Equivalence laws", "AIMA Fig 7.11  ·  Orion Ch02  ·  Tutorial 4 Q3")
S_.append(P("Two sentences are <b>equivalent</b> (≡) when they agree in every model. These are the laws you name, one per line, in a rewrite. "
            "All 12 of AIMA's laws were checked by truth table over α, β, γ."))
S_.append(KeepTogether([table([["#", "Law (AIMA Figure 7.11)", "Name"]] + [[str(i), l, n] for i, (l, n, _, _) in enumerate(FIG711, 1)],
                              [20, 300, W - 320]),
                        P("Table 6. The 12 standard equivalences (AIMA Fig 7.11), all valid.", CAP)]))
S_.append(KeepTogether([table([["Orion's extra laws", "Name"]] + [[l, n] for l, n, _, _ in EXTRA], [320, W - 320], head_color=TEAL),
                        P("Table 7. Laws Orion lists that Fig 7.11 does not (all checked).", CAP)]))
S_.append(KeepTogether([table([["Not a law", "What it is", "Countermodel (computed)"]] + [list(r) for r in FAKE_ROWS], [150, 110, W - 260], head_color=RED),
                        P("Table 8. Four tempting \"laws\" that are false. One row each is enough to refute them.", CAP)]))
S_.append(table([["Tutorial 4 Q3.1: show by truth table", "Laws that also prove it", "Verdict"]] +
                [[l, n, f"{TICK} equivalent"] for l, n, _, _ in Q31], [190, 230, W - 420], head_color=TEAL))
S_.append(Spacer(1, 6))
S_.append(box("warn", "Tutorial 4 Q3.1(4) has an unbalanced bracket", "The sheet prints \"¬(p → q) ≡ p ∧ (¬(q)\". It means "
              "<b>¬(p ⇒ q) ≡ p ∧ ¬q</b> (negated implication). Tutorial 4 Q4 also points to \"the equivalence rules uploaded on the module "
              "classroom\": that is Fig 7.11 above."))
S_.append(box("exam", "A rewrite, set out for full marks: ¬(p ∨ (¬p ∧ q)) ≡ ¬p ∧ ¬q", [
    "¬(p ∨ (¬p ∧ q))<br/>≡ ¬p ∧ ¬(¬p ∧ q)   <i>de Morgan</i><br/>≡ ¬p ∧ (¬¬p ∨ ¬q)   <i>de Morgan</i><br/>≡ ¬p ∧ (p ∨ ¬q)   <i>double negation</i><br/>"
    "≡ (¬p ∧ p) ∨ (¬p ∧ ¬q)   <i>distributivity</i><br/>≡ False ∨ (¬p ∧ ¬q)   <i>negation (contradiction)</i><br/>≡ ¬p ∧ ¬q   <i>identity</i>"]))

# ---------------------------------------------------------------- 7
S_ += section(7, "Validity and satisfiability", "Tutorial 4 Q4  ·  AIMA Ex 7.10")
S_.append(P("For each sentence: <b>valid</b> (true in every model), <b>unsatisfiable</b> (true in none) or <b>neither</b> (satisfiable but not valid). "
            "To show \"not valid\", give one falsifying row; to show \"satisfiable\", give one satisfying row."))
Q4ROWS = [["", "Sentence", "Verdict", "Falsifying row / reason"]]
Q4WHY = {"a": "any sentence implies itself", "d": "contains Fire ∨ ¬Fire", "e": "(S ∧ H) ⇒ F ≡ ¬S ∨ ¬H ∨ F ≡ (S ⇒ F) ∨ (H ⇒ F)",
         "f": "adding a condition (Heat) cannot break an implication", "g": "Big ∨ Dumb ∨ ¬Big ∨ Dumb contains Big ∨ ¬Big"}
for k, s, f in Q4:
    v = Q4V[k]
    Q4ROWS.append([f"<b>{k}</b>", s, (f"{TICK} valid" if v == "valid" else "neither"),
                   Q4WHY[k] if v == "valid" else "false at " + show(Q4CM[k], QN) + {"c": " (the inverse fallacy)", "b": "", "h": ""}[k]])
S_.append(KeepTogether([table(Q4ROWS, [16, 200, 52, W - 268]),
                        P("Table 9. Tutorial 4 Q4, computed. Valid: a, d, e, f, g. Neither: b, c, h. None is unsatisfiable.", CAP)]))

# ---------------------------------------------------------------- 8
S_ += section(8, "Conjunctive normal form (CNF)", "AI_logic slides  ·  AIMA 7.5.2")
S_.append(P("<b>CNF</b> is a conjunction of clauses, each clause a disjunction of literals. Every sentence has an equivalent CNF, found in four steps. "
            "Resolution (week 8) works only on CNF, which is why it is taught here."))
S_.append(fig(cnf_pipeline(), "Figure 4. The four CNF steps and the Fig 7.11 laws each one uses."))
S_.append(box("lect", "The lecture's example: A ⇒ (W ⇔ B)", [
    "A ⇒ (W ⇔ B)<br/>≡ A ⇒ ((W ⇒ B) ∧ (B ⇒ W))   <i>1. biconditional elimination</i><br/>"
    "≡ ¬A ∨ ((¬W ∨ B) ∧ (¬B ∨ W))   <i>2. implication elimination (three times)</i><br/>"
    "(3. no ¬ to move inwards)<br/>≡ (¬A ∨ ¬W ∨ B) ∧ (¬A ∨ ¬B ∨ W)   <i>4. distribute ∨ over ∧</i>",
    "Checked: both sides agree under all 8 assignments of A, W, B."]))
S_.append(box("beyond", "AIMA's example: B1,1 ⇔ (P1,2 ∨ P2,1)", [
    "(B1,1 ⇒ (P1,2 ∨ P2,1)) ∧ ((P1,2 ∨ P2,1) ⇒ B1,1)  →  (¬B1,1 ∨ P1,2 ∨ P2,1) ∧ (¬(P1,2 ∨ P2,1) ∨ B1,1)  "
    "→  (¬B1,1 ∨ P1,2 ∨ P2,1) ∧ ((¬P1,2 ∧ ¬P2,1) ∨ B1,1)  →  <b>(¬B1,1 ∨ P1,2 ∨ P2,1) ∧ (¬P1,2 ∨ B1,1) ∧ (¬P2,1 ∨ B1,1)</b>. "
    "Step 3 (de Morgan) is needed here. Checked equivalent."]))
S_.append(box("deeper", "Go deeper: the logic behind it  ·  why CNF, and its price", [
    "A CNF is false as soon as one clause is false, so a solver can reason clause by clause: this is what resolution and DPLL exploit. "
    "The price: distributing ∨ over ∧ can make the formula <b>exponentially</b> longer, e.g. (A1 ∧ B1) ∨ ... ∨ (An ∧ Bn) has 2<super>n</super> clauses. "
    "Real SAT solvers use the Tseitin transformation instead: new helper symbols give an <i>equisatisfiable</i> CNF of linear size."]))

# ---------------------------------------------------------------- 9
S_ += section(9, "Why first-order logic", "AI_logic_II_m slides  ·  AIMA 8.1")
S_.append(P("Propositional logic has no <b>objects</b> and no <b>variables</b>, so it cannot say anything general. In the Wumpus world you need one "
            "breeze rule <b>per square</b>: 16 sentences like R2 and R3. The lecture's examples:"))
S_ += bullets(["\"Painting a block green makes it green\": one sentence per block in propositional logic, one sentence in FOL.",
               "\"Sterilising a jar kills all the bacteria in it\": the number of bacteria is unknown, so propositional logic cannot even list them.",
               "In FOL: ∀s Breezy(s) ⇔ ∃r (Adjacent(r, s) ∧ Pit(r)) replaces all the B<sub>i,j</sub> rules at once."])
S_.append(table([["", "Propositional logic", "First-order (predicate) logic"],
                 ["The world contains", "facts (true / false)", "objects, relations between them, functions"],
                 ["A model maps", "each symbol to T or F", "constants to objects, predicates to sets of tuples"],
                 ["Generalise?", "no: one sentence per case", "yes: ∀ and ∃ over objects"],
                 ["Entailment", "decidable (2<super>n</super> rows at worst)", "semi-decidable: a yes can always be found, a no may never come"]],
                [100, 170, W - 270]))
S_.append(Spacer(1, 6))

# ---------------------------------------------------------------- 10
S_ += section(10, "FOL syntax: terms, predicates, sentences", "AI_logic_II_m slides")
S_.append(table([["Piece", "What it denotes", "Examples"],
                 ["constant", "one object", "Harry, Minerva, Gryffindor, Fred, Japan"],
                 ["variable", "any object (lower case)", "x, y, z"],
                 ["function", "an object, computed from objects (a term, not true/false)", "MotherOf(John), LeftLeg(Harry)"],
                 ["term", "a constant, a variable, or a function applied to terms", "Minerva, x, MotherOf(MotherOf(x))"],
                 ["predicate", "a property or relation: true or false", "Person(x), BelongsTo(x, y)"],
                 ["atomic sentence", "a predicate applied to terms, or t1 = t2", "BelongsTo(Minerva, Gryffindor)"],
                 ["complex sentence", "atomic sentences with ¬ ∧ ∨ ⇒ ⇔, ∀v φ, ∃v φ", "∀x BelongsTo(x, Gryffindor) ⇒ ¬BelongsTo(x, Hufflepuff)"]],
                [86, 210, W - 296]))
S_.append(Spacer(1, 6))
S_.append(box("tip", "Function or predicate?", "Ask: <b>is the answer an object or a truth value?</b> \"Harry's mother\" is an object, so MotherOf(Harry) "
              "is a term and can go <i>inside</i> a predicate: Witch(MotherOf(Harry)). \"Harry is a Seeker\" is true or false, so Seeker(Harry) is a "
              "sentence and can never go inside another predicate."))
S_.append(P("<b>The lecture's Harry Potter sentences</b>, evaluated in the model of Figure 7 (section 14):", BODY))
S_.append(table([["Sentence", "Reading", "Value"]] +
                [[s, r, f"{TICK} {tv(v)}"] for (s, v), r in zip(HPS, ["Minerva is a person", "Gryffindor is a house", "Minerva is not a house",
                                                                      "Minerva belongs to Gryffindor", "nobody is in both houses",
                                                                      "Minerva belongs to some house"])],
                [228, 200, W - 428]))
S_.append(Spacer(1, 6))
S_.append(box("warn", "AI_logic_II_m: a ¬ that should not be there", [
    "The slide writes ∃x. House(x) ∧ ¬BelongsTo(Minerva, x) and reads it as \"Minerva belongs to a house\". The ¬ is a typo: the correct formula "
    "is <b>∃x. House(x) ∧ BelongsTo(Minerva, x)</b>. With the ¬ it says \"there is a house Minerva does not belong to\".",
    "Checked: in a model with only Gryffindor (Minerva in it) the correct formula is T and the slide's version is F. In the four-object model it "
    "is T only because Hufflepuff exists, which is a different fact."]))

# ---------------------------------------------------------------- 11
S_ += section(11, "Quantifiers", "AI_logic_II_m slides  ·  FOL handout")
S_.append(P("On a finite domain {A, B, ...}, <b>∀x P(x)</b> behaves like P(A) ∧ P(B) ∧ ... and <b>∃x P(x)</b> like P(A) ∨ P(B) ∨ .... "
            "That is the key to the two patterns below."))
S_.append(box("def", "The two patterns (the handout's first rule)", [
    "<b>∀ goes with ⇒</b>: \"every student knows arithmetic\" is ∀x (Student(x) ⇒ Knows(x, Arithmetic)). The ⇒ restricts the claim to students.",
    "<b>∃ goes with ∧</b>: \"some student knows arithmetic\" is ∃x (Student(x) ∧ Knows(x, Arithmetic)). The ∧ makes the witness a student."]))
S_.append(KeepTogether([table([["Slip", "What it really says", "A model that exposes it (computed)"],
                 ["∀x (Student(x) ∧ Knows(x, Arith))", "<b>everything</b> is a student who knows arithmetic",
                  f"Ann (student, knows it) and a rock. Right: {tv(k1r(MIS1))}. Slip: {tv(k1w(MIS1))} (the rock is not a student)."],
                 ["∃x (Student(x) ⇒ Knows(x, Arith))", "true as soon as <b>any non-student</b> exists",
                  f"Ann (student, does not know it) and a rock. Right: {tv(k2r(MIS2))}. Slip: {tv(k2w(MIS2))} (the rock makes ⇒ true)."]],
                [150, 150, W - 300], head_color=RED),
                P("Table 10. The two classic quantifier slips, checked by a finite-model checker.", CAP)]))
S_.append(box("def", "Properties of the quantifiers (slides)", [
    "<b>Like quantifiers commute</b>: ∀x ∀y ≡ ∀y ∀x and ∃x ∃y ≡ ∃y ∃x.",
    "<b>Mixed quantifiers do not</b>: ∃x ∀y Loves(x, y) (\"someone loves everyone\") ≢ ∀y ∃x Loves(x, y) (\"everyone is loved by someone\").",
    "<b>Duality</b> (de Morgan for quantifiers): ∀x Likes(x, IceCream) ≡ ¬∃x ¬Likes(x, IceCream), and ∃x Likes(x, Broccoli) ≡ ¬∀x ¬Likes(x, Broccoli). "
    "Push ¬ through a quantifier and it flips: ¬∀ ≡ ∃¬ and ¬∃ ≡ ∀¬.",
    "All four checked on all 512 binary relations over a 3-object domain."]))
S_.append(P("<b>Quantifier order.</b> The handout's rule: the first quantifier is about the <b>subject</b>, the later ones about the objects. "
            "Read left to right: in ∀x ∃y, y is chosen <i>after</i> x, so it may depend on x; in ∃y ∀x, one y must serve every x."))
S_.append(KeepTogether([order_fig(), P("Figure 5. Two models over Alice, Bob, Carol. In Model 1 everyone loves someone (∀x∃y T) but nobody is loved by all (∃y∀x F).", CAP),
                        table([["Formula", "Reading", "Model 1", "Model 2"]] +
                [[f, r, tv(v1), tv(v2)] for (f, r, _), (v1, v2) in zip(ORD, ORDV)], [120, 190, (W - 310) / 2, (W - 310) / 2])]))
S_.append(Spacer(1, 6))
S_.append(box("deeper", "Go deeper: the logic behind it  ·  one direction does hold", [
    "∃y ∀x Loves(x, y) <b>entails</b> ∀x ∃y Loves(x, y): if Carol is loved by everyone, then everyone loves someone (Carol). "
    "The converse fails (Model 1). Checked on all 512 relations: whenever ∃y∀x holds, ∀x∃y holds. This is the shape of a classic mistake in maths "
    "too (\"for every ε there is a δ\" vs \"there is a δ for every ε\": continuity vs uniform continuity)."]))

# ---------------------------------------------------------------- 12
S_ += section(12, "The translation handout: cues", "Essential_Translation_FOL.pdf")
CUE = [["English", "FOL", "Note"],
       ["All A's are B's", "∀x (A(x) ⇒ B(x))", "∀ with ⇒"],
       ["No A's are B's", "∀x (A(x) ⇒ ¬B(x))", "≡ ¬∃x (A(x) ∧ B(x))"],
       ["Some A's are B's", "∃x (A(x) ∧ B(x))", "∃ with ∧"],
       ["Some A's are not B's", "∃x (A(x) ∧ ¬B(x))", ""],
       ["All and only A's are B's", "∀x (A(x) ⇔ B(x))", ""],
       ["Only A's are B's", "∀x (B(x) ⇒ A(x))", "= all B's are A's"],
       ["Not all A's are B's", "∃x (A(x) ∧ ¬B(x))", "= some A's are not B's"],
       ["All A's are not B's", "∀x (A(x) ⇒ ¬B(x))", "= no A's are B's (usual reading)"]]
S_.append(KeepTogether([table(CUE, [150, 170, W - 320]), P("Table 11. The handout's cue table. The three \"=\" rows were checked on every model of a 2-object domain.", CAP)]))
S_.append(fig(venn_only(), "Figure 6. \"Only\": the antecedent is the inner circle (subset), the consequent the outer one."))
S_ += bullets(["<b>\"Any\"</b> can be universal or existential: paraphrase first. \"Any bat is a mammal\" is ∀x (Bat(x) ⇒ Mammal(x)). "
               "\"If any bats are in the room, I'm out\" is (∃x (Bat(x) ∧ InRoom(x))) ⇒ Out(I).",
               "<b>\"None but\"</b> = only: \"None but ripe bananas are edible\" is ∀x ((Banana(x) ∧ Edible(x)) ⇒ Ripe(x)).",
               "<b>\"Only Socrates is human\"</b> needs identity: human(socrates) ∧ ∀x (x ≠ socrates ⇒ ¬human(x)). "
               "\"All but Socrates\": ¬human(socrates) ∧ ∀x (x ≠ socrates ⇒ human(x))."])
S_.append(KeepTogether([table([["Quantity", "FOL (handout, cleaned up)"]] + [[q, f] for q, f, _, _ in NUMQ], [110, W - 110], head_color=TEAL),
                        P("Table 12. Numbers need = and ≠. Every row was checked on all 16 subsets of a 4-object domain: true exactly when intended.", CAP)]))
S_.append(box("warn", "Problems in the handout", [
    "<b>Mixed notation</b>: &amp; and ∧, | and ∨, ~ and ¬, != and ≠, =&gt; and ⇒, and a capital X in \"∀X (A(x) ⇒ B(x))\". Use one notation, lower-case variables.",
    "<b>\"At least two\"</b>: the explanation is cut off (\"There is a y.\"). It means: there is an x and a <i>different</i> y that are both human.",
    "<b>\"Exactly two\"</b>: the printed formula has unbalanced brackets. Table 12 gives the checked form."]))

# ---------------------------------------------------------------- 13
S_ += section(13, "The lecture's five exercises, answered", "AI_logic_II_m  ·  not answered in the slides")
S_.append(P("The slides set five sentences without answers. Here are the answers, each with the usual slip and a model in which the slip gives the wrong "
            "verdict (all computed)."))
EX = [["#", "English", "Answer", "Usual slip and the model that exposes it"],
      ["1", "Every student knows arithmetic.", "∀x (Student(x) ⇒ Knows(x, Arithmetic))",
       f"∀x (Student(x) ∧ ...): Ann knows it, plus a rock: right {tv(k1r(MIS1))}, slip {tv(k1w(MIS1))}."],
      ["2", "Some student knows arithmetic.", "∃x (Student(x) ∧ Knows(x, Arithmetic))",
       f"∃x (Student(x) ⇒ ...): Ann does not know it, plus a rock: right {tv(k2r(MIS2))}, slip {tv(k2w(MIS2))}."],
      ["3", "There is a course every student has taken.", "∃y (Course(y) ∧ ∀x (Student(x) ⇒ Takes(x, y)))",
       f"∀x ∃y (wrong order): Ann takes AI, Bob takes DB: right {tv(k3r(MIS3))}, slip {tv(k3w(MIS3))}."],
      ["4", "Every even integer greater than 2 is the sum of two primes.", "∀x (Even(x) ∧ x &gt; 2 ⇒ ∃y ∃z (Prime(y) ∧ Prime(z) ∧ x = y + z))",
       f"∀x (Even(x) ∧ x &gt; 2 ∧ ...): claims every number is even. On 0-100: right {tv(gold)}, slip {tv(gold_w)}."],
      ["5", "A student who takes a course that covers a topic knows that topic.", "∀x ∀y ∀z (Student(x) ∧ Takes(x, y) ∧ Course(y) ∧ Covers(y, z) ⇒ Knows(x, z))",
       f"∧ instead of ⇒: says everyone takes everything. Ann takes AI, which covers search, Ann knows search; Bob takes nothing: right {tv(k5r(MIS5))}, slip {tv(k5w(MIS5))}."]]
S_.append(table(EX, [14, 110, 170, W - 294]))
S_.append(Spacer(1, 6))
S_.append(box("tip", "Notes on the five", [
    "In 3 the <b>∃y comes first</b>, because one course must work for every student. Exercise 4 is Goldbach's conjecture: y = z is allowed (4 = 2 + 2), "
    "and this file confirms it for every even number up to 100.",
    "Exercise 5 is a <b>definite clause</b> (one positive literal, Knows): the slides use it again for propositionalisation and week 8's forward chaining. "
    "The slide's wording is \"takes ∧ covers ⇒ knows\"; Student(x) and Course(y) are optional type guards."]))

# ---------------------------------------------------------------- 14
S_ += section(14, "FOL models and propositionalisation", "AI_logic_II_m slides")
S_.append(P("A propositional model maps symbols to T/F. A <b>first-order model</b> has a <b>domain</b> of objects and an <b>interpretation</b> that maps "
            "each constant to an object and each predicate to the set of tuples for which it is true."))
S_.append(fig(fol_model_fig(), "Figure 7. A model for the Harry Potter sentences. Every sentence in section 10 is true in it."))
S_.append(box("def", "Two assumptions (database semantics)", [
    "<b>Unique names</b>: each object has at most one constant (Harry ≠ Minerva). <b>Domain closure</b>: each object has at least one constant "
    "(there is nothing unnamed). Standard FOL makes neither assumption: two constants may name the same object, and the domain may hold unnamed objects."]))
S_.append(P("<b>Propositionalisation.</b> With both assumptions, a finite set of constants lets you replace each ∀ by one copy per constant, and each ground "
            "atom becomes a proposition symbol. FOL is then \"syntactic sugar\" for propositional logic. Example with constants Alice and Bob:"))
S_.append(table([["First-order KB", "Propositionalised (one copy per constant)"],
                 ["Student(Alice), Student(Bob)", "Student_Alice, Student_Bob"],
                 ["∀x Student(x) ⇒ Person(x)", "Student_Alice ⇒ Person_Alice;  Student_Bob ⇒ Person_Bob"],
                 ["∀x Person(x) ∧ Student(x) ⇒ Creative(x)", "Person_Alice ∧ Student_Alice ⇒ Creative_Alice;  the same for Bob"]],
                [190, W - 190], head_color=TEAL))
S_.append(Spacer(1, 4))
S_.append(P(f"6 ground atoms give 2<super>6</super> = 64 models; exactly one satisfies this KB, and it entails Creative(Alice) ∧ Creative(Bob) (checked). "
            f"The catch is size: 3 unary predicates plus one binary predicate over 10 constants already give 3·10 + 10² = {ATOMS10} atoms, "
            f"so a truth table of 2<super>{ATOMS10}</super> ≈ 1.4 × 10<super>39</super> rows. With a function symbol (MotherOf(MotherOf(...))) there are "
            "infinitely many ground terms."))
S_.append(box("def", "Definite clauses in FOL", "∀x<sub>1</sub> ... ∀x<sub>n</sub> (a<sub>1</sub> ∧ ... ∧ a<sub>k</sub>) ⇒ b, with every a<sub>i</sub> and b atomic. "
              "Example from the slides: ∀x ∀y ∀z (Takes(x, y) ∧ Covers(y, z)) ⇒ Knows(x, z). Forward and backward chaining (week 8) work on these."))

# ---------------------------------------------------------------- 15
S_ += section(15, "Past paper and Tutorial 5 translations", "class test 3 Oct 2025 Q2(i)  ·  Tutorial 5")
CTQ = [["", "Sentence (Q2(i), 5 marks)", "FOL"],
       ["1", "Star Trek, Star Wars and The Matrix are science-fiction movies.", "SciFi(StarTrek) ∧ SciFi(StarWars) ∧ SciFi(Matrix)"],
       ["2", "Every student loves Star Trek or Star Wars.", "∀x (Student(x) ⇒ Loves(x, StarTrek) ∨ Loves(x, StarWars))"],
       ["3", "Some students do not love Star Trek.", "∃x (Student(x) ∧ ¬Loves(x, StarTrek))"],
       ["4", "All students who love Star Trek also love The Matrix.", "∀x (Student(x) ∧ Loves(x, StarTrek) ⇒ Loves(x, Matrix))"],
       ["5", "Every student loves some science-fiction movie.", "∀x (Student(x) ⇒ ∃y (SciFi(y) ∧ Loves(x, y)))"]]
S_.append(table(CTQ, [14, 200, W - 214]))
S_.append(Spacer(1, 4))
S_.append(box("exam", "The trap in sentence 5", [
    f"∃y inside the scope of ∀x: each student may love a different movie. The slip ∃y (SciFi(y) ∧ ∀x (Student(x) ⇒ Loves(x, y))) says one movie is loved by all. "
    f"Ann loves Star Trek, Bob loves Star Wars: right {tv(ct_r(CT))}, slip {tv(ct_w(CT))}. Part (ii), the proof, is in week 8."]))
T5 = [["Question", "Key sentences (Tutorial 5)"],
      ["Q1(a) family", "Father(Tom, Jane), Father(Bob, Anne), ∀x ∀y Father(x, y) ⇒ Parent(x, y).  Query: ∃z Parent(z, Jane)"],
      ["Q1(b) Hoofers Club", "Member(Tony) ∧ Member(ShiKuo) ∧ Member(Ellen);  ∀x Member(x) ⇒ S(x) ∨ M(x);  ∀x M(x) ⇒ ¬L(x, Rain);  "
       "∀x S(x) ⇒ L(x, Snow);  ∀y L(Ellen, y) ⇒ ¬L(Tony, y);  ∀y ¬L(Tony, y) ⇒ L(Ellen, y);  L(Tony, Rain) ∧ L(Tony, Snow).  "
       "Query: ∃x Member(x) ∧ M(x) ∧ ¬S(x)"],
      ["Q2 Ravi's food", "∀x Food(x) ⇒ Likes(Ravi, x);  Food(Apple) ∧ Food(Chicken);  ∀x ∀y Eats(x, y) ∧ ¬Killed(x) ⇒ Food(y);  "
       "Eats(Ajay, Peanuts) ∧ Alive(Ajay);  ∀x Eats(Ajay, x) ⇒ Eats(Rita, x);  and the hidden rule ∀x Alive(x) ⇒ ¬Killed(x)"],
      ["Q3 Lulu and Fifi", "Mother(Lulu, Fifi), Alive(Lulu);  ∀x ∀y Mother(x, y) ⇒ Parent(x, y);  ∀x ∀y Parent(x, y) ∧ Alive(x) ⇒ Older(x, y)"],
      ["Q4 Marcus", "Person(Marcus), Pompeian(Marcus);  ∀x Pompeian(x) ⇒ Roman(x);  Ruler(Caesar);  ∀x Roman(x) ⇒ Loyalto(x, Caesar) ∨ Hate(x, Caesar);  "
       "∀x ∃y Loyalto(x, y);  ∀x ∀y Person(x) ∧ Ruler(y) ∧ Tryassassinate(x, y) ⇒ ¬Loyalto(x, y);  Tryassassinate(Marcus, Caesar)"],
      ["Q5 horses (printed as a second \"Q4\")", "∀x ∀y Horse(x) ∧ Dog(y) ⇒ Faster(x, y);  ∃y Greyhound(y) ∧ ∀z (Rabbit(z) ⇒ Faster(y, z));  "
       "∀y Greyhound(y) ⇒ Dog(y);  ∀x ∀y ∀z Faster(x, y) ∧ Faster(y, z) ⇒ Faster(x, z);  Horse(Harry), Rabbit(Ralph)"]]
S_.append(KeepTogether([table(T5, [92, W - 92], head_color=TEAL),
                        P("Table 13. Tutorial 5 translations. Converting these to clauses and proving the queries by resolution is week 8.", CAP)]))
S_.append(box("tip", "What Tutorial 5 teaches about translation", [
    "Write the <b>hidden knowledge</b> too: \"anyone alive is not killed\" (Q2) and \"a greyhound is a dog\" (Q5) are not in the story but the proof needs them.",
    "∀x ∃y Loyalto(x, y) (\"everyone is loyal to someone\") is a ∀∃ sentence: in week 8 it becomes a Skolem function, Loyalto(x, F(x))."]))

# ---------------------------------------------------------------- 16
S_ += section(16, "Background: where logic in AI comes from", "Orion Ch01  ·  light exam weight")
S_.append(fig(timeline(), "Figure 8. From the algebra of logic to logic programming."))
S_ += bullets(["<b>Valid</b> is about the form of an argument (true premises can never give a false conclusion); <b>true</b> is about a statement; "
               "<b>sound</b> = valid and the premises are true.",
               "<b>Syntax</b> = the symbols and the proof rules; <b>semantics</b> = truth in a model. ⊢ belongs to syntax, ⊨ to semantics.",
               "Aristotle's syllogisms, the Stoics (Chrysippus) on connectives, Philo's truth-functional reading of the conditional (the modern ⇒), Leibniz's dream "
               "of a calculus of reasoning, Tarski (1933) on truth, Gentzen (1934) on natural deduction.",
               "In AI: the Logic Theorist (1956) proved 38 of the first 52 theorems of <i>Principia Mathematica</i>; McCarthy's Advice Taker (1958) proposed "
               "a logical agent; Robinson (1965) gave resolution; Prolog (1972); modern SAT and SMT solvers."])
S_.append(box("beyond", "Small corrections to Orion Ch01", "Philo of Megara belonged to the Dialectical school (the Stoics built on his conditional). "
              "Gödel proved completeness in his 1929 dissertation, published in 1930: either year is accepted. Neither point is examinable."))

# ---------------------------------------------------------------- 17
S_ += section(17, "Exam technique", "how a logic question is marked")
S_ += bullets(["<b>Key first</b>: \"R: it rains; W: the ground is wet\". In FOL, list the predicates with their meaning and argument order: Loves(x, y) = x loves y.",
               "<b>One law per line</b> in a rewrite, with the law's name. Use the AIMA names (Table 6).",
               "<b>Equivalent or not?</b> Either a chain of laws, or the single row (model) where they differ. One row disproves; proving needs all rows or a chain.",
               "<b>Valid / satisfiable</b>: give the falsifying row for \"not valid\" and a satisfying row for \"satisfiable\".",
               "<b>FOL check</b>: ∀ with ⇒, ∃ with ∧, then read it back in English. Check the order of mixed quantifiers on a tiny model, like Figure 5.",
               "<b>Watch the brackets</b>: the scope of each quantifier must cover every use of its variable (∃y inside ∀x in class test sentence 5)."])
S_.append(box("exam", "Typical marks", "Class test 2025 Q2(i): 5 FOL translations for 5 marks, one mark each, usually all-or-nothing on the quantifier pattern. "
              "Tutorial-style questions: model counts, a truth table showing an equivalence, a validity verdict with its row."))

# ---------------------------------------------------------------- 18
S_ += section(18, "Revision questions", "cover the right-hand column and test yourself")
QA = [("What is a model?", "possible world", "An assignment of T/F to every proposition symbol (in FOL: a domain plus an interpretation)."),
      ("Define KB ⊨ α.", "sets of models", "α is true in every model in which the KB is true: M(KB) ⊆ M(α)."),
      ("What is the difference between ⊨ and ⊢?", "truth vs proof", "⊨ is entailment (semantic: all models); ⊢ is derivation by a procedure's rules (syntactic)."),
      ("When is an inference procedure sound? complete?", "two directions", "Sound: derives only entailed sentences. Complete: derives every entailed sentence."),
      ("What do TELL and ASK do?", "agent loop", "TELL adds a sentence (e.g. a percept) to the KB; ASK queries it and must answer only what the KB entails."),
      ("How many rows and columns has the truth table of (p ∧ q) ∨ r?", "2^n; symbols + operators", "8 rows (2³) and 5 columns (3 symbols + 2 operators)."),
      ("When is P ⇒ Q false?", "one row", "Only when P is true and Q is false."),
      ("Translate \"P only if Q\" and \"P if Q\".", "necessary on the right", "P only if Q: P ⇒ Q.  P if Q: Q ⇒ P."),
      ("Translate \"P unless Q\".", "two forms", "P ∨ Q, equivalently ¬Q ⇒ P."),
      ("Definite vs Horn clause?", "count positives", "Definite: exactly one positive literal. Horn: at most one."),
      ("How many models has A ∨ B over A, B, C, D?", "double free symbols", "3 × 2 × 2 = 12."),
      ("Why does the Wumpus KB entail ¬P1,2 but not ¬P2,2?", "3 models", "All 3 models of the KB have P1,2 = F; some have P2,2 = T."),
      ("State contraposition and implication elimination.", "Fig 7.11 laws 6, 7", "α ⇒ β ≡ ¬β ⇒ ¬α;  α ⇒ β ≡ ¬α ∨ β."),
      ("Is (α ⇒ β) ≡ (β ⇒ α)? Prove your answer.", "one row", "No (the converse). At α = F, β = T the left is T and the right is F."),
      ("What is ¬(p ⇒ q)?", "negated implication", "p ∧ ¬q."),
      ("Is Smoke ⇒ Fire valid?", "find a row", "No, satisfiable only: false at Smoke = T, Fire = F."),
      ("List the four CNF steps.", "⇔ ⇒ ¬ ∨", "Eliminate ⇔, eliminate ⇒, move ¬ inwards (de Morgan, ¬¬), distribute ∨ over ∧."),
      ("CNF of A ⇒ (W ⇔ B)?", "lecture example", "(¬A ∨ ¬W ∨ B) ∧ (¬A ∨ ¬B ∨ W)."),
      ("Function vs predicate in FOL?", "object or T/F", "A function returns an object (a term, e.g. MotherOf(John)); a predicate returns true/false."),
      ("Which connective goes with ∀, which with ∃?", "the two patterns", "∀ with ⇒; ∃ with ∧."),
      ("What does ∃x (Student(x) ⇒ Smart(x)) really say?", "non-students", "Almost nothing: it is true if any non-student exists, or any smart student."),
      ("∀x∃y Loves(x, y) vs ∃y∀x Loves(x, y)?", "who chooses first", "Everyone loves someone (maybe different) vs one person is loved by everyone. The second entails the first."),
      ("¬∀x P(x) is equivalent to?", "duality", "∃x ¬P(x)."),
      ("Translate \"only A's are B's\".", "inner circle", "∀x (B(x) ⇒ A(x)): every B is an A."),
      ("Translate \"there is exactly one human\".", "identity", "∃x ∀y (human(x) ∧ (human(y) ⇒ x = y))."),
      ("What are unique names and domain closure?", "constants vs objects", "Each object has at most one name; each object has at least one name."),
      ("What is propositionalisation and its problem?", "ground copies", "Replace each ∀ by one copy per constant; the number of atoms (and functions' terms) explodes.")]
S_.append(qa_table(QA))

# ---------------------------------------------------------------- 19
S_ += section(19, "Practice problems", "answers on the next page, checked by code")
S_ += bullets(["<b>P1.</b> How many models does (A ∨ B) ∧ ¬C have over the symbols A, B, C, D?",
               "<b>P2.</b> Classify each as valid, satisfiable or unsatisfiable, with a row where needed: "
               "(a) ((P ⇒ Q) ∧ (Q ⇒ R)) ⇒ (P ⇒ R);  (b) (P ∨ Q) ⇒ P;  (c) (P ∨ Q) ∧ ¬P ∧ ¬Q.",
               "<b>P3.</b> Convert (P ∨ Q) ⇒ R to CNF, naming each law. A classmate wrote ¬P ∨ ¬Q ∨ R: find a row that shows it is wrong.",
               "<b>P4.</b> Wumpus variant: the agent feels a <b>breeze in [1,1]</b>, moves to [2,1] and feels <b>no breeze</b>. Unknowns: P1,2, P2,1, P2,2, P3,1. "
               "(a) How many models does the KB have? Does it entail P1,2? (b) Add \"the agent stood in [2,1] and survived\". Now?",
               "<b>P5.</b> Translate \"No wizard trusts every goblin\" in two equivalent ways. Is it the same as \"no wizard trusts any goblin\"?",
               "<b>P6.</b> In the model Alice → Bob → Carol → Alice (who loves whom), evaluate the four formulas of Figure 5.",
               "<b>P7.</b> Translate \"Only Harry is a Seeker\". Why is Seeker(Harry) alone not enough?"])
S_.append(PageBreak())
S_.append(P("<b>Answers to the practice problems</b>", H2))
P5L = "{merlin}"
S_ += bullets([f"<b>P1.</b> Over A, B, C: A ∨ B has 3 rows and ¬C fixes C = F, so 3 models; D is free, so ×2 = <b>{P1N}</b>.",
               f"<b>P2.</b> (a) <b>{status(P2a, 'PQR')}</b> (hypothetical syllogism; no row falsifies it). (b) <b>{status(P2b, 'PQ')}</b>, not valid: false at {show(_d2)}. "
               f"(c) <b>{status(P2c, 'PQ')}</b>: ¬P ∧ ¬Q is ¬(P ∨ Q) by de Morgan, so it is X ∧ ¬X.",
               f"<b>P3.</b> (P ∨ Q) ⇒ R ≡ ¬(P ∨ Q) ∨ R (implication elimination) ≡ (¬P ∧ ¬Q) ∨ R (de Morgan) ≡ <b>(¬P ∨ R) ∧ (¬Q ∨ R)</b> (distributivity). "
               f"The classmate used ¬(P ∨ Q) = ¬P ∨ ¬Q (half a de Morgan): at {show(_d3)} the right answer is F but theirs is T.",
               f"<b>P4.</b> (a) Breeze in [1,1]: P1,2 ∨ P2,1. No breeze in [2,1]: ¬P1,1 ∧ ¬P2,2 ∧ ¬P3,1. Models: P1,2 ∨ P2,1 with the rest F gives <b>{P4N}</b>; "
               f"P1,2 is not entailed (P2,1 alone is possible). (b) Surviving [2,1] adds ¬P2,1: now <b>{P4N2}</b> model, and <b>KB ⊨ P1,2</b>, a pit in [1,2].",
               f"<b>P5.</b> ¬∃x (Wizard(x) ∧ ∀y (Goblin(y) ⇒ Trusts(x, y))) ≡ ∀x (Wizard(x) ⇒ ∃y (Goblin(y) ∧ ¬Trusts(x, y))) by duality "
               f"(checked on all {_n5:,} models over 3 objects). Not the same as \"no wizard trusts any goblin\", ∀x (Wizard(x) ⇒ ∀y (Goblin(y) ⇒ ¬Trusts(x, y))): "
               f"if Merlin trusts goblin Grip but not goblin Nag, the first is {tv(P5r(P5X))} and the second {tv(P5w(P5X))}.",
               f"<b>P6.</b> ∀x∃y Loves(x, y) <b>{tv(ORDV[0][0])}</b> (everyone loves the next); ∃y∀x Loves(x, y) <b>{tv(ORDV[1][0])}</b> (no one is loved by all three); "
               f"∀x∃y Loves(y, x) <b>{tv(ORDV[2][0])}</b> (everyone has an admirer); ∃y∀x Loves(y, x) <b>{tv(ORDV[3][0])}</b> (no one loves all three).",
               "<b>P7.</b> Seeker(Harry) ∧ ∀x (x ≠ Harry ⇒ ¬Seeker(x)). Seeker(Harry) alone allows other Seekers too (e.g. Draco): \"only\" needs the ∀ part with ≠. "
               "Checked: the full formula is true exactly when Harry is the one Seeker, on all 16 subsets of a 4-person domain."])

# ---------------------------------------------------------------- 20
S_.append(PageBreak())
S_ += section(20, "One-page summary", "pin this up")
L = [P("<b>Propositional logic</b>", H3)] + bullets([
    "Model = a T/F value for every symbol; n symbols → 2<super>n</super> models / rows. Columns = symbols + operators.",
    "KB ⊨ α ⇔ M(KB) ⊆ M(α) ⇔ KB ⇒ α valid ⇔ KB ∧ ¬α unsatisfiable.",
    "⊨ truth (semantics), ⊢ proof (syntax). Sound: ⊢ ⇒ ⊨. Complete: ⊨ ⇒ ⊢.",
    "P ⇒ Q false only at T, F. ≡ ¬P ∨ Q ≡ ¬Q ⇒ ¬P.",
    "Only if: P ⇒ Q. If: Q ⇒ P. Unless: P ∨ Q. Neither: ¬P ∧ ¬Q. Not both: ¬(P ∧ Q).",
    "Valid: all rows T. Satisfiable: some row T. Unsatisfiable: no row T.",
    "Literal, clause (∨ of literals), definite (one +), Horn (≤ one +), CNF (∧ of clauses).",
    "CNF: ⇔ out, ⇒ out, ¬ in, distribute ∨ over ∧.",
    "Wumpus: ¬B1,1 and B2,1 → 3 models; KB ⊨ ¬P1,2, KB ⊭ ¬P2,2.",
    "Not laws: converse, inverse, ¬(α ∧ β) ≡ ¬α ∧ ¬β.",
    "Tutorial 4: counts 6, 12, 8; Q4 valid a, d, e, f, g; neither b, c, h."], st("sb", parent=BUL, fontSize=8.4, leading=10.6))
R_ = [P("<b>First-order logic</b>", H3)] + bullets([
    "Objects, relations, functions. Constants, variables, functions → terms; predicates → T/F.",
    "Model: domain + interpretation (constants → objects, predicates → sets of tuples).",
    "∀ with ⇒, ∃ with ∧. ∀ ≈ big ∧, ∃ ≈ big ∨.",
    "∀∀ and ∃∃ commute; ∀∃ ≠ ∃∀ (∃y∀x entails ∀x∃y, not back).",
    "Duality: ¬∀x P ≡ ∃x ¬P;  ¬∃x P ≡ ∀x ¬P.",
    "Only A's are B's: ∀x (B ⇒ A). Not all: ∃x (A ∧ ¬B). No: ∀x (A ⇒ ¬B).",
    "Numbers need = and ≠: at least two ∃x∃y (H(x) ∧ H(y) ∧ x ≠ y).",
    "Only Socrates: H(s) ∧ ∀x (x ≠ s ⇒ ¬H(x)).",
    "Ex. 3: ∃y (Course(y) ∧ ∀x (Student(x) ⇒ Takes(x, y))).",
    "Unique names + domain closure → propositionalise (atoms explode).",
    "Definite clause: ∀x... (a1 ∧ ... ∧ ak) ⇒ b. Next: week 8 inference."], st("sb2", parent=BUL, fontSize=8.4, leading=10.6))
S_ += [summary_table(L, R_), Spacer(1, 8)]
S_.append(P("Further reading: AIMA (Russell and Norvig, 4th ed.) Ch 7.1-7.5 and 8.1-8.3; Berkeley CS188 \"Logic\" notes; Harvard CS50 AI lecture 1 "
            "\"Knowledge\" (model checking in Python). Every number in these notes is recomputed in tools/notes/build_week07_pdf.py.", SMALL))

doc.build(S_)
print("wrote", OUT)
