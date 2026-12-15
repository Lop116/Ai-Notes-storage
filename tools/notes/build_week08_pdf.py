# Builds the printable Week 8 revision notes (A4 PDF): inference, resolution, chaining, unification, FOL resolution
# and rule-based expert systems.
# Run from the repo root:  python3 -I tools/notes/build_week08_pdf.py
# The builder holds a propositional parser + truth-table engine, a natural-deduction line checker (every derived line must
# be entailed by the lines it cites), a propositional and a first-order resolution engine (unification with occurs check),
# forward and backward chaining, a production-system interpreter and the certainty-factor arithmetic. Every proof step and
# number is replayed and asserted against tools/verify_sources.py ("LECTURE: Propositional logic", "LECTURE: First-order
# logic resolution", "TUTORIAL 4", "TUTORIAL 5", "LAB 6", "CLASS TEST 1", "FINAL EXAM", "WEEK 8 NOTES").

import os, sys, io, re, contextlib
from itertools import product, combinations
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from notelib import *   # noqa: F401,F403
from reportlab.graphics.shapes import Polygon, Circle, Ellipse
import notelib

# Liberation Sans lacks most logic symbols: route them through the DejaVu symbol font in every Paragraph.
LOGIC = "¬∧∨⇒⇔⇐∀∃⊨⊢⊭≡≢≠∴∈∉⊆∪⊕⊤⊥□✗○θₙ"
_BAD = {c: sym(c) for c in LOGIC}
class _GP(notelib.Paragraph):
    def __init__(self, text, *a, **k):
        for c, r in _BAD.items(): text = text.replace(c, r)
        super().__init__(text, *a, **k)
notelib.Paragraph = _GP
Paragraph = _GP

OUT = os.path.join(ROOT, "semester-1", "week-08-logical-reasoning", "Week08_Inference_and_Resolution_Revision.pdf")
GREEN = HexColor("#2F855A"); PALEG = HexColor("#DDF0DA"); PALER = HexColor("#FBE3E0"); PALEP = HexColor("#FCE4F1")

# ================================================================ propositional parser and truth tables
TOK = re.compile(r"\s*(¬|∧|∨|⇒|⇔|→|↔|\(|\)|[A-Za-z][A-Za-z0-9_]*(?:,[0-9]+)?|⊤|⊥)")
def parse(s):
    toks, pos = [], 0
    s = s.strip()
    while pos < len(s):
        m = TOK.match(s, pos)
        if not m: raise ValueError("bad token in " + s[pos:])
        toks.append(m.group(1)); pos = m.end()
    toks = ["⇒" if t == "→" else "⇔" if t == "↔" else t for t in toks]
    i = 0
    def peek(): return toks[i] if i < len(toks) else None
    def eat(t):
        nonlocal i; assert peek() == t, (t, s); i += 1
    def iff():
        a = imp_()
        while peek() == "⇔": eat("⇔"); a = ("iff", a, imp_())
        return a
    def imp_():
        a = or_()
        if peek() == "⇒": eat("⇒"); return ("imp", a, imp_())
        return a
    def or_():
        a = and_()
        while peek() == "∨": eat("∨"); a = ("or", a, and_())
        return a
    def and_():
        a = un()
        while peek() == "∧": eat("∧"); a = ("and", a, un())
        return a
    def un():
        nonlocal i
        t = peek()
        if t == "¬": eat("¬"); return ("not", un())
        if t == "(": eat("("); a = iff(); eat(")"); return a
        i += 1
        if t == "⊤": return ("const", True)
        if t == "⊥": return ("const", False)
        return ("atom", t)
    a = iff(); assert i == len(toks), s
    return a
def ev(a, e):
    k = a[0]
    if k == "atom": return e[a[1]]
    if k == "const": return a[1]
    if k == "not": return not ev(a[1], e)
    x, y = ev(a[1], e), ev(a[2], e)
    return {"and": x and y, "or": x or y, "imp": (not x) or y, "iff": x == y}[k]
def atoms(a, out=None):
    out = [] if out is None else out
    if a[0] == "atom":
        if a[1] not in out: out.append(a[1])
    elif a[0] != "const":
        for b in a[1:]: atoms(b, out)
    return out
TF = (True, False)
def envs(at): return [dict(zip(at, v)) for v in product(TF, repeat=len(at))]
def F(s): return parse(s) if isinstance(s, str) else s
def all_atoms(fs):
    out = []
    for f in fs: atoms(F(f), out)
    return out
def models(fs, at=None):
    fs = [F(f) for f in fs]; at = at or all_atoms(fs)
    return [e for e in envs(at) if all(ev(f, e) for f in fs)]
def entails(kb, q):
    at = all_atoms(list(kb) + [q])
    return all(ev(F(q), e) for e in models(kb, at))
def valid(f): return entails([], f)
def equiv(f, g): return valid(("iff", F(f), F(g)))
def countermodel(kb, q):
    at = all_atoms(list(kb) + [q])
    return next((e for e in models(kb, at) if not ev(F(q), e)), None)
def tv(b): return "T" if b else "F"
def show(e): return ", ".join(f"{k} = {tv(v)}" for k, v in e.items())

def tfc(v):
    return Paragraph(f'<font name="Body-B" color="{(GREEN if v else RED).hexval()}">{tv(v)}</font>', CELLC)
def tt_flow(at, cols, hl=None, cw=None, names=None):
    names = names or {}
    hs = st("tth", parent=HEAD, alignment=TA_CENTER)
    rows, extra = [[Paragraph(names.get(a, a), hs) for a in at] + [Paragraph(h, hs) for h, _ in cols]], []
    for i, e in enumerate(envs(at), 1):
        rows.append([tfc(e[a]) for a in at] + [tfc(ev(F(f), e)) for _, f in cols])
        if hl and all(ev(F(f), e) for f in hl): extra.append(("BACKGROUND", (0, i), (-1, i), PALEG))
    n = len(at) + len(cols); cw = cw or [W / n] * n
    extra.append(("LINEAFTER", (len(at) - 1, 0), (len(at) - 1, -1), 1.6, NAVY))
    return table(rows, cw, zebra=False, extra=[("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 1.6),
                                                ("BOTTOMPADDING", (0, 0), (-1, -1), 1.6)] + extra)

# ================================================================ natural deduction: every derived line must be entailed by its cited lines
def check_proof(lines, goal=None):
    fs = [F(f) for f, _, _ in lines]
    prem = [fs[k] for k, (_, _, c) in enumerate(lines) if c is None]
    for k, (f, j, c) in enumerate(lines):
        if c is None or c == "A": continue
        if c == "P":                      # discharged conditional proof: follows from the premises alone
            assert entails(prem, fs[k]), f; continue
        assert all(0 < x <= k for x in c), (f, c)
        assert entails([fs[x - 1] for x in c], fs[k]), (f, j, c)
    if goal: assert F(goal) == fs[-1]
    return True
def proof_table(title, lines, w, col=NAVY):
    rows = [[Paragraph(f"<b>{title}</b>", HEAD), "", ""]]
    for k, (f, j, c) in enumerate(lines, 1):
        rows.append([Paragraph(str(k), CELLC), Paragraph(f, CELLB if k == len(lines) else CELL),
                     Paragraph("premise" if c is None else ("assumption" if c == "A" else j), st("pj", parent=CELL, textColor=GREY, fontName="Body-I"))])
    t = Table(rows, colWidths=[24, w * 0.52 - 12, w * 0.48 - 12])
    prem_end = max([k for k, (_, _, c) in enumerate(lines, 1) if c is None] or [0])
    t.setStyle(TableStyle([("SPAN", (0, 0), (-1, 0)), ("BACKGROUND", (0, 0), (-1, 0), col), ("GRID", (0, 0), (-1, -1), 0.4, RULE),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                           ("LINEBELOW", (0, prem_end), (-1, prem_end), 1.4, col),
                           ("BACKGROUND", (0, len(lines)), (-1, len(lines)), PALEG)]))
    return t
def pair(a, b):
    t = Table([[a, b]], colWidths=[W / 2, W / 2])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (0, 0), 6),
                           ("RIGHTPADDING", (1, 0), (1, 0), 0), ("LEFTPADDING", (1, 0), (1, 0), 6)]))
    return t

# ================================================================ propositional resolution
def cl(s):
    s = s.strip()
    if s in ("□", ""): return frozenset()
    return frozenset(x.strip() for x in s.split("∨"))
def neg(l): return l[1:] if l.startswith("¬") else "¬" + l
def resolvents(c1, c2):
    return [frozenset((c1 - {l}) | (c2 - {neg(l)})) for l in c1 if neg(l) in c2]
def tautology(c): return any(neg(l) in c for l in c)
def cls_formula(c): return "(" + " ∨ ".join(sorted(c)) + ")" if c else "⊥"
def replay(clauses, steps):
    """clauses: {n: 'A ∨ B'}; steps: [(n, i, j, 'expected')]. Asserts each expected clause is a resolvent of i and j."""
    C = {k: cl(v) for k, v in clauses.items()}
    for n, i, j, exp in steps:
        assert cl(exp) in resolvents(C[i], C[j]), (n, i, j, exp, resolvents(C[i], C[j]))
        C[n] = cl(exp)
    return C
def saturate(clauses):
    S = set(cl(c) for c in clauses)
    while True:
        new = set()
        for a, b in combinations(list(S), 2):
            for r in resolvents(a, b):
                if not tautology(r): new.add(r)
        if frozenset() in new: return True, S | new
        if new <= S: return False, S
        S |= new
def res_table(clauses, steps, given_label="clause", w=W, numfmt=None):
    rows = [["#", "Clause", "From"]]
    for k, v in clauses.items(): rows.append([str(k), v, given_label if not isinstance(given_label, dict) else given_label.get(k, "")])
    for n, i, j, exp, *th in steps:
        rows.append([str(n), f"<b>{exp}</b>", f"Res {i} &amp; {j}" + (f"  {th[0]}" if th and th[0] else "")])
    nk = len(clauses)
    return table(rows, [22, w * 0.6, w - 22 - w * 0.6], extra=[("LINEBELOW", (0, nk), (-1, nk), 1.4, NAVY)])

# ================================================================ first-order terms, unification, resolution
VARRE = re.compile(r"^[a-z][0-9]*$")
def is_var(t): return isinstance(t, str) and VARRE.match(t) is not None
def pterm(s):
    s = s.strip(); m = re.match(r"^([A-Za-z][A-Za-z0-9_]*)\s*\((.*)\)$", s)
    if not m: return s
    name, inner = m.group(1), m.group(2); args, depth, cur = [], 0, ""
    for ch in inner:
        if ch == "," and depth == 0: args.append(cur); cur = ""; continue
        depth += ch == "("; depth -= ch == ")"; cur += ch
    args.append(cur)
    return (name,) + tuple(pterm(a) for a in args)
def plit(s):
    s = s.strip(); sign = not s.startswith("¬")
    return (sign, pterm(s.lstrip("¬").strip()))
def fcl(s):
    s = s.strip()
    if s in ("□", ""): return []
    parts, depth, cur = [], 0, ""
    for ch in s:
        if ch == "∨" and depth == 0: parts.append(cur); cur = ""; continue
        depth += ch == "("; depth -= ch == ")"; cur += ch
    parts.append(cur)
    return [plit(p) for p in parts]
def tstr(t): return t if isinstance(t, str) else f"{t[0]}({', '.join(tstr(a) for a in t[1:])})"
def lstr(l): return ("" if l[0] else "¬") + tstr(l[1])
def cstr(c): return " ∨ ".join(lstr(l) for l in c) or "□"
def walk(t, s):
    while is_var(t) and t in s: t = s[t]
    return t
def occurs(v, t, s):
    t = walk(t, s)
    if t == v: return True
    return isinstance(t, tuple) and any(occurs(v, a, s) for a in t[1:])
def unify(a, b, s=None):
    s = {} if s is None else s
    a, b = walk(a, s), walk(b, s)
    if a == b: return s
    if is_var(a): return None if occurs(a, b, s) else {**s, a: b}
    if is_var(b): return None if occurs(b, a, s) else {**s, b: a}
    if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b) and a[0] == b[0]:
        for x, y in zip(a[1:], b[1:]):
            s = unify(x, y, s)
            if s is None: return None
        return s
    return None
def subst(t, s):
    t = walk(t, s)
    return (t[0],) + tuple(subst(x, s) for x in t[1:]) if isinstance(t, tuple) else t
def thstr(th): return "{" + ", ".join(f"{k}/{tstr(subst(v, th))}" for k, v in th.items()) + "}" if th else ""
def fresolve(c1, c2):
    out = []
    for i, (s1, a1) in enumerate(c1):
        for j, (s2, a2) in enumerate(c2):
            if s1 != s2:
                th = unify(a1, a2)
                if th is not None:
                    rest = [(s, subst(a, th)) for k, (s, a) in enumerate(c1) if k != i] + [(s, subst(a, th)) for k, (s, a) in enumerate(c2) if k != j]
                    ded = []
                    for l in rest:
                        if l not in ded: ded.append(l)
                    out.append((ded, th))
    return out
def freplay(clauses, steps):
    """steps: [(n, i, j, expected clause, expected θ or None)]: asserts the resolvent and (if given) the unifier."""
    C = {k: fcl(v) for k, v in clauses.items()}; got = {}
    for n, i, j, exp, th in steps:
        rs = fresolve(C[i], C[j]); want = set(map(lstr, fcl(exp)))
        hit = [(r, t) for r, t in rs if set(map(lstr, r)) == want]
        assert hit, (n, i, j, exp, [(cstr(r), thstr(t)) for r, t in rs])
        r, t = hit[0]
        if th is not None: assert thstr(t) == th, (n, thstr(t), th)
        C[n] = r; got[n] = thstr(t)
    return C, got
def fres_table(clauses, steps, got, w=W, labels=None):
    rows = [["#", "Clause", "From  ·  unifier θ"]]
    for k, v in clauses.items(): rows.append([str(k), v, (labels or {}).get(k, "")])
    for n, i, j, exp, _ in steps:
        rows.append([str(n), f"<b>{exp}</b>", f"Res {i} &amp; {j}  {got[n]}"])
    nk = len(clauses)
    return table(rows, [24, w * 0.58, w - 24 - w * 0.58], extra=[("LINEBELOW", (0, nk), (-1, nk), 1.4, NAVY)])

def fig(drawing, caption): return KeepTogether([drawing, P(caption, CAP)])
def S(t, x, y, size=8.5, col=colors.black, font="Body", anchor="middle"):
    return String(x, y, t, fontName=font, fontSize=size, fillColor=col, textAnchor=anchor)

# ================================================================ 1-2. model checking (lecture) and Lab 6 harry.py
MC_KB = ["P ∧ ¬Q ⇒ R", "P", "¬Q"]
assert [show(e) for e in models(MC_KB, ["P", "Q", "R"])] == ["P = T, Q = F, R = T"] and entails(MC_KB, "R")
HARRY = ["¬rain ⇒ hagrid", "hagrid ∨ dumbledore", "¬(hagrid ∧ dumbledore)", "dumbledore"]
HA = ["rain", "hagrid", "dumbledore"]
assert len(models(HARRY, HA)) == 1 and entails(HARRY, "rain") and entails(HARRY, "¬hagrid") and entails(HARRY, "dumbledore")
CLUE_SRC = '''from itertools import product

def model_check(kb, query, symbols):
    """True if the query is true in every model in which the KB is true."""
    for values in product([True, False], repeat=len(symbols)):
        m = dict(zip(symbols, values))
        if kb(m) and not query(m):
            return False
    return True

people = ["mustard", "plum", "scarlet"]
tools = ["knife", "revolver", "wrench"]
rooms = ["ballroom", "kitchen", "library"]
symbols = people + tools + rooms

def kb(m):
    return (any(m[p] for p in people) and any(m[t] for t in tools) and any(m[r] for r in rooms)
            and not m["mustard"] and not m["kitchen"] and not m["revolver"]   # our own cards
            and not (m["scarlet"] and m["wrench"] and m["library"])         # a guess that was wrong
            and not m["plum"] and not m["ballroom"])                          # cards we were shown

for s in symbols:
    if model_check(kb, lambda m: m[s], symbols):
        print(s, "YES")
'''
_buf = io.StringIO()
with contextlib.redirect_stdout(_buf): exec(CLUE_SRC, {})
CLUE_OUT = _buf.getvalue().split()
assert CLUE_OUT == ["scarlet", "YES", "knife", "YES", "library", "YES"]
_cl = {}; exec(CLUE_SRC.split("for s in symbols")[0], _cl)
CLUE_MODELS = sum(1 for v in product(TF, repeat=9) if _cl["kb"](dict(zip(_cl["symbols"], v))))
assert CLUE_MODELS == 1

# ================================================================ 4. rules of inference (image) and fallacies
RULES = [("p ⇒ q,  p  ∴  q", "((p ⇒ q) ∧ p) ⇒ q", "Modus Ponens (M.P.)"),
         ("p ⇒ q,  ¬q  ∴  ¬p", "((p ⇒ q) ∧ ¬q) ⇒ ¬p", "Modus Tollens (M.T.)"),
         ("p ⇒ q,  q ⇒ r  ∴  p ⇒ r", "((p ⇒ q) ∧ (q ⇒ r)) ⇒ (p ⇒ r)", "Hypothetical Syllogism (H.S.)"),
         ("p ∨ q,  ¬p  ∴  q", "((p ∨ q) ∧ ¬p) ⇒ q", "Disjunctive Syllogism (D.S.)"),
         ("p  ∴  p ∨ q", "p ⇒ (p ∨ q)", "Addition (Add.)"),
         ("p ∧ q  ∴  p", "(p ∧ q) ⇒ p", "Simplification (Simp.)"),
         ("p,  q  ∴  p ∧ q", "(p ∧ q) ⇒ (p ∧ q)", "Conjunction (Conj.)"),
         ("p ∨ q,  ¬p ∨ r  ∴  q ∨ r", "((p ∨ q) ∧ (¬p ∨ r)) ⇒ (q ∨ r)", "Resolution")]
assert all(valid(t) for _, t, _ in RULES)
assert valid("((p ⇒ q) ∧ ¬q) ⇒ ¬q")          # the image's misprint is a tautology, but a useless one
EXTRA_RULES = [("¬¬p  ∴  p", "Double negation (D.N.)", ["¬¬p"], "p"),
               ("p ⇔ q  ∴  (p ⇒ q) ∧ (q ⇒ p)", "Biconditional elimination (Bicond.)", ["p ⇔ q"], "(p ⇒ q) ∧ (q ⇒ p)"),
               ("p ⇒ q  ∴  ¬p ∨ q", "Implication elimination (Orion: \"switcheroo\", Sw.)", ["p ⇒ q"], "¬p ∨ q"),
               ("¬(p ∧ q)  ∴  ¬p ∨ ¬q", "De Morgan (DeM.)", ["¬(p ∧ q)"], "¬p ∨ ¬q"),
               ("(p ⇒ q) ∧ (r ⇒ s),  p ∨ r  ∴  q ∨ s", "Constructive dilemma", ["(p ⇒ q) ∧ (r ⇒ s)", "p ∨ r"], "q ∨ s")]
assert all(entails(k, q) for _, _, k, q in EXTRA_RULES)
FALL = [("Affirming the consequent", "p ⇒ q,  q  ∴  p", ["p ⇒ q", "q"], "p"),
        ("Denying the antecedent", "p ⇒ q,  ¬p  ∴  ¬q", ["p ⇒ q", "¬p"], "¬q")]
FALL_CM = [countermodel(k, q) for _, _, k, q in FALL]
assert all(cm == {"p": False, "q": True} for cm in FALL_CM)

# ================================================================ 5. natural-deduction proofs (Orion lecture proof, Tutorial 4 Q5-Q8)
PR_ORION = [("¬S ∧ C", "", None), ("¬S ⇒ ¬W", "", None), ("¬W ⇒ A", "", None), ("A ⇒ E", "", None),
            ("¬S", "Simp. 1", (1,)), ("¬W", "M.P. 2, 5", (2, 5)), ("A", "M.P. 3, 6", (3, 6)), ("E", "M.P. 4, 7", (4, 7))]
PR_Q5 = [("¬P ⇒ O", "", None), ("S ⇒ R", "", None), ("¬(O ∧ R)", "", None), ("¬P", "", None),
         ("O", "M.P. 1, 4", (1, 4)), ("¬O ∨ ¬R", "DeM. 3", (3,)), ("¬R", "D.S. 5, 6", (5, 6)), ("¬S", "M.T. 2, 7", (2, 7))]
PR_Q6 = [("p ⇒ q", "", None), ("¬q ∧ r", "", None), ("¬p ⇒ s", "", None), ("s ⇒ t", "", None),
         ("¬q", "Simp. 2", (2,)), ("¬p", "M.T. 1, 5", (1, 5)), ("s", "M.P. 3, 6", (3, 6)), ("t", "M.P. 4, 7", (4, 7))]
PR_Q7 = [("p", "", None), ("p ⇒ q", "", None), ("s ∨ r", "", None), ("r ⇒ ¬q", "", None),
         ("q", "M.P. 2, 1", (1, 2)), ("¬r", "M.T. 4, 5", (4, 5)), ("s", "D.S. 3, 6", (3, 6)), ("s ∨ t", "Add. 7", (7,))]
PR_Q8 = [("p ⇒ q", "", None), ("r ⇒ s", "", None), ("p ∨ r", "", None), ("s ⇒ t", "", None), ("¬t", "", None), ("q ⇒ (u ⇒ v)", "", None),
         ("u", "", None), ("¬s", "M.T. 4, 5", (4, 5)), ("¬r", "M.T. 2, 8", (2, 8)), ("p", "D.S. 3, 9", (3, 9)), ("q", "M.P. 1, 10", (1, 10)),
         ("u ⇒ v", "M.P. 6, 11", (6, 11)), ("v", "M.P. 12, 7", (7, 12))]
PR_CP = [("P ⇒ Q", "", None), ("Q ⇒ R", "", None), ("P", "", "A"), ("Q", "M.P. 1, 3", (1, 3)), ("R", "M.P. 2, 4", (2, 4)),
         ("P ⇒ R", "C.P. 3-5 (discharge)", "P")]
PR_P1 = [("(p ∨ q) ⇒ r", "", None), ("¬r", "", None), ("s ⇒ p", "", None), ("¬(p ∨ q)", "M.T. 1, 2", (1, 2)),
         ("¬p ∧ ¬q", "DeM. 4", (4,)), ("¬p", "Simp. 5", (5,)), ("¬s", "M.T. 3, 6", (3, 6))]
for pr, goal in ((PR_ORION, "E"), (PR_Q5, "¬S"), (PR_Q6, "t"), (PR_Q7, "s ∨ t"), (PR_Q8, "v"), (PR_CP, "P ⇒ R"), (PR_P1, "¬s")):
    assert check_proof(pr, goal)
# a wrong line is caught: from p ⇒ q and q, "p" does not follow
_bad = False
try: check_proof([("p ⇒ q", "", None), ("q", "", None), ("p", "M.P.?", (1, 2))])
except AssertionError: _bad = True
assert _bad

# ================================================================ 6. truth trees (checked against truth tables)
assert entails(["P ⇒ Q", "¬Q"], "¬P") and countermodel(["P ⇒ Q", "Q"], "P") == {"P": False, "Q": True}

# ================================================================ 7-8. forward and backward chaining (lecture rules 1-7)
FC_RULES = [(1, ["P"], "Q"), (2, ["L", "M"], "P"), (3, ["B", "L"], "M"), (4, ["A", "P"], "L"), (5, ["A", "B"], "L")]
FC_FACTS = ["A", "B"]
def forward_chain(rules, facts, goal):
    known, trace = list(facts), []
    while goal not in known:
        for n, body, head in rules:
            if head not in known and all(b in known for b in body):
                known.append(head); trace.append((n, body, head, list(known))); break
        else: break
    return trace, goal in known
FC_TRACE, FC_OK = forward_chain(FC_RULES, FC_FACTS, "Q")
assert [(n, h) for n, _, h, _ in FC_TRACE] == [(5, "L"), (3, "M"), (2, "P"), (1, "Q")] and FC_OK
def backward_chain(rules, facts, goal):
    trace, proved = [], set()
    def bc(g, stack, d):
        if g in facts: trace.append((d, g, "known fact", True)); return True
        if g in proved: trace.append((d, g, "already proved", True)); return True
        if g in stack: trace.append((d, g, "already on the goal stack: loop, give up this branch", False)); return False
        for n, body, head in rules:
            if head != g: continue
            trace.append((d, g, f"try rule {n}: {' ∧ '.join(body)} ⇒ {head}", None))
            if all(bc(b, stack | {g}, d + 1) for b in body):
                proved.add(g); trace.append((d, g, f"proved by rule {n}", True)); return True
            trace.append((d, g, f"rule {n} fails", False))
        trace.append((d, g, "no rule concludes it: fail", False)); return False
    return bc(goal, frozenset(), 0), trace
BC_OK, BC_TRACE = backward_chain(FC_RULES, FC_FACTS, "Q")
assert BC_OK and any("loop" in t[2] and t[1] == "P" for t in BC_TRACE)
# practice P4
P4_RULES = [(1, ["A", "B"], "C"), (2, ["C"], "D"), (3, ["D", "E"], "F"), (4, ["B"], "E"), (5, ["G"], "F")]
P4_FC, _ = forward_chain(P4_RULES, ["A", "B"], "F")
assert [h for _, _, h, _ in P4_FC] == ["C", "D", "E", "F"]
P4_OK, P4_BC = backward_chain(P4_RULES, ["A", "B"], "F")
assert P4_OK and not any("rule 5" in t[2] for t in P4_BC)

# ================================================================ 9-13. propositional resolution
EX1 = {1: "A ∨ B", 2: "¬B ∨ C", 3: "¬C", 4: "¬A"}
EX1_STEPS = [(5, 2, 3, "¬B"), (6, 1, 5, "A"), (7, 4, 6, "□")]
replay(EX1, EX1_STEPS)
assert entails(["A ∨ B", "¬B ∨ C", "¬C"], "A")
WUMPUS = {1: "¬P21 ∨ B11", 2: "¬B11 ∨ P12 ∨ P21", 3: "¬P12 ∨ B11", 4: "¬B11", 5: "P12"}
W_STEPS = [(6, 3, 5, "B11"), (7, 4, 6, "□")]
replay(WUMPUS, W_STEPS)
W_TAUT = resolvents(cl("¬B11 ∨ P12 ∨ P21"), cl("¬P12 ∨ B11"))
assert all(tautology(r) for r in W_TAUT)                         # a resolvent on the lecture's graph that is useless
assert entails(["¬P21 ∨ B11", "¬B11 ∨ P12 ∨ P21", "¬P12 ∨ B11", "¬B11"], "¬P12")
WN = {"P21": "P<sub>2,1</sub>", "B11": "B<sub>1,1</sub>", "P12": "P<sub>1,2</sub>"}
def wn(s):
    for k, v in WN.items(): s = s.replace(k, v)
    return s
# Und / Gt / Party exercise
UG_KB = ["(¬Und ⇔ (¬Gt ∨ Party)) ∧ Und"]
UG_CL = {1: "Und ∨ ¬Gt ∨ Party", 2: "¬Und ∨ Gt", 3: "¬Und ∨ ¬Party", 4: "Und", 5: "¬Gt"}
UG_STEPS = [(6, 2, 4, "Gt"), (7, 5, 6, "□")]
replay(UG_CL, UG_STEPS)
assert entails(UG_KB, "Gt") and entails(UG_KB, "¬Party")
assert equiv("(¬Und ⇔ (¬Gt ∨ Party)) ∧ Und", "(Und ∨ ¬Gt ∨ Party) ∧ (¬Und ∨ Gt) ∧ (¬Und ∨ ¬Party) ∧ Und")
# Tutorial 4 Q3.2, Q9, Q10
Q32 = "(q ⇒ p) ∧ (¬q ⇔ (p ∨ q))"
Q32_CNF = "(p ∨ ¬q) ∧ (p ∨ q) ∧ (¬p ∨ ¬q) ∧ ¬q"
assert equiv(Q32, Q32_CNF) and equiv(Q32, "p ∧ ¬q") and [show(e) for e in models([Q32])] == ["q = F, p = T"]
Q9 = "((P ∧ Q ⇒ R) ∧ (P ∨ Q ∨ R)) ⇒ ((P ⇔ Q) ⇒ R)"
assert valid(Q9)
Q9_CL = {1: "¬P ∨ ¬Q ∨ R", 2: "P ∨ Q ∨ R", 3: "¬P ∨ Q", 4: "P ∨ ¬Q", 5: "¬R"}
Q9_STEPS = [(6, 1, 5, "¬P ∨ ¬Q"), (7, 2, 5, "P ∨ Q"), (8, 6, 3, "¬P"), (9, 6, 4, "¬Q"), (10, 7, 8, "Q"), (11, 9, 10, "□")]
replay(Q9_CL, Q9_STEPS)
Q10A, Q10B, Q10C = ["¬P ∨ Q", "P", "¬Q"], ["¬Q ∨ P", "Q", "¬P"], ["¬P ∨ Q", "¬P ∨ R", "Q", "¬R"]
assert saturate(Q10A)[0] and saturate(Q10B)[0]
Q10C_REF, Q10C_SET = saturate(Q10C)
assert not Q10C_REF and cl("¬P") in Q10C_SET and len(Q10C_SET) == 5
assert all(ev(F(c), {"P": False, "Q": True, "R": False}) for c in Q10C)
# final exam 20 May 2026 Q2(b)
EXAM_KB = "((r ⇒ c) ∨ (b ⇒ c)) ∧ (¬(e ∧ a) ⇒ ¬(r ⇒ c)) ∧ (¬e ∧ ¬c)"
EXAM_CL = {1: "¬r ∨ ¬b ∨ c", 2: "e ∨ r", 3: "e ∨ ¬c", 4: "a ∨ r", 5: "a ∨ ¬c", 6: "¬e", 7: "¬c", 8: "b"}
assert equiv(EXAM_KB, " ∧ ".join("(" + EXAM_CL[k] + ")" for k in range(1, 8)))
EXAM_STEPS = [(9, 8, 1, "¬r ∨ c"), (10, 9, 7, "¬r"), (11, 2, 6, "r"), (12, 10, 11, "□")]
replay(EXAM_CL, EXAM_STEPS)
EXAM_MODELS = models([EXAM_KB], ["r", "b", "c", "e", "a"])
assert entails([EXAM_KB], "¬b") and len(EXAM_MODELS) == 2 and all(m["r"] and not m["b"] and not m["c"] and not m["e"] for m in EXAM_MODELS)
# practice P3
P3_CL = {1: "¬P ∨ Q", 2: "¬Q ∨ R", 3: "P ∨ S", 4: "¬S", 5: "¬R"}
P3_STEPS = [(6, 3, 4, "P"), (7, 1, 6, "Q"), (8, 2, 7, "R"), (9, 5, 8, "□")]
replay(P3_CL, P3_STEPS)
assert entails(["P ⇒ Q", "Q ⇒ R", "P ∨ S", "¬S"], "R")
# practice P2 (denying the antecedent)
P2_CM = countermodel(["p ⇒ q", "¬p"], "¬q"); assert P2_CM == {"p": False, "q": True}

# ================================================================ 14. unification
UNI = [("Knows(alice, arithmetic)", "Knows(x, arithmetic)", "{x/alice}", "slide"),
       ("Knows(alice, y)", "Knows(x, z)", "{x/alice, y/z}", "slide"),
       ("Knows(alice, y)", "Knows(bob, z)", "fail", "slide: alice ≠ bob"),
       ("Knows(alice, y)", "Knows(x, F(x))", "{x/alice, y/F(alice)}", "slide"),
       ("Knows(John, x)", "Knows(y, Mother(y))", "{y/John, x/Mother(John)}", "AIMA 9.2"),
       ("Knows(John, x)", "Knows(x, Elizabeth)", "fail", "AIMA: rename one x first, then {x/Elizabeth, x2/John}"),
       ("P(x, F(x))", "P(y, y)", "fail", "occurs check: y = F(y) has no finite solution")]
UNI_GOT = []
for a, b, want, _ in UNI:
    th = unify(pterm(a), pterm(b)); got = "fail" if th is None else thstr(th)
    assert got == want, (a, b, got, want); UNI_GOT.append(got)
assert thstr(unify(pterm("Knows(John, x)"), pterm("Knows(x2, Elizabeth)"))) == "{x2/John, x/Elizabeth}"
P5_UNI = [("P(x, F(y))", "P(A, F(B))"), ("P(x, x)", "P(A, B)"), ("Q(x, F(x))", "Q(y, y)"), ("Loves(x, G(x))", "Loves(H(y), z)")]
P5_GOT = [("fail" if unify(pterm(a), pterm(b)) is None else thstr(unify(pterm(a), pterm(b)))) for a, b in P5_UNI]
assert P5_GOT == ["{x/A, y/B}", "fail", "fail", "{x/H(y), z/G(H(y))}"]
# generalised modus ponens (AIMA's example): King(John), Greedy(y), King(x) ∧ Greedy(x) ⇒ Evil(x)
_g = unify(pterm("King(x)"), pterm("King(John)")); _g = unify(pterm("Greedy(x)"), pterm("Greedy(y)"), _g)
assert tstr(subst(pterm("Evil(x)"), _g)) == "Evil(John)"

# ================================================================ 15. FOL → CNF: Skolemisation preserves satisfiability (domain of 2)
D2 = [0, 1]
def phi(An, L):   # ∀x [∀y Animal(y) ⇒ Loves(x, y)] ⇒ [∃y Loves(y, x)]
    return all((not all((not An[y]) or L[(x, y)] for y in D2)) or any(L[(y, x)] for y in D2) for x in D2)
def psi(An, L, Fs, Gs):   # [Animal(F(x)) ∨ Loves(G(x), x)] ∧ [¬Loves(x, F(x)) ∨ Loves(G(x), x)]
    return all((An[Fs[x]] or L[(Gs[x], x)]) and ((not L[(x, Fs[x])]) or L[(Gs[x], x)]) for x in D2)
FUNS = [dict(zip(D2, v)) for v in product(D2, repeat=2)]
_n15 = 0
for an in product(TF, repeat=2):
    for lv in product(TF, repeat=4):
        L = dict(zip([(x, y) for x in D2 for y in D2], lv)); An = dict(zip(D2, an)); _n15 += 1
        assert phi(An, L) == any(psi(An, L, f, g) for f in FUNS for g in FUNS)
assert _n15 == 64

# ================================================================ 16-17. FOL resolution proofs
CUR = {1: "Animal(F(x)) ∨ Loves(G(x), x)", 2: "¬Loves(x, F(x)) ∨ Loves(G(x), x)", 3: "¬Loves(m, n) ∨ ¬Animal(z) ∨ ¬Kills(n, z)",
       4: "Kills(Jack, Tuna) ∨ Kills(Curiosity, Tuna)", 5: "¬Animal(w) ∨ Loves(Jack, w)", 6: "¬Cat(t) ∨ Animal(t)", 7: "Cat(Tuna)",
       8: "¬Kills(Curiosity, Tuna)"}
CUR_STEPS = [(9, 4, 8, "Kills(Jack, Tuna)", ""), (10, 6, 7, "Animal(Tuna)", "{t/Tuna}"),
             (11, 3, 10, "¬Loves(m, n) ∨ ¬Kills(n, Tuna)", "{z/Tuna}"), (12, 9, 11, "¬Loves(m, Jack)", "{n/Jack}"),
             (13, 2, 5, "¬Animal(F(Jack)) ∨ Loves(G(Jack), Jack)", "{x/Jack, w/F(Jack)}"),
             (14, 1, 13, "Loves(G(Jack), Jack)", "{x/Jack}"), (15, 12, 14, "□", "{m/G(Jack)}")]
_, CUR_GOT = freplay(CUR, CUR_STEPS)
CT = {"1a-c": "SciFi(StarTrek), SciFi(StarWars), SciFi(Matrix)", 2: "¬Student(x) ∨ Loves(x, StarTrek) ∨ Loves(x, StarWars)",
      "3a": "Student(S1)", "3b": "¬Loves(S1, StarTrek)", 4: "¬Student(x) ∨ ¬Loves(x, StarTrek) ∨ Loves(x, Matrix)",
      "5a": "¬Student(x) ∨ SciFi(F(x))", "5b": "¬Student(x) ∨ Loves(x, F(x))", 6: "¬Student(y) ∨ ¬Loves(y, StarWars)"}
CT_STEPS = [(7, 6, 2, "¬Student(x) ∨ Loves(x, StarTrek)", "{y/x}"), (8, 7, "3a", "Loves(S1, StarTrek)", "{x/S1}"), (9, 8, "3b", "□", "")]
_, CT_GOT = freplay({k: v for k, v in CT.items() if k != "1a-c"}, CT_STEPS)
RAVI = {1: "¬Food(x) ∨ Likes(Ravi, x)", 2: "¬Eats(y, z) ∨ Killed(y) ∨ Food(z)", 3: "Eats(Ajay, Peanuts)", 4: "Alive(Ajay)",
        5: "¬Alive(m) ∨ ¬Killed(m)", 6: "¬Likes(Ravi, Peanuts)"}
RAVI_STEPS = [(7, 6, 1, "¬Food(Peanuts)", "{x/Peanuts}"), (8, 7, 2, "¬Eats(y, Peanuts) ∨ Killed(y)", "{z/Peanuts}"),
              (9, 8, 3, "Killed(Ajay)", "{y/Ajay}"), (10, 9, 5, "¬Alive(Ajay)", "{m/Ajay}"), (11, 10, 4, "□", "")]
_, RAVI_GOT = freplay(RAVI, RAVI_STEPS)
HORSE = {1: "¬Horse(x) ∨ ¬Dog(y) ∨ Faster(x, y)", "2a": "Greyhound(G)", "2b": "¬Rabbit(z) ∨ Faster(G, z)", 3: "¬Greyhound(w) ∨ Dog(w)",
         4: "¬Faster(m, n) ∨ ¬Faster(n, t) ∨ Faster(m, t)", 5: "Horse(Harry)", 6: "Rabbit(Ralph)", 7: "¬Faster(Harry, Ralph)"}
HORSE_STEPS = [(8, 7, 4, "¬Faster(Harry, n) ∨ ¬Faster(n, Ralph)", "{m/Harry, t/Ralph}"),
               (9, 8, "2b", "¬Faster(Harry, G) ∨ ¬Rabbit(Ralph)", "{n/G, z/Ralph}"), (10, 9, 6, "¬Faster(Harry, G)", ""),
               (11, 10, 1, "¬Horse(Harry) ∨ ¬Dog(G)", "{x/Harry, y/G}"), (12, 11, 5, "¬Dog(G)", ""), (13, 12, 3, "¬Greyhound(G)", "{w/G}"),
               (14, 13, "2a", "□", "")]
_, HORSE_GOT = freplay(HORSE, HORSE_STEPS)
MARCUS = {1: "Person(Marcus)", 2: "Pompeian(Marcus)", 3: "¬Pompeian(x) ∨ Roman(x)", 4: "Ruler(Caesar)",
          5: "¬Roman(x) ∨ Loyalto(x, Caesar) ∨ Hate(x, Caesar)", 6: "Loyalto(x, F(x))",
          7: "¬Person(x) ∨ ¬Ruler(y) ∨ ¬Tryassassinate(x, y) ∨ ¬Loyalto(x, y)", 8: "Tryassassinate(Marcus, Caesar)", 9: "¬Hate(Marcus, Caesar)"}
MARCUS_STEPS = [(10, 9, 5, "¬Roman(Marcus) ∨ Loyalto(Marcus, Caesar)", "{x/Marcus}"), (11, 10, 3, "¬Pompeian(Marcus) ∨ Loyalto(Marcus, Caesar)", "{x/Marcus}"),
                (12, 11, 2, "Loyalto(Marcus, Caesar)", ""),
                (13, 12, 7, "¬Person(Marcus) ∨ ¬Ruler(Caesar) ∨ ¬Tryassassinate(Marcus, Caesar)", "{x/Marcus, y/Caesar}"),
                (14, 13, 1, "¬Ruler(Caesar) ∨ ¬Tryassassinate(Marcus, Caesar)", ""), (15, 14, 4, "¬Tryassassinate(Marcus, Caesar)", ""),
                (16, 15, 8, "□", "")]
_, MARCUS_GOT = freplay(MARCUS, MARCUS_STEPS)
FAM = {1: "Father(Tom, Jane)", 2: "Father(Bob, Anne)", 3: "¬Father(x, y) ∨ Parent(x, y)", 4: "¬Parent(z, Jane) ∨ Ans(z)"}
FAM_STEPS = [(5, 4, 3, "¬Father(x, Jane) ∨ Ans(x)", "{z/x, y/Jane}"), (6, 5, 1, "Ans(Tom)", "{x/Tom}")]
_, FAM_GOT = freplay(FAM, FAM_STEPS)
P6 = {1: "¬Dog(x) ∨ Bark(x)", 2: "Dog(Fido)", 3: "¬Bark(y) ∨ Noisy(y)", 4: "¬Noisy(Fido)"}
P6_STEPS = [(5, 4, 3, "¬Bark(Fido)", "{y/Fido}"), (6, 5, 1, "¬Dog(Fido)", "{x/Fido}"), (7, 6, 2, "□", "")]
_, P6_GOT = freplay(P6, P6_STEPS)
# Hoofers club (Tutorial 5 Q1(b)), propositionalised: in every model Ellen is a climber and not a skier
PPL, THG = ["Tony", "ShiKuo", "Ellen"], ["Rain", "Snow"]
HSYM = [f"S_{p}" for p in PPL] + [f"M_{p}" for p in PPL] + [f"L_{p}_{t}" for p in PPL for t in THG]
def hoof(e):
    return all((e[f"S_{p}"] or e[f"M_{p}"]) and ((not e[f"M_{p}"]) or not e[f"L_{p}_Rain"]) and ((not e[f"S_{p}"]) or e[f"L_{p}_Snow"]) for p in PPL) \
        and all(((not e[f"L_Ellen_{t}"]) or not e[f"L_Tony_{t}"]) and (e[f"L_Tony_{t}"] or e[f"L_Ellen_{t}"]) for t in THG) \
        and e["L_Tony_Rain"] and e["L_Tony_Snow"]
HOOF_M = [e for e in envs(HSYM) if hoof(e)]
assert len(HOOF_M) == 5 and all(e["M_Ellen"] and not e["S_Ellen"] for e in HOOF_M)
assert any(e["M_ShiKuo"] and not e["S_ShiKuo"] for e in HOOF_M) and not all(e["M_ShiKuo"] and not e["S_ShiKuo"] for e in HOOF_M)

# ================================================================ 18. production system and certainty factors
ZOO = [("R1", ["hair"], "mammal"), ("R2", ["gives milk"], "mammal"), ("R3", ["feathers"], "bird"),
       ("R4", ["mammal", "eats meat"], "carnivore"), ("R5", ["mammal", "pointed teeth", "claws"], "carnivore"),
       ("R6", ["carnivore", "tawny", "dark spots"], "cheetah"), ("R7", ["carnivore", "tawny", "black stripes"], "tiger"),
       ("R8", ["mammal", "hoofs"], "ungulate")]
ZOO_WM = ["hair", "gives milk", "eats meat", "pointed teeth", "claws", "tawny", "black stripes"]
def run_ps(rules, wm):
    wm, fired, cycles = list(wm), set(), []
    while True:
        cs = [r for r in rules if r[0] not in fired and r[2] not in wm and all(c in wm for c in r[1])]
        if not cs: break
        pick = sorted(cs, key=lambda r: (-len(r[1]), rules.index(r)))[0]      # specificity, then rule order
        fired.add(pick[0]); wm.append(pick[2]); cycles.append(([r[0] for r in cs], pick[0], pick[2]))
    return cycles, wm
ZOO_CYC, ZOO_END = run_ps(ZOO, ZOO_WM)
assert [(c, p) for c, p, _ in ZOO_CYC] == [(["R1", "R2"], "R1"), (["R4", "R5"], "R5"), (["R7"], "R7")] and "tiger" in ZOO_END
def cf_rule(cf, prem): return cf * min(prem)
def cf_comb(a, b):
    if a >= 0 and b >= 0: return a + b * (1 - a)
    if a < 0 and b < 0: return a + b * (1 + a)
    return (a + b) / (1 - min(abs(a), abs(b)))
CF1 = cf_rule(0.7, [0.8, 0.6]); CF2 = 0.5; CFC = cf_comb(CF1, CF2)
assert abs(CF1 - 0.42) < 1e-12 and abs(CFC - 0.71) < 1e-12
P7A = cf_comb(0.6, 0.5); P7B = cf_rule(0.9, [0.7, 0.4]); P7C = cf_comb(0.6, -0.4)
assert abs(P7A - 0.8) < 1e-12 and abs(P7B - 0.36) < 1e-12 and abs(P7C - 1 / 3) < 1e-12

# ================================================================ figures
def tree_fig():
    d = Drawing(W, 196)
    def node(x, y, t, col=colors.black): d.add(S(t, x, y, 9, col, "Sym"))
    def edge(x1, y1, x2, y2): d.add(Line(x1, y1, x2, y2, strokeColor=GREY, strokeWidth=0.9))
    # left: modus tollens is valid (all branches close)
    cx = 120
    d.add(S("Valid: P ⇒ Q, ¬Q ∴ ¬P", cx, 184, 9, NAVY, "Sym-B"))
    for k, (t, note) in enumerate([("P ⇒ Q", "premise"), ("¬Q", "premise"), ("¬¬P", "negated conclusion"), ("P", "α: from ¬¬P")]):
        node(cx, 164 - k * 16, t); d.add(S(note, cx + 40, 164 - k * 16, 7.2, GREY, "Body-I", "start"))
    edge(cx, 108, cx - 40, 86); edge(cx, 108, cx + 40, 86)
    node(cx - 40, 74, "¬P"); node(cx + 40, 74, "Q"); d.add(S("β: split P ⇒ Q", cx + 30, 100, 7.2, GREY, "Sym", "start"))
    node(cx - 40, 56, "✗", RED); node(cx + 40, 56, "✗", RED)
    d.add(S("¬P vs P", cx - 40, 44, 7, RED)); d.add(S("Q vs ¬Q", cx + 40, 44, 7, RED))
    d.add(S("every branch closes: no countermodel, the argument is valid", cx, 22, 7.8, GREEN, "Body-B"))
    # right: affirming the consequent is invalid (an open branch)
    cx = 380
    d.add(S("Invalid: P ⇒ Q, Q ∴ P", cx, 184, 9, NAVY, "Sym-B"))
    for k, (t, note) in enumerate([("P ⇒ Q", "premise"), ("Q", "premise"), ("¬P", "negated conclusion")]):
        node(cx, 164 - k * 16, t); d.add(S(note, cx + 40, 164 - k * 16, 7.2, GREY, "Body-I", "start"))
    edge(cx, 124, cx - 40, 102); edge(cx, 124, cx + 40, 102)
    node(cx - 40, 90, "¬P"); node(cx + 40, 90, "Q")
    node(cx - 40, 72, "○", GREEN); node(cx + 40, 72, "○", GREEN)
    d.add(S("open: read off P = F, Q = T", cx, 44, 7.8, GREEN, "Body-B"))
    d.add(S("the open branch is a countermodel: the argument is invalid", cx, 22, 7.8, RED, "Body-B"))
    d.add(Line(W / 2, 14, W / 2, 190, strokeColor=RULE, strokeWidth=0.8))
    return d

def andor_fig():
    d = Drawing(W, 172)
    pos = {"Q": (250, 156), "P": (250, 116), "M": (190, 72), "L": (310, 72), "A": (250, 14), "B": (370, 14)}
    rules = {1: ((250, 136), ["P"], "Q"), 2: ((250, 94), ["L", "M"], "P"), 3: ((250, 48), ["B", "L"], "M"),
             4: ((362, 100), ["A", "P"], "L"), 5: ((310, 40), ["A", "B"], "L")}
    for n, ((x, y), body, head) in rules.items():
        for b in body:
            bx, by = pos[b]; d.add(Line(bx, by, x, y, strokeColor=HexColor("#8DA2BB"), strokeWidth=1))
        hx, hy = pos[head]; arrow(d, x, y, hx + (hx - x) * -0.0, hy - 9 if hy > y else hy + 9, col=TEAL, w=1.1, head=5)
        d.add(Rect(x - 9, y - 6, 18, 12, rx=2, ry=2, fillColor=HexColor("#FFF5E0"), strokeColor=AMBER, strokeWidth=0.9))
        d.add(S(str(n), x, y - 3, 7.4, AMBER, "Body-B"))
    for a, (x, y) in pos.items():
        fact = a in FC_FACTS
        d.add(Circle(x, y, 9, fillColor=PALEG if fact else LIGHT, strokeColor=GREEN if fact else NAVY, strokeWidth=1.1))
        d.add(S(a, x, y - 3, 8.5, colors.black, "Body-B"))
    tx = 20
    for k, t in enumerate(["Rules (lecture)", "1  P ⇒ Q", "2  L ∧ M ⇒ P", "3  B ∧ L ⇒ M", "4  A ∧ P ⇒ L", "5  A ∧ B ⇒ L", "6  A    7  B"]):
        d.add(S(t, tx, 150 - k * 14, 8.4 if k else 8.8, NAVY if k == 0 else colors.black, "Body-B" if k == 0 else "Sym", "start"))
    d.add(S("circle = symbol (green = given fact)", 20, 40, 7.4, GREY, "Body-I", "start"))
    d.add(S("box = rule: needs ALL its premises (AND)", 20, 28, 7.4, GREY, "Body-I", "start"))
    d.add(S("Rule 4 makes a loop: L needs P, P needs L.", 440, 60, 7.6, RED, "Body-I"))
    d.add(S("Forward chaining must use rule 5 first.", 440, 48, 7.6, RED, "Body-I"))
    return d

def res_tree_fig():
    d = Drawing(W, 120)
    pos = {1: (70, 100), 2: (190, 100), 3: (310, 100), 4: (430, 100), 5: (250, 64), 6: (160, 34), 7: (300, 8)}
    lab = {1: "A ∨ B", 2: "¬B ∨ C", 3: "¬C", 4: "¬A   (negated query)", 5: "¬B", 6: "A", 7: "□  (empty clause)"}
    for n, i, j, _ in EX1_STEPS:
        for k in (i, j):
            d.add(Line(pos[k][0], pos[k][1] - 4, pos[n][0], pos[n][1] + 11, strokeColor=HexColor("#8DA2BB"), strokeWidth=1))
    for k, (x, y) in pos.items():
        w = 64 if k != 4 and k != 7 else 112
        fill = PALER if k == 4 else (PALEG if k == 7 else (LIGHT if k < 5 else HexColor("#FFF5E0")))
        d.add(Rect(x - w / 2, y - 4, w, 15, rx=3, ry=3, fillColor=fill, strokeColor=NAVY if k < 5 else AMBER, strokeWidth=0.8))
        d.add(S(f"{k}. {lab[k]}", x, y, 8.2, colors.black, "Sym"))
    return d

def es_fig():
    d = Drawing(W, 172)
    rbox(d, 6, 118, 92, 40, HexColor("#E8F4EA"), GREEN, ["Domain expert", "(e.g. a doctor)"])
    rbox(d, 6, 40, 92, 40, HexColor("#E8F4EA"), GREEN, ["User", "(asks, answers)"])
    rbox(d, 132, 118, 104, 40, HexColor("#FFF5E0"), AMBER, ["Knowledge", "engineer"])
    rbox(d, 132, 40, 104, 40, LIGHT, NAVY, ["User interface", "+ explanation (WHY/HOW)"])
    rbox(d, 272, 62, 112, 70, PALEP, PINK, ["Inference engine", "match → resolve", "conflicts → act", "(forward / backward)"])
    rbox(d, 412, 118, 90, 40, LIGHT, NAVY, ["Knowledge base", "IF-THEN rules"])
    rbox(d, 412, 40, 90, 40, LIGHT, NAVY, ["Working memory", "facts of this case"])
    arrow(d, 98, 138, 132, 138, col=GREEN); arrow(d, 236, 146, 412, 146, col=AMBER)
    d.add(S("writes rules", 324, 150, 7.2, AMBER, "Body-I"))
    arrow(d, 98, 62, 132, 62, col=GREEN); arrow(d, 132, 54, 98, 54, col=GREEN)
    arrow(d, 236, 66, 272, 92, col=NAVY); arrow(d, 272, 84, 236, 58, col=NAVY)
    arrow(d, 384, 128, 412, 128, col=PINK); arrow(d, 412, 122, 384, 122, col=PINK)
    arrow(d, 384, 76, 412, 76, col=PINK); arrow(d, 412, 68, 384, 68, col=PINK)
    d.add(S("the engine is domain-independent: swap the KB to get a new expert system (an \"expert-system shell\")", W / 2, 14, 7.8, GREY, "Body-I"))
    return d

# ================================================================ document
doc = make_doc(OUT, "Week 8  ·  Logical reasoning", "Week 8: Inference, Resolution and Expert Systems - Revision notes",
               "ICT 2210Y(3) revision notes: model checking, inference rules, resolution, chaining, unification, FOL resolution, expert systems")
S_ = []
S_ += [Cover("ICT 2210Y(3)  ·  SEMESTER 1  ·  WEEK 8", "Inference, Resolution", "and Expert Systems",
             "Proving things from a KB: rules, resolution, chaining, unification, production systems",
             "Sources: AI_logic and AI_logic_II_m (B Durgahee), Orion Ch03-04, Tutorials 4-5, Lab 6, past papers, AIMA 7-9"),
       Spacer(1, 10)]
S_.append(P("<b>Learning outcomes for this week</b> (from the module catalogue):", BODY))
S_ += bullets([f"{BOX} <b>Convert a logic statement into clausal form</b> (CNF), propositional and first-order (with Skolemisation).",
               f"{BOX} <b>Apply resolution to a set of logic statements to answer a query</b>: add the negated query, derive □.",
               f"{BOX} <b>Use inference rules, forward and backward chaining</b>, and explain how a <b>rule-based expert system</b> works.",
               f"{BOX} <b>Unify</b> first-order literals and run a first-order resolution proof."])
S_.append(Spacer(1, 2))
S_.append(P("<b>How the boxes work</b>", H3))
S_ += [legend_table(), Spacer(1, 8)]
TOC = [("1", "Inference: model checking vs theorem proving"), ("2", "Model checking (lecture, Lab 6 harry.py)"),
       ("3", "Theorem proving as search"), ("4", "Rules of inference, and two fallacies"),
       ("5", "Natural-deduction proofs (Orion, Tutorial 4 Q5-Q8)"), ("6", "Conditional proof and truth trees"),
       ("7", "Forward chaining"), ("8", "Backward chaining, and the comparison"),
       ("9", "Resolution: the rule and refutation"), ("10", "Resolution in the Wumpus world"),
       ("11", "The Und / Gt / Party exercise, solved"), ("12", "Tutorial 4: CNF Q3.2, resolution Q9-Q10"),
       ("13", "Final exam 2026 Q2(b), worked"), ("14", "First-order inference: substitution, unification"),
       ("15", "First-order CNF and Skolemisation"), ("16", "The Curiosity problem, start to finish"),
       ("17", "Class test Q2(ii) and Tutorial 5 proofs"), ("18", "Rule-based expert systems"),
       ("19", "Lab 6: model checking in Python, Clue"), ("20", "Exam technique"),
       ("21", "Revision questions"), ("22", "Practice problems (answers after)"), ("23", "One-page summary")]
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
S_.append(box("exam", "Why this week matters", "Resolution has been examined every time: a <b>10-mark FOL resolution proof</b> in the 2025 class test (Q2(ii), "
              "section 17) and a <b>6-mark propositional resolution proof</b> in the 2026 final (Q2(b), section 13). Both expect CNF first, the "
              "negated query added, then numbered \"Res i &amp; j\" steps down to the empty clause □."))

# ---------------------------------------------------------------- 1
S_ += section(1, "Inference: two ways to show entailment", "AI_logic slides  ·  AIMA 7.4-7.5")
S_.append(P("<b>Inference</b> derives new sentences from old ones; a <b>proof</b> demonstrates entailment. The lecture gives two families of method:"))
S_.append(table([["", "Model checking", "Theorem proving"],
                 ["Idea", "enumerate models; check α in every model of KB", "apply inference rules to sentences; never look at models"],
                 ["Works on", "truth values (semantics, ⊨)", "symbols (syntax, ⊢)"],
                 ["Cost", "2<super>n</super> rows: hopeless for large n", "can be short even with thousands of symbols"],
                 ["Examples", "truth tables, TT-ENTAILS, Lab 6's check_all, SAT solvers (DPLL)", "natural deduction, resolution, forward/backward chaining"]],
                [70, 210, W - 280]))
S_.append(Spacer(1, 6))
S_.append(box("deeper", "Go deeper: the logic behind it  ·  sound, complete, and why resolution is the star", [
    "A procedure is <b>sound</b> if everything it derives is entailed, and <b>complete</b> if it can derive everything that is entailed. "
    "Each rule in section 4 is sound because (premises) ⇒ (conclusion) is a tautology: this file checks all of them.",
    "A handful of rules like modus ponens is sound but <b>not complete</b>. <b>Resolution</b> alone is <b>refutation-complete</b>: if KB ⊨ α, resolution "
    "on CNF(KB ∧ ¬α) will reach □ (the ground resolution theorem; Robinson 1965 for FOL). That one rule replaces the whole table of section 4, "
    "which is why machines use it. Forward and backward chaining are complete only for <b>definite (Horn) clauses</b>, but run in linear time."]))

# ---------------------------------------------------------------- 2
S_ += section(2, "Model checking", "AI_logic slides  ·  Lab 6")
S_.append(P("KB ⊨ α if α is true in <b>every</b> model in which the KB is true. The lecture's example: KB = {(P ∧ ¬Q) ⇒ R, P, ¬Q}, query R."))
S_.append(KeepTogether([tt_flow(["P", "Q", "R"], [("(P ∧ ¬Q) ⇒ R", "P ∧ ¬Q ⇒ R"), ("P", "P"), ("¬Q", "¬Q"), ("KB", "(P ∧ ¬Q ⇒ R) ∧ P ∧ ¬Q"), ("query R", "R")],
                                hl=MC_KB, cw=[42] * 3 + [(W - 126) / 5] * 5),
                        P("Table 1. The KB is true in one row only (shaded), and R is true there, so KB ⊨ R.", CAP)]))
S_.append(P("<b>Lab 6, harry.py</b>: rain = it rained, hagrid = Harry visited Hagrid, dumbledore = Harry visited Dumbledore. "
            "KB = (¬rain ⇒ hagrid) ∧ (hagrid ∨ dumbledore) ∧ ¬(hagrid ∧ dumbledore) ∧ dumbledore."))
S_.append(KeepTogether([tt_flow(HA, [(h, h) for h in HARRY] + [("KB", " ∧ ".join("(" + h + ")" for h in HARRY))], hl=HARRY,
                                cw=[52] * 3 + [(W - 156) / 5] * 5),
                        P("Table 2. One model: dumbledore = T, hagrid = F, rain = T. So KB ⊨ rain and KB ⊨ ¬hagrid "
                          "(\"it rained, and Harry did not visit Hagrid\").", CAP)]))
S_.append(box("tip", "The same answer by hand (the lab's Task 1)", "dumbledore and ¬(hagrid ∧ dumbledore) give ¬hagrid (De Morgan + D.S.). "
              "Then ¬rain ⇒ hagrid with ¬hagrid gives ¬¬rain = rain (Modus Tollens). Model checking and rules agree, as soundness and completeness promise."))

# ---------------------------------------------------------------- 3
S_ += section(3, "Theorem proving as search", "AI_logic slides")
S_.append(P("Finding a proof is a search problem (week 3), so every search algorithm and heuristic applies:"))
S_.append(table([["Search component", "In theorem proving"],
                 ["Initial state", "the starting knowledge base"], ["Actions", "the inference rules (apply one to some sentences)"],
                 ["Transition model", "the new KB = old KB + the derived sentence"], ["Goal test", "does the KB contain the statement to prove?"],
                 ["Path cost", "the number of steps in the proof"]], [130, W - 130]))
S_.append(Spacer(1, 6))
S_.append(box("beyond", "Why this view helps (AIMA 7.5)", "Inference is <b>monotonic</b>: adding a sentence to the KB never removes an entailment, so "
              "a rule can be applied whenever its premises are present. Proofs can also ignore irrelevant sentences: however many facts the KB "
              "holds, a proof touches only what it needs. That is the advantage over a 2<super>n</super> truth table."))

# ---------------------------------------------------------------- 4
S_ += section(4, "Rules of inference", "rules table image  ·  Orion Ch03  ·  AI_logic slides")
S_.append(P("Each rule is <b>sound</b> because the matching tautology holds in every row. All eight were checked by truth table."))
S_.append(KeepTogether([table([["Rule (premises ∴ conclusion)", "Tautology that justifies it", "Name"]] + [list(r) for r in RULES],
                              [150, 200, W - 350]),
                        P("Table 3. The rules-of-inference table, with Modus Tollens corrected.", CAP)]))
S_.append(box("warn", "The table image misprints Modus Tollens", "It prints the tautology as ((p → q) ∧ ¬q) ⇒ <b>¬q</b>. That is a tautology, but a useless one: "
              "the conclusion just repeats a premise. It should be <b>((p → q) ∧ ¬q) ⇒ ¬p</b>, which matches the image's own Rule column (∴ ¬p). "
              "The image also mixes → (inside) and ⇒ (main implication)."))
S_.append(table([["More rules (Orion, lecture)", "Name"]] + [[a, b] for a, b, _, _ in EXTRA_RULES], [230, W - 230], head_color=TEAL))
S_.append(Spacer(1, 6))
S_.append(KeepTogether([table([["Fallacy (NOT a rule)", "Form", "Countermodel (computed)"]] +
                              [[n, f, show(cm) + ": both premises T, conclusion F"] for (n, f, _, _), cm in zip(FALL, FALL_CM)],
                              [130, 140, W - 270], head_color=RED),
                        P("Table 4. From p ⇒ q and q nothing follows; from p ⇒ q and ¬p nothing follows.", CAP)]))
S_.append(box("lect", "The lecture's examples, Harry Potter style", [
    "<b>M.P.</b>: \"If it is raining, Harry is inside. It is raining. ∴ Harry is inside.\"  <b>And-elimination (Simp.)</b>: \"Harry is friends with Ron "
    "and Hermione ∴ Harry is friends with Hermione.\"  <b>Double negation</b>: \"It is not true that Harry did not pass ∴ Harry passed.\"",
    "<b>Implication elimination</b>: \"If it is raining, Harry is inside\" ≡ \"it is not raining or Harry is inside\". <b>Biconditional elimination</b>, "
    "<b>De Morgan</b> and <b>distributivity</b> come from the equivalence laws of week 7: every equivalence gives two rules, one each way."]))

# ---------------------------------------------------------------- 5
S_ += section(5, "Natural-deduction proofs", "Orion Ch03  ·  Tutorial 4 Q5-Q8")
S_.append(P("Format: numbered lines; premises first; each new line cites its <b>rule and line numbers</b>. This file checks every derived line: "
            "it must be entailed by the lines it cites (a deliberately wrong \"M.P.\" from p ⇒ q and q is rejected)."))
hw = W / 2 - 6
S_.append((pair(proof_table("Orion lecture proof: derive E", PR_ORION, hw), proof_table("Tutorial 4 Q5 (password KB): derive ¬S", PR_Q5, hw, TEAL))))
S_.append(P("Q5 key: P = correct password given, O = open-area access, R = restricted-area access, S = can read sensitive data.", TINY))
S_.append(Spacer(1, 4))
S_.append((pair(proof_table("Tutorial 4 Q6: derive t", PR_Q6, hw, TEAL), proof_table("Tutorial 4 Q7: derive s ∨ t", PR_Q7, hw, TEAL))))
S_.append(Spacer(1, 6))
S_.append((pair(proof_table("Tutorial 4 Q8: derive v", PR_Q8, hw, TEAL),
                            [P("<b>How to find the proof</b>", H3)] + bullets([
                                "<b>Take conjunctions apart first</b> (Simp.).",
                                "<b>Work backwards from the goal</b>: v appears only in u ⇒ v, so you need u ⇒ v, so you need q (line 6), so you need p (line 1), "
                                "so from p ∨ r you need ¬r, so from r ⇒ s you need ¬s, which s ⇒ t and ¬t give. Then write it forwards.",
                                "<b>¬ of a consequent → M.T.</b>; <b>¬ of one disjunct → D.S.</b>; <b>¬(A ∧ B) → DeM.</b> first.",
                                "Never use a fallacy: from p ⇒ q and q nothing follows."], st("pb", parent=BUL, fontSize=8.6, leading=11)))))

# ---------------------------------------------------------------- 6
S_ += section(6, "Conditional proof and truth trees", "Orion Ch03-04")
S_.append((pair(proof_table("Conditional proof: P ⇒ Q, Q ⇒ R ⊢ P ⇒ R", PR_CP, hw, PURPLE),
                            [P("<b>Conditional proof (C.P.)</b>: to prove A ⇒ B, <b>assume A</b>, derive B, then <b>discharge</b> the assumption and write A ⇒ B. "
                               "Lines inside the assumption (3-5) cannot be cited after the discharge. This is exactly the deduction theorem of week 7: "
                               "KB ∧ A ⊢ B gives KB ⊢ A ⇒ B.", BODY)])))
S_.append(Spacer(1, 4))
S_.append(P("<b>Truth trees</b> (Beth, Hintikka 1955; α/β names from Smullyan) search for a countermodel. <b>α rules stack</b> (¬¬P, P ∧ Q, ¬(P ∨ Q), ¬(P ⇒ Q)); "
            "<b>β rules split</b> (P ∨ Q, ¬(P ∧ Q), P ⇒ Q, P ⇔ Q, ¬(P ⇔ Q)). Apply all α rules before any β. A branch with P and ¬P <b>closes</b> (✗); "
            "an <b>open</b> branch (○) is a model. To test an argument, start from the premises plus the <b>negated conclusion</b>."))
S_.append(fig(tree_fig(), "Figure 1. Two trees, both checked against truth tables. Closed everywhere = valid; an open branch = a countermodel."))
S_.append(KeepTogether(table([["To show ...", "start the tree from", "it holds when"],
                 ["A is satisfiable", "A", "some branch stays open"], ["A is valid", "¬A", "every branch closes"],
                 ["A ≡ B", "¬(A ⇔ B)", "every branch closes"], ["premises ∴ C is valid", "premises and ¬C", "every branch closes"]],
                [130, 130, W - 260], head_color=PURPLE)))
S_.append(Spacer(1, 6))
S_.append(box("exam", "A complete truth-tree answer has four parts", "The root, the tree (one rule per step, ¬¬P → P written as its own line), "
              "a mark under every branch (✗ or ○), and a verdict sentence that gives the countermodel if one exists."))

# ---------------------------------------------------------------- 7
S_ += section(7, "Forward chaining", "AI_logic slides  ·  AIMA 7.5.4")
S_.append(P("Forward chaining works on <b>definite clauses</b> (week 7: exactly one positive literal, i.e. body ⇒ head). It is <b>data-driven</b>: "
            "start from the known facts and fire any rule whose premises are all known (modus ponens), adding its head, until the query appears or "
            "nothing new can be added."))
S_.append(fig(andor_fig(), "Figure 2. The lecture's rules as an AND-OR graph (AIMA Fig 7.16 style)."))
FCROWS = [["Step", "Rule fired", "Because", "Known facts afterwards"]]
for k, (n, body, head, known) in enumerate(FC_TRACE, 1):
    FCROWS.append([str(k), f"{n}:  {' ∧ '.join(body)} ⇒ {head}", f"{', '.join(body)} all known", ", ".join(known)])
S_.append(KeepTogether([table(FCROWS, [30, 120, 120, W - 270]),
                        P("Table 5. Forward chaining on the lecture's rules, computed. Q is derived in 4 steps. Rule 4 never fires (L is already known).", CAP)]))
S_.append(box("deeper", "Go deeper: the logic behind it  ·  AIMA's agenda version runs in linear time", [
    "PL-FC-ENTAILS keeps, for each rule, a <b>count</b> of premises not yet known and an <b>agenda</b> of newly known symbols. Popping a symbol decrements "
    "the count of every rule it appears in; a rule whose count hits 0 adds its head to the agenda. Each symbol is processed once, so the work is "
    "linear in the size of the KB.",
    "It is sound (each step is modus ponens) and complete for definite clauses: at the end, every symbol not inferred can be set to false and the "
    "result is a model of the KB, so anything entailed must have been inferred."]))

# ---------------------------------------------------------------- 8
S_ += section(8, "Backward chaining", "AIMA 7.5.4  ·  one line in the slides")
S_.append(P("Backward chaining is <b>goal-driven</b>: to prove q, find a rule with head q and prove each premise in turn, recursively. A goal that is "
            "a known fact succeeds; a goal already on the stack is a loop and fails on that branch. The slides only name it; here it is on the same rules."))
BCROWS = [["Depth", "Goal", "What happens"]]
for dpt, g, what, ok in BC_TRACE:
    col = {True: GREEN, False: RED, None: colors.black}[ok]
    BCROWS.append([str(dpt), "&nbsp;" * (4 * dpt) + f"<b>{g}</b>", f'<font color="{col.hexval()}">{what}</font>'])
S_.append(KeepTogether([table(BCROWS, [36, 90, W - 126]),
                        P("Table 6. Backward chaining for Q, computed. Rule 4 (A ∧ P ⇒ L) is tried first for L and hits the loop on P; rule 5 succeeds.", CAP)]))
S_.append(table([["", "Forward chaining", "Backward chaining"],
                 ["Direction", "data-driven: facts → conclusions", "goal-driven: query → the facts it needs"],
                 ["Does work on", "everything derivable, relevant or not", "only what the query needs"],
                 ["Cost", "linear in the KB size", "often much less than linear in the KB size"],
                 ["Good for", "monitoring, reacting to new data (alarms, control)", "answering a question; diagnosis (MYCIN); Prolog"],
                 ["Danger", "derives many useless facts", "loops (needs a goal stack) and repeated sub-goals"]],
                [70, 210, W - 280]))
S_.append(Spacer(1, 4))

# ---------------------------------------------------------------- 9
S_ += section(9, "Resolution: the rule and refutation", "AI_logic slides  ·  AIMA 7.5.2")
S_.append(box("def", "The resolution rule", [
    "<b>Unit resolution</b>: P ∨ Q and ¬P give Q.  <b>Full resolution</b>: from P ∨ Q<sub>1</sub> ∨ ... ∨ Q<sub>n</sub> and ¬P ∨ R<sub>1</sub> ∨ ... ∨ R<sub>m</sub> "
    "derive Q<sub>1</sub> ∨ ... ∨ Q<sub>n</sub> ∨ R<sub>1</sub> ∨ ... ∨ R<sub>m</sub>: cancel one complementary pair, keep everything else, drop duplicates.",
    "Resolving P with ¬P leaves nothing: the <b>empty clause □</b>, which is False."]))
S_.append(box("def", "Resolution refutation (proof by contradiction)", [
    "To show KB ⊨ α: <b>1.</b> convert KB ∧ ¬α to CNF (week 7); <b>2.</b> number the clauses; <b>3.</b> resolve pairs and add each new clause; "
    "<b>4.</b> if □ appears, KB ∧ ¬α is unsatisfiable, so <b>KB ⊨ α</b>; if nothing new can be added, <b>KB ⊭ α</b>."]))
S_.append(P("<b>The lecture's example</b>: does (A ∨ B) ∧ (¬B ∨ C) ∧ ¬C entail A?"))
S_.append(KeepTogether([res_table(EX1, EX1_STEPS, {1: "KB", 2: "KB", 3: "KB", 4: "negated query ¬A"}),
                        Spacer(1, 4), res_tree_fig(),
                        P("Table 7 and Figure 3. The 7-line refutation (each step replayed by code) and its proof tree.", CAP)]))
S_.append(box("tip", "Three resolution habits that save marks", [
    "Resolve on <b>one</b> complementary pair at a time: P ∨ Q with ¬P ∨ ¬Q gives Q ∨ ¬Q (a useless tautology), <b>never</b> □.",
    "Prefer the <b>set-of-support</b> strategy: always use the negated query or a clause derived from it. Prefer <b>unit clauses</b> (one literal): "
    "they make the result shorter.",
    "Write \"n. clause  Res i &amp; j\" on every line, like the lecturer. Stop at □ and state the conclusion in words."]))

# ---------------------------------------------------------------- 10
S_ += section(10, "Resolution in the Wumpus world", "AI_logic slides  ·  AIMA Fig 7.13")
S_.append(P("KB: the CNF of B<sub>1,1</sub> ⇔ (P<sub>1,2</sub> ∨ P<sub>2,1</sub>) (week 7) plus the percept ¬B<sub>1,1</sub>. Query: ¬P<sub>1,2</sub>, so add P<sub>1,2</sub>."))
_wcl = {k: wn(v) for k, v in WUMPUS.items()}
S_.append(res_table(_wcl, [(n, i, j, wn(e)) for n, i, j, e in W_STEPS], {1: "KB", 2: "KB", 3: "KB", 4: "percept", 5: "negated query"}))
S_.append(Spacer(1, 4))
S_.append(box("warn", "The slide's resolution graph contains useless clauses", "Several resolvents on the slide are <b>tautologies</b>, e.g. clauses 2 and 3 "
              "resolved on P<sub>1,2</sub> give ¬B<sub>1,1</sub> ∨ P<sub>2,1</sub> ∨ B<sub>1,1</sub>, which is always true. They are legal but useless; "
              "the two-step proof above (set of support) is all you need."))

# ---------------------------------------------------------------- 11
S_ += section(11, "The Und / Gt / Party exercise, solved", "AI_logic slides  ·  set without an answer")
S_.append(P("Und = the students understood, Gt = I am a good teacher, Party = the students went to a party. "
            "KB = (¬Und ⇔ (¬Gt ∨ Party)) ∧ Und. Prove Gt."))
S_.append(P("<b>CNF.</b> With X = ¬Und and Y = ¬Gt ∨ Party, X ⇔ Y ≡ (¬X ∨ Y) ∧ (X ∨ ¬Y). ¬X ∨ Y = <b>Und ∨ ¬Gt ∨ Party</b>. "
            "X ∨ ¬Y = ¬Und ∨ (Gt ∧ ¬Party) = <b>(¬Und ∨ Gt) ∧ (¬Und ∨ ¬Party)</b> (De Morgan, distributivity). Checked equivalent to the KB."))
S_.append(res_table(UG_CL, UG_STEPS, {1: "KB", 2: "KB", 3: "KB", 4: "KB", 5: "negated query"}))
S_.append(Spacer(1, 4))
S_.append(P("So KB ⊨ Gt. The KB also entails ¬Party (resolve clauses 3 and 4): \"the students understood, so I am a good teacher and they did not party\"."))

# ---------------------------------------------------------------- 12
S_ += section(12, "Tutorial 4: CNF and resolution", "Tutorial 4 Q3.2, Q9, Q10")
S_.append(box("lect", "Q3.2: CNF of (q ⇒ p) ∧ (¬q ⇔ (p ∨ q))", [
    "Eliminate ⇔ and ⇒: (¬q ∨ p) ∧ (¬¬q ∨ p ∨ q) ∧ (¬(p ∨ q) ∨ ¬q)<br/>"
    "Double negation, De Morgan: (¬q ∨ p) ∧ (q ∨ p ∨ q) ∧ ((¬p ∧ ¬q) ∨ ¬q)<br/>"
    "Distribute: <b>(p ∨ ¬q) ∧ (p ∨ q) ∧ (¬p ∨ ¬q) ∧ ¬q</b>, which simplifies to <b>p ∧ ¬q</b>, the only model (checked)."]))
S_.append(P("<b>Q9.</b> Prove (P ∧ Q ⇒ R) ∧ (P ∨ Q ∨ R) ⇒ ((P ⇔ Q) ⇒ R) by resolution. Negate: the premises, plus P ⇔ Q, plus ¬R."))
S_.append(res_table(Q9_CL, Q9_STEPS, {1: "P ∧ Q ⇒ R", 2: "P ∨ Q ∨ R", 3: "P ⇒ Q (from P ⇔ Q)", 4: "Q ⇒ P (from P ⇔ Q)", 5: "¬R"}))
S_.append(Spacer(1, 4))
S_.append(KeepTogether([P("<b>Q10.</b> Three clause sets (KB plus negated query):"),
                        table([["", "Clauses", "Result (computed by saturation)"],
                               ["(a)", "¬P ∨ Q,  P,  ¬Q", "¬P, then □: <b>entailed</b>"],
                               ["(b)", "¬Q ∨ P,  Q,  ¬P  (a validity question: negate the formula)", "P, then □: <b>valid</b>"],
                               ["(c)", "¬P ∨ Q,  ¬P ∨ R,  Q,  ¬R", f"only ¬P is new ({len(Q10C_SET)} clauses at saturation), no □: <b>not entailed</b>; "
                                "countermodel P = F, Q = T, R = F"]], [24, 220, W - 244])]))
S_.append(Spacer(1, 6))

# ---------------------------------------------------------------- 13
S_ += section(13, "Final exam 2026 Q2(b), worked", "20 May 2026  ·  6 marks")
S_.append(P("KB = ((r ⇒ c) ∨ (b ⇒ c)) ∧ (¬(e ∧ a) ⇒ ¬(r ⇒ c)) ∧ (¬e ∧ ¬c). Query α = ¬b."))
S_ += bullets(["(r ⇒ c) ∨ (b ⇒ c) = ¬r ∨ c ∨ ¬b ∨ c = <b>¬r ∨ ¬b ∨ c</b> (clause 1).",
               "¬(e ∧ a) ⇒ ¬(r ⇒ c) = (e ∧ a) ∨ ¬(¬r ∨ c) = (e ∧ a) ∨ (r ∧ ¬c), distributed: <b>(e ∨ r) ∧ (e ∨ ¬c) ∧ (a ∨ r) ∧ (a ∨ ¬c)</b> (clauses 2-5).",
               "¬e ∧ ¬c gives clauses 6 and 7. The negated query ¬¬b = <b>b</b> is clause 8. (The CNF was checked equivalent to the KB.)"])
S_.append(res_table(EXAM_CL, EXAM_STEPS, {1: "KB", 2: "KB", 3: "KB", 4: "KB", 5: "KB", 6: "KB", 7: "KB", 8: "negated query"}))
S_.append(Spacer(1, 4))
S_.append(P(f"So <b>KB ⊨ ¬b</b>. Check by models: the KB has exactly {len(EXAM_MODELS)} models, both with r = T, b = F, c = F, e = F (a is free)."))

# ---------------------------------------------------------------- 14
S_ += section(14, "First-order inference and unification", "AI_logic_II_m  ·  AIMA 9.1-9.2")
S_.append(P("From P(alice) and ∀x P(x) ⇒ Q(x), plain modus ponens cannot fire: P(x) and P(alice) are different symbols. We need to find a "
            "<b>substitution</b> that makes them the same."))
S_.append(box("def", "Substitution and unification", [
    "<b>Subst</b>[θ, φ] replaces variables by terms: Subst[{x/alice}, P(x)] = P(alice); Subst[{x/alice, y/z}, P(x) ∧ K(x, y)] = P(alice) ∧ K(alice, z).",
    "<b>Unify</b>[p, q] = the <b>most general</b> θ with Subst[θ, p] = Subst[θ, q], or <b>fail</b>. Most general = commits to as little as possible "
    "(Knows(alice, y), Knows(x, z) gives {x/alice, y/z}, not {x/alice, y/bob, z/bob}).",
    "<b>Generalised modus ponens</b>: from p<sub>1</sub>', ..., p<sub>n</sub>' and (p<sub>1</sub> ∧ ... ∧ p<sub>n</sub> ⇒ q), infer Subst[θ, q] where θ unifies "
    "each p<sub>i</sub>' with p<sub>i</sub>. AIMA: King(John), Greedy(y), King(x) ∧ Greedy(x) ⇒ Evil(x) gives <b>Evil(John)</b> (checked)."]))
S_.append(KeepTogether([table([["p", "q", "Unify[p, q] (computed)", "Source / note"]] + [[a, b, g, n] for (a, b, _, n), g in zip(UNI, UNI_GOT)],
                              [110, 110, 120, W - 340]),
                        P("Table 8. Unification, with occurs check. The first four are the slide's examples; all match.", CAP)]))
S_.append(box("warn", "Slide typo", "The fourth example is printed \"{x/alice, y/F(alice))}\" with an extra closing bracket. It is {x/alice, y/F(alice)}."))
S_.append(box("tip", "How to unify by hand", [
    "Line the two literals up argument by argument, left to right. Same constant: fine. Different constants: <b>fail</b>. Variable vs term: bind it, "
    "then <b>apply the binding to everything after</b>. Never bind x to a term that contains x (occurs check).",
    "<b>Standardise apart</b> first: two clauses that both use x are about different x's. Rename one (x2) before unifying, as in the AIMA row."]))

# ---------------------------------------------------------------- 15
S_ += section(15, "First-order CNF and Skolemisation", "AI_logic_II_m slides  ·  AIMA 9.5.1")
S_.append(P("The slide's example: \"Everyone who loves all animals is loved by someone\", ∀x [∀y Animal(y) ⇒ Loves(x, y)] ⇒ [∃y Loves(y, x)]."))
CNF6 = [["Step", "Result"],
        ["1. Eliminate ⇒", "∀x ¬[∀y ¬Animal(y) ∨ Loves(x, y)] ∨ [∃y Loves(y, x)]"],
        ["2. Move ¬ inwards  (¬∀ = ∃¬)", "∀x [∃y ¬(¬Animal(y) ∨ Loves(x, y))] ∨ [∃y Loves(y, x)]  =  ∀x [∃y Animal(y) ∧ ¬Loves(x, y)] ∨ [∃y Loves(y, x)]"],
        ["3. Standardise variables", "∀x [∃y Animal(y) ∧ ¬Loves(x, y)] ∨ [∃z Loves(z, x)]"],
        ["4. Skolemise", "∀x [Animal(F(x)) ∧ ¬Loves(x, F(x))] ∨ [Loves(G(x), x)]"],
        ["5. Drop ∀", "[Animal(F(x)) ∧ ¬Loves(x, F(x))] ∨ Loves(G(x), x)"],
        ["6. Distribute ∨ over ∧", "<b>[Animal(F(x)) ∨ Loves(G(x), x)] ∧ [¬Loves(x, F(x)) ∨ Loves(G(x), x)]</b>"]]
S_.append(KeepTogether([table(CNF6, [130, W - 130]), P("Table 9. The six FOL CNF steps. Steps 1, 2 and 6 are the propositional ones of week 7.", CAP)]))
S_.append(box("def", "Skolemisation", [
    "Replace each ∃ variable by a new <b>Skolem function</b> of the ∀ variables it lies inside: \"the animal x does not love\" becomes F(x), "
    "\"the one who loves x\" becomes G(x). With no enclosing ∀, it is a <b>Skolem constant</b>: ∃x Crown(x) ∧ OnHead(x, John) becomes Crown(C1) ∧ OnHead(C1, John).",
    "The result is not equivalent to the original, but it is <b>satisfiable exactly when the original is</b>, which is all refutation needs. "
    f"Checked here: on all {_n15} models of a 2-object domain, the original sentence is true exactly when some choice of F and G makes the CNF true."]))
S_.append(box("warn", "Step numbering on the slide repeats", "The slide numbers the steps 1, 2, 3 (standardise), 4 (Skolemise), then \"3 Drop universal "
              "quantifiers, 4 Distribute\". The last two are steps <b>5 and 6</b>."))
S_.append(box("exam", "The Skolem trap", "∃ <i>inside</i> a ∀ needs a <b>function</b> of that ∀ variable, not a constant. \"Everyone loves someone\", "
              "∀x ∃y Loves(x, y), becomes Loves(x, F(x)), <b>not</b> Loves(x, C): a constant would claim everyone loves the same person."))

# ---------------------------------------------------------------- 16
S_ += section(16, "The Curiosity problem, start to finish", "AI_logic_II_m  ·  homework left open")
S_.append(P("Jack owns a dog. <i>All cats are animals; everyone who loves all animals is loved by someone; anyone who kills an animal is loved by no one; "
            "Jack loves all animals; Tuna is a cat; either Jack or Curiosity killed Tuna.</i> <b>Did Curiosity kill the cat?</b> The slides set the translation "
            "and conversion as homework; here it is."))
CUR_TR = [["Sentence", "First-order logic", "Clause(s)"],
          ["Everyone who loves all animals is loved by someone.", "∀x [∀y Animal(y) ⇒ Loves(x, y)] ⇒ [∃y Loves(y, x)]", "1, 2 (section 15)"],
          ["Anyone who kills an animal is loved by no one.", "∀x [∃z Animal(z) ∧ Kills(x, z)] ⇒ [∀y ¬Loves(y, x)]", "3 (rename x→n, y→m)"],
          ["Jack loves all animals.", "∀x Animal(x) ⇒ Loves(Jack, x)", "5 (x→w)"],
          ["Either Jack or Curiosity killed the cat Tuna.", "Kills(Jack, Tuna) ∨ Kills(Curiosity, Tuna)", "4"],
          ["Tuna is a cat.", "Cat(Tuna)", "7"], ["All cats are animals.", "∀x Cat(x) ⇒ Animal(x)", "6 (x→t)"],
          ["Query: Curiosity killed Tuna.", "Kills(Curiosity, Tuna); negated: ¬Kills(Curiosity, Tuna)", "8"]]
S_.append(table(CUR_TR, [150, 220, W - 370]))
S_.append(Spacer(1, 4))
S_.append(P("Sentence 3 in CNF: ∀x ¬[∃z Animal(z) ∧ Kills(x, z)] ∨ [∀y ¬Loves(y, x)] = ∀x ∀z ∀y ¬Animal(z) ∨ ¬Kills(x, z) ∨ ¬Loves(y, x): "
            "no ∃ is left, so no Skolem function is needed. The slide renames the variables to m, n, z so that no two clauses share one."))
S_.append(KeepTogether([fres_table(CUR, CUR_STEPS, CUR_GOT, labels={1: "loves-all-animals", 2: "loves-all-animals", 3: "killers unloved", 4: "Jack or Curiosity",
                                                                     5: "Jack loves animals", 6: "cats are animals", 7: "fact", 8: "negated query"}),
                        P("Table 10. The slide's proof, every resolvent and unifier recomputed. Curiosity did kill the cat.", CAP)]))
S_.append(box("warn", "The last step's unifier is mislabelled on the slide", "Step 15 resolves 12 ¬Loves(m, Jack) with 14 Loves(G(Jack), Jack). "
              "The variable bound is m (clause 12), so the unifier is <b>{m/G(Jack)}</b>, not {x/G(Jack)} as printed. The conclusion is right."))
S_.append(box("deeper", "Go deeper: the logic behind it  ·  read the proof as an argument", [
    "Steps 13-14: Jack loves every animal, so by sentence 1 someone, G(Jack), loves Jack. Steps 10-12: if Jack had killed Tuna (an animal), "
    "nobody would love Jack. These clash, so Jack did not kill Tuna; and since one of them did (clause 4), it was Curiosity. Resolution found "
    "this case split by itself."]))

# ---------------------------------------------------------------- 17
S_ += section(17, "Class test Q2(ii) and Tutorial 5 proofs", "3 Oct 2025 (10 marks)  ·  Tutorial 5")
S_.append(P("<b>Class test 2025 Q2(ii)</b>: from the five Star Trek sentences (week 7), prove that some student loves Star Wars, "
            "α = ∃x Student(x) ∧ Loves(x, StarWars). Sentence 3 (\"some students do not love Star Trek\") gets the Skolem constant S1; sentence 5 the function F."))
S_.append(KeepTogether([fres_table({k: v for k, v in CT.items()}, CT_STEPS, CT_GOT, labels={"1a-c": "sentence 1 (not needed)", 4: "sentence 4 (not needed)",
                                                                                          "5a": "sentence 5 (not needed)", "5b": "sentence 5 (not needed)",
                                                                                          6: "¬α: ∀y ¬Student(y) ∨ ¬Loves(y, StarWars)"}),
                        P("Table 11. Three steps to □; statements 1, 4 and 5 are distractors. Replayed by code.", CAP)]))
S_.append(box("exam", "How the 10 marks are earned", "Translation (5 marks, week 7), the CNF with correct Skolemisation (S1 a constant, F(x) a function), "
              "the negated query written as a clause, then numbered steps with unifiers. Natural deduction also works: existential instantiation on 3 gives "
              "Student(S1) ∧ ¬Loves(S1, StarTrek); universal instantiation on 2 with S1 and D.S. give Loves(S1, StarWars); existential generalisation gives α."))
hw2 = W / 2 - 6
S_.append(KeepTogether([P("<b>Tutorial 5 Q2</b>: does Ravi like peanuts? (Apples, chicken and Rita are distractors.)", BODY),
                        fres_table(RAVI, RAVI_STEPS, RAVI_GOT, labels={1: "Ravi likes all food", 2: "eaten and not killed ⇒ food", 3: "fact", 4: "fact",
                                                                        5: "alive ⇒ not killed (added)", 6: "negated query"})]))
S_.append(box("warn", "Tutorial 5 Q2 cannot be proved as printed", "Sentence 3 needs \"not killed\" but sentence 4 only says Ajay is <b>alive</b>. "
              "Add ∀x Alive(x) ⇒ ¬Killed(x) (the standard version of this problem has it), and say so in your answer: clause 5 above."))
S_.append(KeepTogether([P("<b>Tutorial 5 second \"Q4\" (call it Q5): is Harry faster than Ralph?</b> G is the Skolem constant for \"some greyhound\".", BODY),
                        fres_table(HORSE, HORSE_STEPS, HORSE_GOT, labels={1: "horses beat dogs", "2a": "a greyhound exists", "2b": "it beats every rabbit",
                                                                          3: "greyhounds are dogs", 4: "Faster is transitive", 5: "fact", 6: "fact", 7: "negated query"})]))
S_.append(KeepTogether([P("<b>Tutorial 5 Q4: does Marcus hate Caesar?</b> (F is the Skolem function of \"everyone is loyal to someone\": clause 6, never used.)", BODY),
                        fres_table(MARCUS, MARCUS_STEPS, MARCUS_GOT, labels={9: "negated query"})]))
S_.append(KeepTogether([P("<b>Tutorial 5 Q1(a), with an answer literal</b>: who is Jane's parent? Add ¬Parent(z, Jane) ∨ Ans(z) and resolve until only Ans(...) is left.", BODY),
                        fres_table(FAM, FAM_STEPS, FAM_GOT, labels={4: "query with answer literal"}),
                        P("The answer literal records the binding: <b>Tom</b>.", SMALL)]))
S_.append(box("lect", "Tutorial 5: Q1(b) and Q3 in words", [
    f"<b>Q1(b) Hoofers Club</b>: is there a member who is a mountain climber but not a skier? <b>Yes, Ellen.</b> Tony likes rain and snow, so Ellen likes "
    f"neither; she does not like snow, so she is not a skier; she is a member, so she is a climber. Checked: in all {len(HOOF_M)} models of the "
    "propositionalised KB Ellen is a climber and not a skier; Shi-Kuo is in some models and not in others.",
    "<b>Q3 Lulu</b>: \"every parent of someone who is still alive is older than that person\" is ambiguous. With the intended reading Parent(x, y) ∧ "
    "Alive(x) ⇒ Older(x, y) (the parent alive), Lulu is older than <b>Fifi</b>; state the assumption. Q3(ii) means \"prove ∃x Older(x, Fifi)\": "
    "refuting ¬Older(x, Fifi) binds x/Lulu."]))

# ---------------------------------------------------------------- 18
S_ += section(18, "Rule-based expert systems", "AIMA 1.3, 7.5  ·  week 9 slides  ·  not in the logic decks")
S_.append(P("An <b>expert system</b> captures a human expert's knowledge of a narrow domain as <b>IF-THEN production rules</b> and applies it with "
            "forward or backward chaining. It was the first commercial success of AI (1970s-80s)."))
S_.append(fig(es_fig(), "Figure 4. The parts of a rule-based expert system."))
S_ += bullets(["<b>Knowledge base</b>: the rules (long-term, about the domain). <b>Working memory</b>: the facts of the current case (short-term).",
               "<b>Inference engine</b>: repeats the <b>recognise-act cycle</b>: <b>match</b> rules against working memory → the <b>conflict set</b> "
               "(all rules that could fire) → <b>resolve</b> the conflict (pick one) → <b>act</b> (fire it, changing working memory) → repeat until no rule applies or the goal is reached.",
               "<b>Explanation facility</b>: answers <b>WHY</b> (why are you asking me this? it shows the rule being tried) and <b>HOW</b> (how did you conclude this? "
               "it shows the chain of rules fired). This is what makes doctors trust the system.",
               "<b>Knowledge engineer</b>: interviews the domain expert and writes the rules: the <b>knowledge-acquisition bottleneck</b>."])
S_.append(table([["Conflict-resolution strategy", "Picks"],
                 ["Refraction", "never fire the same rule on the same facts twice (stops infinite loops)"],
                 ["Recency", "the rule using the most recently added facts (keeps a line of reasoning going)"],
                 ["Specificity", "the rule with the most conditions (a special case overrides the general rule)"],
                 ["Priority (salience)", "the rule with the highest priority set by the designer"],
                 ["Rule order", "the first matching rule in the list (simple, used by Prolog)"]], [130, W - 130], head_color=PINK))
S_.append(Spacer(1, 6))
ZROWS = [["Cycle", "Conflict set", "Chosen (specificity, then order)", "Added to working memory"]]
for k, (cs, pick, add) in enumerate(ZOO_CYC, 1): ZROWS.append([str(k), ", ".join(cs), pick, add])
ZR = "  ".join(f"<b>{n}</b>: IF {' ∧ '.join(b)} THEN {h}." for n, b, h in ZOO)
S_.append(KeepTogether([P(f"<b>Worked example: an animal-identification rule base</b> (after Winston's classic \"zookeeper\"). Rules: {ZR}", SMALL),
                        P(f"Working memory at the start: {', '.join(ZOO_WM)}.", SMALL),
                        table(ZROWS, [40, 120, 150, W - 310]),
                        P("Table 12. The recognise-act cycle, computed. In cycle 2 both R4 and R5 conclude carnivore; specificity picks R5 (3 conditions). "
                          "No rule applies after cycle 3: the animal is a tiger.", CAP)]))
S_.append(box("beyond", "MYCIN (Stanford, 1970s): the textbook example", [
    "Diagnosed blood infections (bacteraemia, meningitis) and recommended antibiotics, with about 450-600 rules, <b>backward chaining</b> from "
    "\"which organism?\" and questions to the doctor when a premise could not be derived. In a 1979 blind evaluation its recommendations were "
    "rated as good as those of infectious-disease experts. It was never used clinically (legal and integration issues).",
    "<b>Certainty factors</b> (CF in [−1, 1]) handled uncertain rules: CF(conclusion) = CF(rule) × min(CF of premises), and two rules supporting the same "
    f"conclusion combine as CF<sub>1</sub> + CF<sub>2</sub>(1 − CF<sub>1</sub>). Example: rule CF 0.7 with premises 0.8 and 0.6 gives {CF1:.2f}; a second rule "
    f"gives 0.5; combined {CFC:.2f}. Week 10 replaces this ad-hoc arithmetic with probability (Bayesian networks)."]))
S_.append(table([["Reasoning style (week 9)", "Knowledge is", "Example"],
                 ["Rule-based", "IF-THEN rules from experts, chained forward or backward", "MYCIN, credit approval, configuration (XCON)"],
                 ["Case-based", "a library of past cases: retrieve the most similar, adapt, reuse, retain", "help desks; journey-time estimates from past trips"],
                 ["Model-based", "a model of how the system works (structure and behaviour), simulated", "fault diagnosis of circuits, engines, spacecraft"]],
                [110, 220, W - 330], head_color=PINK))
S_.append(Spacer(1, 6))

# ---------------------------------------------------------------- 19
S_ += section(19, "Lab 6: model checking in Python", "Lab6_propLogic.pdf")
S_.append(P("The lab uses a CS50-style <b>logic.py</b>: sentences are objects (Symbol, Not, And, Or, Implication, Biconditional) with an evaluate(model) "
            "method, and <b>model_check(knowledge, query)</b> calls a recursive <b>check_all</b>: pick an unassigned symbol, try it True, then False; "
            "when every symbol has a value, return \"query is true\" if the KB is true in that model, and True otherwise. All branches must return True."))
S_.append(P("<b>Clue</b>: three people, three weapons, three rooms. The KB: the murderer is one of each (Or); our own cards (¬mustard, ¬kitchen, ¬revolver); "
            "a guess that was wrong, ¬(scarlet ∧ wrench ∧ library); cards we were shown (¬plum, ¬ballroom). The same idea, without classes "
            "(run when the notes are built; it prints scarlet, knife and library):"))
S_[-1] = KeepTogether([S_[-1], code_block(CLUE_SRC.rstrip())])
S_.append(Spacer(1, 4))
S_.append(box("tip", "The Clue answer by hand", f"Mustard and Plum are out, so <b>Scarlet</b>. Kitchen and ballroom are out, so <b>library</b>. Revolver is out, and "
              "wrench would make the wrong guess (Scarlet, wrench, library) true, so <b>knife</b>. The KB has exactly "
              f"{CLUE_MODELS} model, so every symbol is decided."))

# ---------------------------------------------------------------- 20
S_ += section(20, "Exam technique", "how proofs are marked")
S_ += bullets(["<b>Resolution, every time</b>: (1) translate with a key, (2) convert to CNF showing the steps, (3) number the clauses, (4) add the "
               "<b>negated</b> query, (5) \"n. clause  Res i &amp; j  {θ}\" down to □, (6) a sentence: \"so KB ⊨ α\".",
               "<b>Negate the whole query</b>: ¬(∃x Student(x) ∧ Loves(x, StarWars)) = ∀x ¬Student(x) ∨ ¬Loves(x, StarWars), one clause.",
               "<b>FOL</b>: standardise variables apart, Skolemise correctly (constant outside every ∀, function inside), show each unifier.",
               "<b>Natural deduction</b>: one rule per line with line numbers; Simp. first; never a fallacy.",
               "<b>Not entailed?</b> Do not just stop: give a countermodel (one row), as in Tutorial 4 Q10(c).",
               "<b>Chaining</b>: state the order of rule firings (forward) or the goal tree (backward); mention loop checking."])
S_.append(box("exam", "Marks seen so far", "Class test 2025: Q2(i) 5 marks translation + Q2(ii) 10 marks FOL resolution. Final 2026: Q2(b) 6 marks "
              "propositional resolution. Tutorials 4-5 are the model for both."))

# ---------------------------------------------------------------- 21
S_ += section(21, "Revision questions", "cover the right-hand column and test yourself")
QA = [("Two ways of showing KB ⊨ α?", "semantics vs syntax", "Model checking (enumerate models) and theorem proving (apply inference rules)."),
      ("Why is a rule of inference sound?", "tautology", "Its (premises) ⇒ (conclusion) is a tautology, so true premises give a true conclusion."),
      ("State Modus Tollens and its tautology.", "the image misprints it", "p ⇒ q, ¬q ∴ ¬p;  ((p ⇒ q) ∧ ¬q) ⇒ ¬p."),
      ("Name the two classic fallacies.", "P = F, Q = T", "Affirming the consequent (p ⇒ q, q ∴ p) and denying the antecedent (p ⇒ q, ¬p ∴ ¬q)."),
      ("What is disjunctive syllogism?", "one disjunct out", "p ∨ q, ¬p ∴ q."),
      ("Theorem proving as search: name the five parts.", "week 3", "Initial state = KB; actions = rules; transition = new KB; goal = the sentence; path cost = number of steps."),
      ("What is a conditional proof?", "assume, discharge", "Assume A, derive B, discharge to conclude A ⇒ B; inner lines cannot be cited later."),
      ("In a truth tree, what does an open branch mean?", "model", "A model of the root: for an argument, a countermodel, so it is invalid."),
      ("Forward vs backward chaining?", "data vs goal", "Forward: from facts, fire rules until nothing new (data-driven). Backward: from the query, prove premises recursively (goal-driven)."),
      ("Which clauses do chaining algorithms need?", "Horn", "Definite (Horn) clauses: body ⇒ single head."),
      ("Why does backward chaining need a goal stack?", "rule 4", "To detect loops: L ⇐ A ∧ P and P ⇐ L ∧ M would recurse for ever."),
      ("State the resolution rule.", "cancel a pair", "From P ∨ Q₁ ∨ ... and ¬P ∨ R₁ ∨ ..., derive Q₁ ∨ ... ∨ R₁ ∨ ...."),
      ("How does resolution refutation prove KB ⊨ α?", "contradiction", "CNF of KB ∧ ¬α; resolve until □ (then entailed) or nothing new (not entailed)."),
      ("What is □?", "empty", "The empty clause: False. Deriving it shows the clause set is unsatisfiable."),
      ("Is resolution complete?", "refutation", "Refutation-complete: if KB ⊨ α, refutation will derive □."),
      ("Can P ∨ Q and ¬P ∨ ¬Q resolve to □?", "one pair", "No: one pair at a time, giving Q ∨ ¬Q (a tautology)."),
      ("CNF of (r ⇒ c) ∨ (b ⇒ c)?", "2026 exam", "¬r ∨ ¬b ∨ c."),
      ("Unify Knows(alice, y) and Knows(x, F(x)).", "slide", "{x/alice, y/F(alice)}."),
      ("Unify Knows(alice, y) and Knows(bob, z).", "constants", "Fail: alice ≠ bob."),
      ("What is the occurs check?", "x = F(x)", "Refuse to bind a variable to a term containing it; such equations have no finite solution."),
      ("What is generalised modus ponens?", "MP + unify", "From p₁', ..., pₙ' and p₁ ∧ ... ∧ pₙ ⇒ q, infer Subst[θ, q] where θ unifies each pᵢ' with pᵢ."),
      ("List the six FOL CNF steps.", "slide", "Eliminate ⇒; move ¬ in; standardise variables; Skolemise; drop ∀; distribute ∨ over ∧."),
      ("Skolemise ∀x ∃y Loves(x, y).", "function", "Loves(x, F(x)): F depends on x."),
      ("Skolemise ∃x Crown(x) ∧ OnHead(x, John).", "constant", "Crown(C1) ∧ OnHead(C1, John)."),
      ("Curiosity step 15: correct unifier?", "the slide errs", "{m/G(Jack)} (the slide prints {x/G(Jack)})."),
      ("What is an answer literal?", "Tutorial 5 Q1(a)", "Ans(z) added to the negated query; the proof ends with Ans(Tom), recording the binding."),
      ("Parts of a rule-based expert system?", "five", "Knowledge base, working memory, inference engine, explanation facility, user interface."),
      ("What is the recognise-act cycle?", "3 words", "Match (find the conflict set), resolve (choose a rule), act (fire it); repeat."),
      ("Name three conflict-resolution strategies.", "R, R, S", "Refraction, recency, specificity (also priority and rule order)."),
      ("Combine CF 0.6 and 0.5 (both positive).", "a + b(1 − a)", "0.6 + 0.5 × 0.4 = 0.8.")]
S_.append(qa_table(QA))

# ---------------------------------------------------------------- 22
S_ += section(22, "Practice problems", "answers on the next page, checked by code")
S_ += bullets(["<b>P1.</b> Natural deduction: from (p ∨ q) ⇒ r, ¬r and s ⇒ p, derive ¬s.",
               "<b>P2.</b> Is \"p ⇒ q, ¬p ∴ ¬q\" valid? Prove your answer.",
               "<b>P3.</b> By resolution, show that {P ⇒ Q, Q ⇒ R, P ∨ S, ¬S} entails R.",
               "<b>P4.</b> Rules: 1 A ∧ B ⇒ C, 2 C ⇒ D, 3 D ∧ E ⇒ F, 4 B ⇒ E, 5 G ⇒ F; facts A, B. Run forward chaining for F (order of firings) and "
               "backward chaining (which rules are tried?).",
               "<b>P5.</b> Unify, or say why not: (a) P(x, F(y)) and P(A, F(B)); (b) P(x, x) and P(A, B); (c) Q(x, F(x)) and Q(y, y); (d) Loves(x, G(x)) and Loves(H(y), z).",
               "<b>P6.</b> \"All dogs bark. Fido is a dog. Everything that barks is noisy.\" Prove Noisy(Fido) by resolution. Then Skolemise \"every student has a supervisor\".",
               "<b>P7.</b> Certainty factors: (a) combine 0.6 and 0.5; (b) a rule with CF 0.9 and premises with CF 0.7 and 0.4; (c) combine 0.6 and −0.4."])
S_.append(PageBreak())
S_.append(P("<b>Answers to the practice problems</b>", H2))
S_.append((pair(proof_table("P1: derive ¬s", PR_P1, hw, GREEN),
                            [P(f"<b>P2.</b> No (denying the antecedent). Countermodel {show(P2_CM)}: p ⇒ q is T, ¬p is T, but ¬q is F.", BODY),
                             P("<b>P3.</b> Clauses 1 ¬P ∨ Q, 2 ¬Q ∨ R, 3 P ∨ S, 4 ¬S, 5 ¬R (negated query). 6 P (Res 3 &amp; 4); 7 Q (Res 1 &amp; 6); "
                               "8 R (Res 2 &amp; 7); 9 □ (Res 5 &amp; 8). So the KB entails R.", BODY)])))
S_.append(Spacer(1, 6))
_bc_rules = sorted({int(t[2].split()[2].rstrip(":")) for t in P4_BC if t[2].startswith("try rule")})
S_ += bullets([f"<b>P4.</b> Forward: {', '.join(f'{h} (rule {n})' for n, _, h, _ in P4_FC)}. Backward: F ⇐ rule 3 needs D and E; D ⇐ rule 2 needs C; "
               f"C ⇐ rule 1 (A, B facts); E ⇐ rule 4 (B fact). Rules tried: {', '.join(map(str, _bc_rules))}. Rule 5 is never tried (G is irrelevant), "
               "showing how backward chaining ignores what the query does not need.",
               f"<b>P5.</b> (a) {P5_GOT[0]}. (b) {P5_GOT[1]}: x cannot be both A and B. (c) {P5_GOT[2]}: y = x and y = F(x) need x = F(x) (occurs check). "
               f"(d) {P5_GOT[3]}.",
               f"<b>P6.</b> Clauses 1 ¬Dog(x) ∨ Bark(x), 2 Dog(Fido), 3 ¬Bark(y) ∨ Noisy(y), 4 ¬Noisy(Fido). 5 ¬Bark(Fido) (Res 4 &amp; 3 {P6_GOT[5]}); "
               f"6 ¬Dog(Fido) (Res 5 &amp; 1 {P6_GOT[6]}); 7 □ (Res 6 &amp; 2). Skolemise ∀x Student(x) ⇒ ∃y Supervises(y, x): "
               "¬Student(x) ∨ Supervises(S(x), x), with S a <b>function</b> (each student may have a different supervisor).",
               f"<b>P7.</b> (a) 0.6 + 0.5 × 0.4 = <b>{P7A:.2f}</b>. (b) 0.9 × min(0.7, 0.4) = <b>{P7B:.2f}</b>. "
               f"(c) mixed signs: (0.6 − 0.4) / (1 − 0.4) = <b>{P7C:.2f}</b> (MYCIN's revised rule; the evidence mostly cancels)."])

# ---------------------------------------------------------------- 23
S_.append(PageBreak())
S_ += section(23, "One-page summary", "pin this up")
SB = st("sb", parent=BUL, fontSize=8.3, leading=10.4)
L = [P("<b>Propositional inference</b>", H3)] + bullets([
    "Model checking: α true in every model of KB. 2<super>n</super> rows.",
    "Sound: premises ⇒ conclusion is a tautology. Complete: derives all entailed sentences.",
    "M.P., M.T., H.S., D.S., Add., Simp., Conj., Resolution; D.N., Bicond., DeM.",
    "Fallacies: affirming the consequent, denying the antecedent (P = F, Q = T).",
    "Proof: numbered lines, rule + line numbers. C.P.: assume, derive, discharge.",
    "Trees: α stack, β split; ✗ closed, ○ open = model.",
    "Forward chaining: facts → fire rules (data-driven). Backward: query → premises (goal-driven), loop check.",
    "Lecture rules: FC fires 5 (L), 3 (M), 2 (P), 1 (Q).",
    "Resolution: cancel one pair. Refutation: CNF(KB ∧ ¬α) → □ means KB ⊨ α.",
    "Und/Gt: ¬Und ∨ Gt with Und gives Gt, then □.",
    "2026 exam: ¬r ∨ ¬b ∨ c ... b → ¬r ∨ c → ¬r; r from e ∨ r and ¬e → □."], SB)
R_ = [P("<b>First-order inference and expert systems</b>", H3)] + bullets([
    "Subst[θ, φ]; Unify = most general θ, or fail; occurs check.",
    "GMP: p₁' ... pₙ', (p₁ ∧ ... ∧ pₙ ⇒ q) ⊢ Subst[θ, q].",
    "FOL CNF: ⇒ out, ¬ in, standardise, Skolemise, drop ∀, distribute.",
    "Skolem: constant if no outer ∀, else a function of the outer ∀ variables.",
    "Curiosity: 8 clauses, steps 9-15; step 15 is {m/G(Jack)}.",
    "Class test: 6 & 2 {y/x}, 7 & 3a {x/S1}, 8 & 3b → □.",
    "Answer literal Ans(z) extracts the binding (Ans(Tom)).",
    "Expert system: KB (rules) + working memory (facts) + inference engine + explanation (WHY/HOW).",
    "Cycle: match → conflict set → resolve → act. Strategies: refraction, recency, specificity, priority, order.",
    "MYCIN: backward chaining, ~600 rules, CF = CF(rule) × min(premises); a + b(1 − a).",
    "Rule- vs case- vs model-based reasoning."], SB)
S_ += [summary_table(L, R_), Spacer(1, 8)]
S_.append(P("Further reading: AIMA (Russell and Norvig, 4th ed.) 7.4-7.6, 9.1-9.5; Berkeley CS188 \"Logic\" notes; Harvard CS50 AI lecture 1 "
            "\"Knowledge\" (the source of logic.py); Stanford CS221 \"Logic\". Every proof in these notes is replayed by tools/notes/build_week08_pdf.py.", SMALL))

doc.build(S_)
print("wrote", OUT)
