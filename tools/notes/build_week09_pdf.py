# Builds the printable Week 9 revision notes (A4 PDF): knowledge representation, semantic networks, frames, defaults,
# production rules, and rule- vs case- vs model-based reasoning.
# Run from the repo root:  python3 -I tools/notes/build_week09_pdf.py
# Every semantic network is stored as triples; the frames, the logical readings and every inheritance answer are generated
# from those triples by a small inheritance engine (nearest value wins, conflicts reported). Demons, the default-logic
# consistency checks, the category relations, the CBR retrieval and the model-based diagnoses are computed and asserted
# against tools/verify_sources.py ("WEEK 9 NOTES").

import os, sys, math
from itertools import product, combinations
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from notelib import *   # noqa: F401,F403
from reportlab.graphics.shapes import Polygon, Circle, Ellipse
from reportlab.pdfbase.pdfmetrics import stringWidth
import notelib

LOGIC = "¬∧∨⇒⇔⇐∀∃⊨⊢⊭≡≢≠∴∈∉⊆⊂∪⊓⊔⊑⊤⊥□✗○θₙ"
_BAD = {c: sym(c) for c in LOGIC}
class _GP(notelib.Paragraph):
    def __init__(self, text, *a, **k):
        for c, r in _BAD.items(): text = text.replace(c, r)
        super().__init__(text, *a, **k)
notelib.Paragraph = _GP
Paragraph = _GP

OUT = os.path.join(ROOT, "semester-1", "week-09-knowledge-representation", "Week09_Knowledge_Representation_Revision.pdf")
GREEN = HexColor("#2F855A"); PALEG = HexColor("#DDF0DA"); PALEP = HexColor("#FCE4F1"); PALEA = HexColor("#FFF5E0")

# ================================================================ semantic-net / frame engine (triples)
UP = {"is_a", "ako", "instance", "isa", "subclass"}            # links that inheritance follows
MEMBER = {"is_a", "instance"}; SUBCLASS = {"ako", "isa", "subclass"}
def parents(net, n): return [o for s, r, o in net if s == n and r in UP]
def own(net, n, rel): return [o for s, r, o in net if s == n and r == rel]
def lookup(net, n, rel):
    """Breadth-first up the hierarchy; the nearest level that has the slot wins.
    Returns (values, where, depth); values with more than one distinct entry at the same level = a conflict."""
    level, seen, depth = [n], {n}, 0
    while level:
        found = [(o, m) for m in level for o in own(net, m, rel)]
        if found:
            vals = []
            for o, _ in found:
                if o not in vals: vals.append(o)
            return vals, [m for _, m in found], depth
        nxt = []
        for m in level:
            for p in parents(net, m):
                if p not in seen: seen.add(p); nxt.append(p)
        level, depth = nxt, depth + 1
    return [], [], None
def ancestors(net, n):
    out, stack = [], [n]
    while stack:
        for p in parents(net, stack.pop()):
            if p not in out: out.append(p); stack.append(p)
    return out
def answer(net, n, rel):
    v, w, dpt = lookup(net, n, rel)
    if not v: return "unknown"
    if len(v) > 1: return "CONFLICT: " + " vs ".join(f"{x} ({y})" for x, y in zip(v, w))
    return v[0] if dpt == 0 else f"{v[0]} (from {w[0]})"
def pred(r): return "".join(p.capitalize() for p in r.split("_"))
def fol_reading(net, s, r, o, classes):
    if r in MEMBER: return f"{o}({s})"
    if r in SUBCLASS: return f"∀x {s}(x) ⇒ {o}(x)"
    if s in classes: return f"∀x {s}(x) ⇒ {pred(r)}(x, {o})"
    return f"{pred(r)}({s}, {o})"

def fig(drawing, caption): return KeepTogether([drawing, P(caption, CAP)])
def S(t, x, y, size=8.5, col=colors.black, font="Body", anchor="middle"):
    return String(x, y, t, fontName=font, fontSize=size, fillColor=col, textAnchor=anchor)

RELCOL = {"ako": NAVY, "isa": NAVY, "subclass": NAVY, "is_a": GREEN, "instance": GREEN}
def net_fig(width, height, nodes, edges, size=7.8, lab_size=6.8, legend=None):
    """nodes: {name: (x, y, kind[, label])}, kind in class / ind / val; edges: [(u, v, rel)] (curve: optional 4th = label dx, dy)."""
    d = Drawing(width, height)
    box = {}
    for n, spec in nodes.items():
        x, y, kind = spec[:3]; lab = spec[3] if len(spec) > 3 else n
        w = stringWidth(lab, "Body-B" if kind != "val" else "Body", size) + (14 if kind != "val" else 8); h = 15
        box[n] = (x, y, w / 2, h / 2, kind, lab)
    for e in edges:
        u, v, rel = e[:3]; ldx, ldy = (e[3] if len(e) > 3 else (0, 0))
        x1, y1, hw1, hh1, *_ = box[u]; x2, y2, hw2, hh2, *_ = box[v]
        dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1
        def clip(hw, hh): return min(hw / abs(dx) if dx else 1e9, hh / abs(dy) if dy else 1e9)
        t1, t2 = clip(hw1 + 1, hh1 + 1), clip(hw2 + 2, hh2 + 2)
        sx, sy, ex, ey = x1 + dx * t1, y1 + dy * t1, x2 - dx * t2, y2 - dy * t2
        col = RELCOL.get(rel, HexColor("#8A94A3"))
        arrow(d, sx, sy, ex, ey, col=col, w=1.3 if rel in RELCOL else 0.9, head=5)
        mx, my = (sx + ex) / 2 + ldx, (sy + ey) / 2 + ldy
        tw = stringWidth(rel, "Body-I", lab_size) + 4
        d.add(Rect(mx - tw / 2, my - 3, tw, lab_size + 2, fillColor=colors.white, strokeColor=None))
        d.add(S(rel, mx, my - 1, lab_size, col if rel in RELCOL else GREY, "Body-I"))
    for n, (x, y, hw, hh, kind, lab) in box.items():
        if kind == "class":
            d.add(Rect(x - hw, y - hh, 2 * hw, 2 * hh, rx=3, ry=3, fillColor=LIGHT, strokeColor=NAVY, strokeWidth=1.1))
            d.add(S(lab, x, y - size / 3, size, NAVY, "Body-B"))
        elif kind == "ind":
            d.add(Ellipse(x, y, hw, hh, fillColor=PALEG, strokeColor=GREEN, strokeWidth=1.1))
            d.add(S(lab, x, y - size / 3, size, GREEN, "Body-B"))
        else:
            d.add(Rect(x - hw, y - hh, 2 * hw, 2 * hh, rx=7, ry=7, fillColor=PALEA, strokeColor=AMBER, strokeWidth=0.7))
            d.add(S(lab, x, y - size / 3, size, colors.black, "Body"))
    if legend:
        lx, ly = legend
        d.add(Rect(lx, ly, 14, 9, rx=2, ry=2, fillColor=LIGHT, strokeColor=NAVY)); d.add(S("class", lx + 18, ly + 1, 6.8, GREY, anchor="start"))
        d.add(Ellipse(lx + 7, ly - 8, 7, 4.5, fillColor=PALEG, strokeColor=GREEN)); d.add(S("individual", lx + 18, ly - 11, 6.8, GREY, anchor="start"))
        d.add(Rect(lx, ly - 25, 14, 9, rx=4, ry=4, fillColor=PALEA, strokeColor=AMBER)); d.add(S("value", lx + 18, ly - 23, 6.8, GREY, anchor="start"))
    return d

def frame_box(name, slots, kind="class", w=None, col=None):
    """A frame drawn as a small table: header + slot | filler rows. slots: [(slot, filler, note)]."""
    w = w or (W / 3 - 6); col = col or (NAVY if kind == "class" else GREEN)
    rows = [[Paragraph(f"<b>{name}</b>" + (f'  <font size="7" color="#DDE6F0">{kind}</font>'), HEAD), ""]]
    for sl, fi, note in slots:
        n = f' <font size="6.8" color="{GREY.hexval()}"><i>{note}</i></font>' if note else ""
        rows.append([Paragraph(sl, st("fs", parent=CELL, fontSize=8, textColor=GREY)), Paragraph(f"{fi}{n}", st("ff", parent=CELL, fontSize=8))])
    t = Table(rows, colWidths=[w * 0.42, w * 0.58])
    t.setStyle(TableStyle([("SPAN", (0, 0), (-1, 0)), ("BACKGROUND", (0, 0), (-1, 0), col), ("BOX", (0, 0), (-1, -1), 0.8, col),
                           ("LINEBELOW", (0, 1), (-1, -2), 0.3, RULE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("TOPPADDING", (0, 0), (-1, -1), 1.8), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.8),
                           ("BACKGROUND", (0, 1), (-1, -1), colors.white)]))
    return t
def grid(flows, ncols, gap=6):
    cw = W / ncols
    rows = [flows[i:i + ncols] + [""] * (ncols - len(flows[i:i + ncols])) for i in range(0, len(flows), ncols)]
    t = Table(rows, colWidths=[cw] * ncols)
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), gap / 2), ("RIGHTPADDING", (0, 0), (-1, -1), gap / 2),
                           ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return t
def frames_from(net, names, link_names=("ako", "is_a", "isa", "instance", "subclass"), notes=None, classes=()):
    out = []
    for n in names:
        sl = [(r, o, (notes or {}).get((n, r), "")) for s, r, o in net if s == n]
        sl.sort(key=lambda t: (t[0] not in link_names,))
        out.append(frame_box(n, sl, "class" if n in classes else "instance", w=None))
    return out

# ================================================================ 1-2. categories in FOL
U = ["ann", "bob", "cat1", "dog1", "rex"]
Animals = {"cat1", "dog1", "rex", "ann", "bob"}; Males = {"bob", "dog1", "rex"}; Females = {"ann", "cat1"}
def disjoint(sets): return all(not (a & b) for a, b in combinations(sets, 2))
def exhaustive(sets, c): return set().union(*sets) == c
def partition(sets, c): return disjoint(sets) and exhaustive(sets, c)
NA = {"ana", "ben", "cruz", "dual"}; Americans = {"ana", "dual"}; Canadians = {"ben", "dual"}; Mexicans = {"cruz"}
CATREL = [("Disjoint({Animals, Vegetables})", "no object is in both", disjoint([Animals, {"carrot"}])),
          ("Partition({Males, Females}, Animals)", "disjoint AND together they cover Animals", partition([Males, Females], Animals)),
          ("ExhaustiveDecomposition({Americans, Canadians, Mexicans}, NorthAmericans)", "together they cover NorthAmericans",
           exhaustive([Americans, Canadians, Mexicans], NA)),
          ("Partition({Americans, Canadians, Mexicans}, NorthAmericans)", "fails: a dual citizen is in two of them",
           partition([Americans, Canadians, Mexicans], NA))]
assert [v for *_, v in CATREL] == [True, True, True, False]
# subset of subsets is transitive; membership is inherited along Subset (week 7 style finite check)
for A_ in [set(c) for r in range(4) for c in combinations("xyz", r)]:
    for B_ in [set(c) for r in range(4) for c in combinations("xyz", r)]:
        assert partition([A_, B_ - A_], A_ | B_)
# PartOf is transitive: the slide's chain
PART = [("Bucharest", "Romania"), ("Romania", "EasternEurope"), ("EasternEurope", "Europe"), ("Europe", "Earth")]
def closure(pairs):
    c = set(pairs)
    while True:
        new = {(a, d) for a, b in c for b2, d in c if b == b2} - c
        if not new: return c
        c |= new
PARTC = closure(PART)
assert ("Bucharest", "Earth") in PARTC and len(PARTC) == 10
# Biped(a): exactly two distinct legs and a body, legs attached to the body (checked on three small creatures)
def biped(parts, attached):
    legs = [p for p, k in parts.items() if k == "leg"]; bodies = [p for p, k in parts.items() if k == "body"]
    return any(len(legs) == 2 and all((l, b) in attached for l in legs) for b in bodies)
BIP = [("a human: legs l1, l2, body b", {"l1": "leg", "l2": "leg", "b": "body"}, {("l1", "b"), ("l2", "b")}),
       ("a stool with three legs", {"l1": "leg", "l2": "leg", "l3": "leg", "b": "body"}, {("l1", "b"), ("l2", "b"), ("l3", "b")}),
       ("two legs, one not attached", {"l1": "leg", "l2": "leg", "b": "body"}, {("l1", "b")})]
BIPV = [biped(p, a) for _, p, a in BIP]
assert BIPV == [True, False, False]
# prototype formula: the slide's ∃b (Typical(b) ⇒ CanFly(b)) vs the intended ∀b (Typical(b) ⇒ CanFly(b))
PROTO = {"tweety": (True, False), "rock": (False, False)}       # (typical bird?, can fly?): a typical bird that cannot fly
proto_slide = any((not t) or f for t, f in PROTO.values()); proto_right = all((not t) or f for t, f in PROTO.values())
assert proto_slide and not proto_right

# ================================================================ 4. hierarchies: Clyde, Ben, Ernest, Nixon
ELE = [("Clyde", "is_a", "Elephant"), ("Ben", "is_a", "Rat"), ("Elephant", "ako", "Mammal"), ("Rat", "ako", "Mammal"),
       ("Elephant", "colour", "grey"), ("Rat", "colour", "grey"), ("Mammal", "has", "fur"), ("Elephant", "size", "big"), ("Rat", "size", "small")]
assert answer(ELE, "Clyde", "colour") == "grey (from Elephant)" and answer(ELE, "Ben", "has") == "fur (from Mammal)"
ERN = [("Ernest", "is_a", "Student"), ("Ernest", "is_a", "Employee"), ("Student", "ako", "Academic"), ("Student", "ako", "Illiterate?"),
       ("Employee", "ako", "Taxpayer"), ("Employee", "ako", "Salaried")]
assert sorted(ancestors(ERN, "Ernest")) == sorted(["Student", "Employee", "Academic", "Illiterate?", "Taxpayer", "Salaried"])
NIXON = [("Nixon", "is_a", "Quaker"), ("Nixon", "is_a", "Republican"), ("Quaker", "pacifist", "yes"), ("Republican", "pacifist", "no")]
assert answer(NIXON, "Nixon", "pacifist").startswith("CONFLICT")
PENG = [("Bird", "ako", "Animal"), ("Penguin", "ako", "Bird"), ("Robin", "ako", "Bird"), ("Opus", "is_a", "Penguin"), ("Rocky", "is_a", "Robin"),
        ("Bird", "flies", "yes (default)"), ("Penguin", "flies", "no"), ("Bird", "has", "feathers"), ("Animal", "breathes", "yes")]
assert answer(PENG, "Opus", "flies") == "no (from Penguin)" and answer(PENG, "Rocky", "flies") == "yes (default) (from Bird)"
assert answer(PENG, "Opus", "has") == "feathers (from Bird)" and answer(PENG, "Opus", "breathes") == "yes (from Animal)"

# ================================================================ 5-7. Tom the cat (lecture)
TOM = [("Tom", "is_a", "Cat"), ("Tom", "caught", "Bird1"), ("Bird1", "is_a", "Bird"), ("Tom", "owned_by", "John"), ("Tom", "colour", "Ginger"),
       ("Cat", "likes", "Cream"), ("Cat1", "is_a", "Cat"), ("Cat1", "sat_on", "Mat1"), ("Mat1", "is_a", "Mat"), ("Cat", "ako", "Mammal"),
       ("Bird", "ako", "Animal"), ("Mammal", "ako", "Animal"), ("Mammal", "has", "Fur"), ("Fido", "is_a", "Dog"), ("Dog", "ako", "Mammal")]
TOM_CLASSES = {"Cat", "Bird", "Mammal", "Animal", "Mat", "Dog"}
TOM_READ = [(s, r, o, fol_reading(TOM, s, r, o, TOM_CLASSES)) for s, r, o in TOM]
assert ("Tom", "is_a", "Cat", "Cat(Tom)") in TOM_READ and ("Cat", "ako", "Mammal", "∀x Cat(x) ⇒ Mammal(x)") in TOM_READ
assert answer(TOM, "Tom", "has") == "Fur (from Mammal)" and answer(TOM, "Fido", "has") == "Fur (from Mammal)"
assert answer(TOM, "Tom", "likes") == "Cream (from Cat)" and answer(TOM, "Fido", "likes") == "unknown"
assert "Animal" in ancestors(TOM, "Tom") and "Animal" in ancestors(TOM, "Bird1")

# ================================================================ 8. Birds / Vet / Owners (lecture frames)
BIRDS = [("Ravens", "subclass", "Birds"), ("Pet Canaries", "subclass", "Birds"), ("Edgar", "instance", "Ravens"), ("Tweety", "instance", "Pet Canaries"),
         ("Cheepy", "instance", "Pet Canaries"), ("Cheepy", "vet", "Sally"), ("John", "instance", "Person"), ("John", "owns", "Tweety"),
         ("Mary", "instance", "Person"), ("Mary", "owns", "Cheepy"), ("Vet", "subclass", "Person"), ("Sally", "instance", "Vet"),
         ("Birds", "flying", "T"), ("Birds", "feathered", "T"), ("Ravens", "colour", "Black"), ("Pet Canaries", "colour", "Yellow"),
         ("Person", "planet", "Earth")]
BIRD_CLASSES = {"Birds", "Ravens", "Pet Canaries", "Person", "Vet"}
assert answer(BIRDS, "Tweety", "colour") == "Yellow (from Pet Canaries)" and answer(BIRDS, "Edgar", "flying") == "T (from Birds)"
assert answer(BIRDS, "Sally", "planet") == "Earth (from Person)" and answer(BIRDS, "Cheepy", "vet") == "Sally"

# ================================================================ 10. Tutorial 6(a): blood vessels
VES = [("Aorta", "isa", "Artery"), ("Artery", "isa", "BloodVessel"), ("Vein", "isa", "BloodVessel"), ("BloodVessel", "form", "tubular"),
       ("BloodVessel", "contains", "blood"), ("Artery", "wall", "muscular"), ("Artery", "diameter", "0.4 cm (default)"),
       ("Aorta", "diameter", "2.5 cm"), ("Vein", "wall", "fibrous")]
VQ = [("Aorta", "diameter"), ("Aorta", "wall"), ("Aorta", "form"), ("Aorta", "contains"), ("Vein", "wall"), ("Vein", "diameter")]
VA = [answer(VES, n, r) for n, r in VQ]
assert VA == ["2.5 cm", "muscular (from Artery)", "tubular (from BloodVessel)", "blood (from BloodVessel)", "fibrous", "unknown"]
# the same knowledge in logic: a plain "all arteries are 0.4 cm" is inconsistent with the aorta; an abnormality predicate fixes it
AT = ["Artery", "Aorta", "D04", "D25", "Ab", "Musc"]
def envs(at): return [dict(zip(at, v)) for v in product((True, False), repeat=len(at))]
def imp(a, b): return (not a) or b
naive = lambda e: imp(e["Aorta"], e["Artery"]) and imp(e["Artery"], e["D04"]) and imp(e["Aorta"], e["D25"]) and not (e["D04"] and e["D25"]) \
    and imp(e["Artery"], e["Musc"])
withab = lambda e: imp(e["Aorta"], e["Artery"]) and imp(e["Artery"] and not e["Ab"], e["D04"]) and imp(e["Aorta"], e["Ab"]) \
    and imp(e["Aorta"], e["D25"]) and not (e["D04"] and e["D25"]) and imp(e["Artery"], e["Musc"])
NAIVE_AORTA = [e for e in envs(AT) if naive(e) and e["Aorta"]]
AB_AORTA = [e for e in envs(AT) if withab(e) and e["Aorta"]]
assert NAIVE_AORTA == [] and AB_AORTA and all(e["D25"] and e["Musc"] and not e["D04"] for e in AB_AORTA)
assert all(e["D04"] for e in envs(AT) if withab(e) and e["Artery"] and not e["Ab"])      # an ordinary artery: 0.4 cm

# ================================================================ 11. Tutorial 6(b): cars and the demon
CAR = [("VW", "isa", "Car"), ("Golf", "isa", "VW"), ("TDi", "isa", "Golf"), ("C637SRK", "instance", "TDi"),
       ("Car", "haspart", "Wheel ×4"), ("Car", "haspart", "Engine"), ("Car", "fuel", "petrol or diesel"), ("Car", "cylinder_size", "if-needed: CalculateSize"),
       ("VW", "manufactured_in", "Germany"), ("Golf", "sunroof", "yes"), ("TDi", "fuel", "diesel"), ("TDi", "cylinders", "4"),
       ("TDi", "engine_capacity", "1.8 L"), ("C637SRK", "sunroof", "no")]
def num(s): return float(s.split()[0])
def calculate_size(net, frame1):
    """The demon: an if-needed procedure on Car's cylinder_size slot. Inputs are looked up by inheritance."""
    cap, capw, _ = lookup(net, frame1, "engine_capacity"); cyl, cylw, _ = lookup(net, frame1, "cylinders")
    return num(cap[0]) / num(cyl[0]), capw[0], cylw[0]
CS, CS_FROM1, CS_FROM2 = calculate_size(CAR, "C637SRK")
assert abs(CS - 0.45) < 1e-12 and CS_FROM1 == CS_FROM2 == "TDi"
CQ = ["sunroof", "fuel", "cylinders", "engine_capacity", "manufactured_in", "haspart"]
CA = {r: answer(CAR, "C637SRK", r) for r in CQ}
assert CA["sunroof"] == "no" and CA["fuel"] == "diesel (from TDi)" and CA["manufactured_in"] == "Germany (from VW)"
assert CA["haspart"].startswith("CONFLICT")       # two haspart values at the same level: not a conflict, a multi-valued slot
CAR_PARTS = lookup(CAR, "C637SRK", "haspart")[0]; assert CAR_PARTS == ["Wheel ×4", "Engine"]
assert answer(CAR, "Golf", "sunroof") == "yes"

# ================================================================ 12. final exam 2026 Q2(a)
EXAM = [("Bird", "ako", "LivingBeing"), ("Insect", "ako", "LivingBeing"), ("Insect", "ako", "Invertebrate"),
        ("FlyingInsect", "ako", "Insect"), ("Apterygote", "ako", "Insect"), ("Ant", "is_a", "Insect"), ("Fly", "is_a", "FlyingInsect"),
        ("Dragonfly", "is_a", "FlyingInsect"), ("Silverfish", "is_a", "Apterygote"), ("Bird", "can_build", "Nest"), ("Ant", "can_build", "Nest"),
        ("FlyingInsect", "has", "Wings"), ("FlyingInsect", "can", "fly"), ("Apterygote", "has_wings", "no")]
EQ = [("Silverfish", "has_wings"), ("Silverfish", "has"), ("Dragonfly", "has"), ("Ant", "can_build"), ("Fly", "can_build"), ("Ant", "has")]
EA = [answer(EXAM, n, r) for n, r in EQ]
assert EA == ["no (from Apterygote)", "unknown", "Wings (from FlyingInsect)", "Nest", "unknown", "unknown"]
assert set(ancestors(EXAM, "Silverfish")) == {"Apterygote", "Insect", "LivingBeing", "Invertebrate"}

# ================================================================ 13. production rules for the cars: specificity resolves the sunroof conflict
PR = [("P1", "Golf", "sunroof", "yes"), ("P2", "TDi", "fuel", "diesel"), ("P3", "Car", "fuel", "petrol or diesel"),
      ("P4", "VW", "manufactured_in", "Germany"), ("P5", "TDi", "cylinders", "4"), ("P6", "TDi", "engine_capacity", "1.8 L")]
CLS_OF = {"C637SRK": ["TDi", "Golf", "VW", "Car"]}            # class membership, most specific first
def run_rules(facts, specific_first, keep_own):
    out = dict(facts); fired = []
    order = sorted(PR, key=lambda r: CLS_OF["C637SRK"].index(r[1])) if specific_first else PR
    for name, cls, slot, val in order:
        if cls in CLS_OF["C637SRK"]:
            if keep_own and slot in out: continue
            if slot in out and out[slot] != val: fired.append((name, slot, f"{out[slot]} → {val}"))
            out[slot] = val
    return out, fired
NAIVE_RUN, NAIVE_CLASH = run_rules({"sunroof": "no"}, False, False)
GOOD_RUN, _ = run_rules({"sunroof": "no"}, True, True)
assert NAIVE_RUN["sunroof"] == "yes" and NAIVE_RUN["fuel"] == "petrol or diesel" and GOOD_RUN["sunroof"] == "no" and GOOD_RUN["fuel"] == "diesel"

# ================================================================ 14. case-based reasoning: journey times, and model-based diagnosis
CASES = [("C1", 12, 8, 0, 45), ("C2", 12, 11, 0, 20), ("C3", 25, 8, 1, 85), ("C4", 20, 17, 0, 50), ("C5", 30, 14, 0, 40)]
def rush(h): return 1 if h in (7, 8, 16, 17) else 0
def cdist(c, q): return math.sqrt(((c[1] - q[0]) / 10) ** 2 + (rush(c[2]) - rush(q[1])) ** 2 + (c[3] - q[2]) ** 2)
Q1 = (15, 8, 0)
CD = sorted(((cdist(c, Q1), c) for c in CASES), key=lambda t: t[0])
BEST = CD[0][1]; ADAPT = BEST[4] * Q1[0] / BEST[1]
assert BEST[0] == "C1" and abs(CD[0][0] - 0.3) < 1e-12 and abs(ADAPT - 56.25) < 1e-12
Q2 = (26, 8, 1)
CD2 = sorted(((cdist(c, Q2), c) for c in CASES), key=lambda t: t[0]); BEST2 = CD2[0][1]; ADAPT2 = BEST2[4] * Q2[0] / BEST2[1]
assert BEST2[0] == "C3" and abs(ADAPT2 - 88.4) < 1e-9
# model-based diagnosis: battery B, switch S, bulb L; light = B ok ∧ S ok ∧ closed ∧ L ok
COMP = ["B", "S", "L"]
def predict(ok, closed=True): return all(ok.values()) and closed
def diagnoses(obs_light, extra=lambda ok: True):
    cands = []
    for vals in product((True, False), repeat=3):
        ok = dict(zip(COMP, vals))
        if predict(ok) == obs_light and extra(ok): cands.append(frozenset(c for c in COMP if not ok[c]))
    return sorted([c for c in cands if not any(o < c for o in cands)], key=lambda c: sorted(c))
DIAG = diagnoses(False); DIAG2 = diagnoses(False, lambda ok: ok["B"])
assert DIAG == [frozenset("B"), frozenset("L"), frozenset("S")] and DIAG2 == [frozenset("L"), frozenset("S")]

# ================================================================ practice P1, P5
P1NET = [("Penguin", "ako", "Bird"), ("Robin", "ako", "Bird"), ("Bird", "ako", "Animal"), ("Bird", "has", "feathers"), ("Bird", "flies", "yes (default)"),
         ("Penguin", "flies", "no"), ("Pingu", "is_a", "Penguin"), ("Rocky", "is_a", "Robin")]
P1A = [answer(P1NET, "Pingu", "flies"), answer(P1NET, "Rocky", "has"), answer(P1NET, "Rocky", "flies")]
assert P1A == ["no (from Penguin)", "feathers (from Bird)", "yes (default) (from Bird)"]
SHAPES = [("Square", "subclass", "Rectangle"), ("Sq1", "instance", "Square"), ("Sq1", "width", "3"), ("R1", "instance", "Rectangle"),
          ("R1", "width", "4"), ("R1", "height", "2.5")]
def area(net, f):
    w = num(lookup(net, f, "width")[0][0])
    h = lookup(net, f, "height")[0]
    h = num(h[0]) if h else (w if "Square" in ancestors(net, f) else None)     # Square's if-needed demon: height = width
    return w * h
assert area(SHAPES, "Sq1") == 9 and area(SHAPES, "R1") == 10

# ================================================================ figures
def tom_fig():
    nodes = {"Animal": (250, 196, "class"), "Mammal": (160, 150, "class"), "Bird": (380, 150, "class"), "Cat": (110, 96, "class"),
             "Dog": (236, 96, "class"), "Fur": (40, 150, "val"), "Cream": (30, 66, "val"), "Tom": (180, 40, "ind"), "Fido": (276, 40, "ind"),
             "Bird1": (390, 66, "ind"), "John": (70, 10, "ind"), "Ginger": (300, 10, "val"), "Cat1": (440, 120, "ind"),
             "Mat1": (470, 66, "ind"), "Mat": (470, 10, "class")}
    edges = [("Mammal", "Animal", "ako"), ("Bird", "Animal", "ako"), ("Cat", "Mammal", "ako"), ("Dog", "Mammal", "ako"),
             ("Mammal", "Fur", "has"), ("Cat", "Cream", "likes"), ("Tom", "Cat", "is_a"), ("Fido", "Dog", "is_a"),
             ("Tom", "Bird1", "caught", (0, 6)), ("Bird1", "Bird", "is_a"), ("Tom", "John", "owned_by"), ("Tom", "Ginger", "colour"),
             ("Cat1", "Cat", "is_a", (40, 4)), ("Cat1", "Mat1", "sat_on"), ("Mat1", "Mat", "is_a")]
    return net_fig(W, 212, nodes, edges, legend=(4, 204))

def ele_fig():
    nodes = {"Mammal": (110, 120, "class"), "Elephant": (50, 76, "class"), "Rat": (170, 76, "class"), "Clyde": (50, 22, "ind"), "Ben": (170, 22, "ind"),
             "grey": (110, 50, "val"), "fur": (210, 126, "val"),
             "Ernest": (382, 22, "ind"), "Student": (322, 76, "class"), "Employee": (442, 76, "class"), "Academic": (290, 126, "class"),
             "Illiterate?": (356, 126, "class"), "Taxpayer": (420, 126, "class"), "Salaried": (478, 126, "class")}
    edges = [("Elephant", "Mammal", "ako"), ("Rat", "Mammal", "ako"), ("Clyde", "Elephant", "is_a"), ("Ben", "Rat", "is_a"),
             ("Elephant", "grey", "colour"), ("Rat", "grey", "colour"), ("Mammal", "fur", "has"),
             ("Ernest", "Student", "is_a"), ("Ernest", "Employee", "is_a"), ("Student", "Academic", "ako"), ("Student", "Illiterate?", "ako"),
             ("Employee", "Taxpayer", "ako"), ("Employee", "Salaried", "ako")]
    d = net_fig(W, 142, nodes, edges)
    d.add(S("strict inheritance: Clyde and Ben are grey", 110, 134, 7.6, GREY, "Body-I"))
    d.add(Line(W / 2 - 14, 6, W / 2 - 14, 138, strokeColor=RULE, strokeWidth=0.8))
    return d

def birds_fig():
    nodes = {"Birds": (120, 150, "class"), "Ravens": (50, 104, "class"), "Pet Canaries": (190, 104, "class"), "Edgar": (40, 50, "ind"),
             "Tweety": (150, 50, "ind"), "Cheepy": (240, 50, "ind"), "Person": (400, 150, "class"), "Vet": (470, 104, "class"),
             "John": (330, 104, "ind"), "Mary": (400, 76, "ind"), "Sally": (470, 50, "ind"), "Black": (40, 150, "val"), "Yellow": (250, 150, "val"),
             "Earth": (490, 150, "val")}
    edges = [("Ravens", "Birds", "subclass"), ("Pet Canaries", "Birds", "subclass"), ("Edgar", "Ravens", "instance"),
             ("Tweety", "Pet Canaries", "instance"), ("Cheepy", "Pet Canaries", "instance"), ("Cheepy", "Sally", "vet", (0, -10)),
             ("John", "Person", "instance"), ("Mary", "Person", "instance"), ("Vet", "Person", "subclass"), ("Sally", "Vet", "instance"),
             ("John", "Tweety", "owns", (0, 8)), ("Mary", "Cheepy", "owns", (20, 6)), ("Ravens", "Black", "colour"), ("Pet Canaries", "Yellow", "colour"),
             ("Person", "Earth", "planet")]
    return net_fig(W, 166, nodes, edges)

def vessel_fig():
    nodes = {"BloodVessel": (250, 120, "class"), "Artery": (150, 70, "class"), "Vein": (360, 70, "class"), "Aorta": (150, 16, "class"),
             "tubular": (400, 140, "val"), "blood": (100, 140, "val"), "muscular": (40, 96, "val"), "0.4 cm (default)": (40, 46, "val"),
             "2.5 cm": (290, 16, "val"), "fibrous": (470, 96, "val")}
    edges = [("Aorta", "Artery", "isa"), ("Artery", "BloodVessel", "isa"), ("Vein", "BloodVessel", "isa"), ("BloodVessel", "tubular", "form"),
             ("BloodVessel", "blood", "contains"), ("Artery", "muscular", "wall"), ("Artery", "0.4 cm (default)", "diameter"),
             ("Aorta", "2.5 cm", "diameter"), ("Vein", "fibrous", "wall")]
    return net_fig(W, 154, nodes, edges)

def car_fig():
    nodes = {"Car": (250, 156, "class"), "VW": (250, 112, "class"), "Golf": (250, 68, "class"), "TDi": (250, 24, "class"),
             "C637SRK": (440, 24, "ind"), "Wheel ×4": (80, 176, "val"), "Engine": (80, 146, "val"), "petrol or diesel": (420, 166, "val"),
             "Germany": (420, 120, "val"), "yes": (400, 76, "val"), "no": (480, 76, "val"), "diesel": (80, 66, "val"), "4": (80, 36, "val"),
             "1.8 L": (80, 8, "val")}
    edges = [("VW", "Car", "isa"), ("Golf", "VW", "isa"), ("TDi", "Golf", "isa"), ("C637SRK", "TDi", "instance"),
             ("Car", "Wheel ×4", "haspart"), ("Car", "Engine", "haspart"), ("Car", "petrol or diesel", "fuel"), ("VW", "Germany", "manufactured_in"),
             ("Golf", "yes", "sunroof"), ("C637SRK", "no", "sunroof"), ("TDi", "diesel", "fuel"), ("TDi", "4", "cylinders"),
             ("TDi", "1.8 L", "engine_capacity")]
    return net_fig(W, 190, nodes, edges)

def exam_fig():
    nodes = {"LivingBeing": (300, 170, "class"), "Invertebrate": (90, 170, "class"), "Bird": (450, 120, "class"), "Insect": (250, 120, "class"),
             "FlyingInsect": (120, 70, "class"), "Apterygote": (270, 70, "class"), "Ant": (380, 70, "ind"), "Nest": (470, 70, "val"),
             "Fly": (80, 16, "ind"), "Dragonfly": (180, 16, "ind"), "Silverfish": (270, 16, "ind"), "Wings": (30, 104, "val"),
             "fly": (30, 40, "val"), "no": (380, 22, "val")}
    edges = [("Bird", "LivingBeing", "ako"), ("Insect", "LivingBeing", "ako"), ("Insect", "Invertebrate", "ako"), ("FlyingInsect", "Insect", "ako"),
             ("Apterygote", "Insect", "ako"), ("Ant", "Insect", "is_a"), ("Fly", "FlyingInsect", "is_a"), ("Dragonfly", "FlyingInsect", "is_a"),
             ("Silverfish", "Apterygote", "is_a"), ("Bird", "Nest", "can_build"), ("Ant", "Nest", "can_build"), ("FlyingInsect", "Wings", "has"),
             ("FlyingInsect", "fly", "can"), ("Apterygote", "no", "has_wings")]
    return net_fig(W, 186, nodes, edges, legend=(440, 180))

def cbr_fig():
    d = Drawing(W, 150)
    cx, cy = 250, 76
    d.add(Ellipse(cx, cy, 70, 30, fillColor=LIGHT, strokeColor=NAVY, strokeWidth=1.2))
    d.add(S("Case base", cx, cy + 3, 9.5, NAVY, "Body-B")); d.add(S("(past problems + solutions)", cx, cy - 9, 7.4, GREY))
    st4 = [("1. RETRIEVE", "find the most similar past case", 90, 126, NAVY), ("2. REUSE", "copy / adapt its solution", 410, 126, TEAL),
           ("3. REVISE", "test it; repair if wrong", 410, 22, AMBER), ("4. RETAIN", "store the new solved case", 90, 22, PINK)]
    for t, sub, x, y, col in st4:
        d.add(Rect(x - 74, y - 14, 148, 30, rx=6, ry=6, fillColor=colors.white, strokeColor=col, strokeWidth=1.2))
        d.add(S(t, x, y + 3, 9, col, "Body-B")); d.add(S(sub, x, y - 8, 7.3, GREY))
    arrow(d, 164, 126, 336, 126, col=GREY); arrow(d, 410, 112, 410, 38, col=GREY); arrow(d, 336, 22, 164, 22, col=GREY)
    arrow(d, 90, 38, 90, 112, col=GREY)
    d.add(S("new problem →", 90, 144, 7.8, NAVY, "Body-I")); d.add(S("→ solved problem", 470, 66, 7.8, AMBER, "Body-I"))
    arrow(d, 150, 34, cx - 48, cy - 22, col=PINK, w=1); arrow(d, cx - 46, cy + 22, 140, 112, col=NAVY, w=1)
    return d

def mbd_fig():
    d = Drawing(W, 100)
    d.add(Rect(30, 24, 230, 54, fillColor=None, strokeColor=GREY, strokeWidth=1.2))
    d.add(Rect(20, 36, 20, 30, fillColor=LIGHT, strokeColor=NAVY, strokeWidth=1.1)); d.add(S("B", 30, 47, 9, NAVY, "Body-B"))
    d.add(S("battery", 30, 12, 7.2, GREY))
    d.add(Rect(120, 66, 24, 24, fillColor=LIGHT, strokeColor=NAVY, strokeWidth=1.1)); d.add(S("S", 132, 75, 9, NAVY, "Body-B"))
    d.add(S("switch: closed", 132, 54, 7.2, GREY))
    d.add(Circle(220, 78, 12, fillColor=HexColor("#EEEEEE"), strokeColor=AMBER, strokeWidth=1.2)); d.add(S("L", 220, 75, 9, AMBER, "Body-B"))
    d.add(S("bulb: observed OFF", 220, 54, 7.2, RED))
    tx = 290
    for k, t in enumerate(["Model:  light ⇔ ok(B) ∧ ok(S) ∧ ok(L)", "Prediction: ON.   Observation: OFF.", "Minimal diagnoses (computed):",
                           "{B},  {S},  {L}   (one faulty part each)", "Battery measured OK:  {S},  {L}"]):
        d.add(S(t, tx, 84 - k * 16, 8, NAVY if k in (0, 2) else (RED if k == 1 else colors.black), "Sym" if k == 0 else "Body", "start"))
    return d

# ================================================================ document
doc = make_doc(OUT, "Week 9  ·  Knowledge representation", "Week 9: Knowledge Representation, Semantic Networks and Frames - Revision notes",
               "ICT 2210Y(3) revision notes: categories, inheritance, semantic networks, frames, defaults, production rules, CBR, model-based reasoning")
S_ = []
S_ += [Cover("ICT 2210Y(3)  ·  SEMESTER 1  ·  WEEK 9", "Knowledge Representation:", "Nets, Frames and Rules",
             "Categories, inheritance, semantic networks, frames, defaults, case- and model-based reasoning",
             "Sources: AI_knowledge_represntation (B Durgahee), Tutorial 6, final exam 2026 Q2(a), AIMA Ch 12"),
       Spacer(1, 10)]
S_.append(P("<b>Learning outcomes for this week</b> (from the module catalogue):", BODY))
S_ += bullets([f"{BOX} <b>Compare common models for structured knowledge representation</b>: their strengths and weaknesses.",
               f"{BOX} <b>Apply logical, semantic-network, frame and production-rule representations</b> to a scenario.",
               f"{BOX} <b>Explain the difference between rule-based, case-based and model-based reasoning.</b>"])
S_.append(Spacer(1, 2))
S_.append(P("<b>How the boxes work</b>", H3))
S_ += [legend_table(), Spacer(1, 8)]
TOC = [("1", "What a representation must do"), ("2", "Categories and objects in FOL"), ("3", "Composition and prototypes"),
       ("4", "Hierarchies and inheritance"), ("5", "Semantic networks: Tom the cat"), ("6", "What nodes and links mean"),
       ("7", "Inference in semantic networks"), ("8", "Frames"), ("9", "Defaults, exceptions, conflicts"),
       ("10", "Tutorial 6(a): blood vessels, four ways"), ("11", "Tutorial 6(b): cars and the demon"), ("12", "Final exam 2026 Q2(a), worked"),
       ("13", "Production rules as a representation"), ("14", "Rule-, case- and model-based reasoning"), ("15", "Comparing the representations"),
       ("16", "Beyond: description logics, ontologies"), ("17", "Exam technique"), ("18", "Revision questions"),
       ("19", "Practice problems (answers after)"), ("20", "One-page summary")]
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
S_.append(box("warn", "Week numbers and link names", ["The deck is titled \"Week 8: Knowledge Representation &amp; AI Approaches\"; the catalogue puts it in week 9. "
              "Its last third (the ML pipeline and evaluation) belongs to week 17 and is not repeated here.",
              "<b>\"isa\" means opposite things in the two sources.</b> The lecture (and the 2026 exam) use <b>is_a</b> for an individual → its class and "
              "<b>ako</b> (a kind of) for a class → a bigger class. Tutorial 6 uses <b>instance</b> for individual → class and <b>isa</b> for subclass. "
              "Always say which convention you use; follow the question's own names."]))

# ---------------------------------------------------------------- 1
S_ += section(1, "What a representation must do", "lecture slides  ·  AIMA 12")
S_.append(P("The goal of knowledge representation (KR) is <b>common-sense reasoning</b>: storing what an agent knows so that it can draw new conclusions. "
            "The kinds of knowledge to store: <b>objects</b>, <b>events</b>, <b>procedures</b> (how to do things), <b>relations</b>, "
            "<b>mental states</b> (beliefs, goals) and <b>meta-knowledge</b> (knowledge about knowledge, e.g. how reliable a fact is)."))
S_.append(KeepTogether([table([["Property (lecture)", "Meaning", "Ask yourself"],
                 ["Representational adequacy", "can it express all the knowledge needed?", "can I say \"not\", \"some\", \"usually\", time?"],
                 ["Inferential adequacy", "can new knowledge be derived from it?", "can I get from facts to conclusions?"],
                 ["Inferential efficiency", "can the inferences be made quickly?", "are useful inferences cheap (e.g. inheritance)?"],
                 ["Acquisitional efficiency", "can new knowledge be added easily (ideally automatically)?", "can an expert or a program extend it?"]],
                [120, 200, W - 320]), P("Table 1. The four properties: section 15 rates every representation against them.", CAP)]))
S_.append(box("deeper", "Go deeper: the logic behind it  ·  the trade-off that drives the whole week", [
    "There is a tension between <b>expressiveness</b> and <b>efficiency</b>. Full first-order logic (weeks 7-8) can say almost anything, but inference "
    "in it is undecidable. Semantic networks and frames give up some expressiveness (no general negation or disjunction) and get back fast, "
    "predictable inference: inheritance is just following links upward. Description logics (section 16) make this trade precise: each added "
    "construct is chosen so that subsumption stays decidable."]))

# ---------------------------------------------------------------- 2
S_ += section(2, "Categories and objects in FOL", "lecture slides  ·  AIMA 12.2")
S_.append(P("Much reasoning happens at the level of <b>categories</b> (\"basketballs\", \"cats\"), not individuals. Two ways to write \"BB9 is a basketball\":"))
S_ += bullets(["as a <b>predicate</b>: Basketballs(BB9);",
               "by <b>reifying</b> the category into an object: Member(BB9, Basketballs), abbreviated <b>BB9 ∈ Basketballs</b>. Now we can say things "
               "<i>about</i> the category itself: Subset(Basketballs, Balls), abbreviated <b>Basketballs ⊂ Balls</b>; Population(Cats) = ...",
               "A <b>taxonomy</b> is a system of categories and subcategories (biology's kingdom → ... → species; library classification)."])
S_.append(KeepTogether([table([["Relation between categories", "Meaning", "Holds in the toy example?"]] +
                              [[a, b, f"{TICK} yes" if v else f"{CROSS} no"] for a, b, v in CATREL], [220, 170, W - 390]),
                        P("Table 2. The slide's three relations, checked on small sets. Partition = Disjoint + ExhaustiveDecomposition. "
                          "With one dual citizen, Americans/Canadians/Mexicans covers NorthAmericans but is not a partition.", CAP)]))
S_.append(box("def", "Definitions (AIMA 12.2)", [
    "<b>Disjoint(s)</b> ⇔ no two members of the set of categories s share an object.  <b>ExhaustiveDecomposition(s, c)</b> ⇔ every member of c is in "
    "some category of s.  <b>Partition(s, c)</b> ⇔ Disjoint(s) ∧ ExhaustiveDecomposition(s, c)."]))

# ---------------------------------------------------------------- 3
S_ += section(3, "Composition and prototypes", "lecture slides  ·  AIMA 12.2")
S_.append(P("<b>PartOf</b> relates a part to a whole and is <b>transitive</b>. The slide's chain: Bucharest → Romania → EasternEurope → Europe → Earth. "
            f"Closing it under transitivity gives {len(PARTC)} PartOf facts from 4, including PartOf(Bucharest, Earth)."))
S_.append(P("<b>Structure as well as parts</b>: the slide defines a biped as something with exactly two legs and a body, both legs attached to the body:"))
S_.append(P("Biped(a) ⇒ ∃l<sub>1</sub>, l<sub>2</sub>, b  Leg(l<sub>1</sub>) ∧ Leg(l<sub>2</sub>) ∧ Body(b) ∧ PartOf(l<sub>1</sub>, a) ∧ PartOf(l<sub>2</sub>, a) ∧ "
            "PartOf(b, a) ∧ Attached(l<sub>1</sub>, b) ∧ Attached(l<sub>2</sub>, b) ∧ l<sub>1</sub> ≠ l<sub>2</sub> ∧ "
            "[∀l<sub>3</sub> Leg(l<sub>3</sub>) ∧ PartOf(l<sub>3</sub>, a) ⇒ (l<sub>3</sub> = l<sub>1</sub> ∨ l<sub>3</sub> = l<sub>2</sub>)]",
            st("fm", parent=BODY, leftIndent=14, textColor=NAVY)))
S_.append(P("Checked on three creatures: " + "; ".join(f"{n}: <b>{'biped' if v else 'not a biped'}</b>" for (n, _, _), v in zip(BIP, BIPV)) +
            ". The last clause (no third leg) and the ≠ are what make \"exactly two\" work, as in week 7's counting formulas."))
S_.append(P("<b>Prototypes.</b> Natural categories are hard to define exactly (what is a \"chair\"? a \"game\"?). Instead we describe <b>typical members</b>: "
            "typical birds fly, even though penguins and ostriches do not. This is the idea that defaults (section 9) make precise."))
S_.append(box("warn", "The prototype formula on the slide uses ∃ with ⇒", [
    "The slide writes ∃b ∈ Typical(Bird) → CanFly(b). The intended meaning, \"typical birds fly\", is <b>∀b (b ∈ Typical(Birds) ⇒ CanFly(b))</b>.",
    "∃ with ⇒ is week 7's classic slip: it is true as soon as anything is not a typical bird. Checked: in a model with a typical bird that cannot fly "
    f"and a rock, the slide's formula is {('T' if proto_slide else 'F')} and the intended one is {('T' if proto_right else 'F')}."]))

# ---------------------------------------------------------------- 4
S_ += section(4, "Hierarchies and inheritance", "lecture slides")
S_.append(P("Arrange categories in a hierarchy and let members <b>inherit</b> the properties of their categories: \"reasoning along paths\", the transitive "
            "closure of IS-A. Clyde is an elephant, elephants are grey, so Clyde is grey: one fact about Elephant serves every elephant."))
S_.append(fig(ele_fig(), "Figure 1. Left: the slide's strict-inheritance graph. Right: Ernest, with multiple inheritance (two parents)."))
S_.append(table([["Query", "Answer (inheritance engine)"],
                 ["colour of Clyde", answer(ELE, "Clyde", "colour")], ["colour of Ben", answer(ELE, "Ben", "colour")],
                 ["has (Ben)", answer(ELE, "Ben", "has")], ["everything Ernest inherits from", ", ".join(ancestors(ERN, "Ernest"))]], [150, W - 150]))
S_.append(Spacer(1, 6))
S_ += bullets(["<b>Strict inheritance</b>: every property reachable upward holds, no exceptions. Simple and fast, but it cannot express \"is not\": "
               "a link only ever adds properties.",
               "<b>Multiple inheritance</b>: Ernest is a Student <i>and</i> an Employee, so he inherits from both (Academic, Taxpayer, Salaried ...). "
               "Fine while the parents agree; trouble when they disagree (section 9)."])
S_.append(box("warn", "\"Represent is not\" on the multiple-inheritance slide is a fragment", "It most likely means that strict inheritance <b>cannot represent "
              "negative links</b>: Ernest would inherit both Academic and Illiterate, and nothing in the net can say one excludes the other. Reword it "
              "this way rather than copying the fragment."))

# ---------------------------------------------------------------- 5
S_ += section(5, "Semantic networks: Tom the cat", "lecture slides  ·  AIMA 12.5.1")
S_.append(P("A <b>semantic network</b> is a graph: <b>nodes</b> are objects or categories, <b>labelled arcs</b> are relations. It is an alternative notation "
            "for (part of) predicate logic, easy to draw and to read. The lecture's example:"))
S_.append(P("<i>Tom is a cat. Tom caught a bird. Tom is owned by John. Tom is ginger. Cats like cream. The cat sat on the mat. A cat is a mammal. "
            "A bird is an animal. All mammals are animals. Mammals have fur.</i> (Fido the dog is added for section 7.)", SMALL))
S_.append(fig(tom_fig(), "Figure 2. The Tom net. Class nodes are boxes, individuals ovals, values rounded tags; ako and is_a arcs are coloured."))
TR_ROWS = [["Arc", "Logical reading (generated from the triple)"]] + [[f"{s} —{r}→ {o}", f] for s, r, o, f in TOM_READ]
S_.append(KeepTogether([table(TR_ROWS, [170, W - 170]),
                        P("Table 3. Every arc read as logic. is_a = membership, ako = subset (∀ ⇒), a property on a class = a ∀ rule, on an individual = a fact.", CAP)]))
S_.append(box("def", "Existentials become nodes (Skolem constants, week 8)", [
    "\"Tom caught a bird\" is ∃x (Bird(x) ∧ Caught(Tom, x)). A net cannot draw ∃, so it draws a <b>new individual node Bird1</b>: Bird(Bird1) ∧ Caught(Tom, Bird1). "
    "Bird1 is exactly a Skolem constant. Likewise \"the cat sat on the mat\", ∃x ∃y (Cat(x) ∧ Mat(y) ∧ SatOn(x, y)), becomes Cat1 —sat_on→ Mat1."]))

# ---------------------------------------------------------------- 6
S_ += section(6, "What nodes and links mean", "lecture slides")
S_.append(P("The commonest error in a semantic net is a node that is sometimes a class and sometimes an individual. The slide's own warning: a node \"Cat\" "
            "drawn once may be read as \"a single (nameless) cat\" <i>and</i> as the whole class. That ambiguity is the thing to avoid, not to copy."))
S_.append(table([["Link", "From → to", "Logic", "Frames call it", "Tutorial 6 calls it"],
                 ["is_a", "individual → class", "Cat(Tom)  (Tom ∈ Cats)", "instance", "instance"],
                 ["ako (a kind of)", "class → class", "∀x Cat(x) ⇒ Mammal(x)  (Cats ⊂ Mammals)", "subclass", "isa"],
                 ["any other label", "node → node or value", "a binary relation, e.g. Colour(Tom, Ginger)", "a slot", "a slot (haspart, ...)"]],
                [70, 100, 170, 70, W - 410]))
S_.append(Spacer(1, 6))
S_.append(box("exam", "How the 2026 exam phrased it", "\"Use ako (a kind of) and is_a (IS) for different types of relationships.\" Marks go to choosing the "
              "right one on every arc: <b>class → class is ako</b>, <b>individual → class is is_a</b>. Draw the two kinds of node differently and label every arc."))

# ---------------------------------------------------------------- 7
S_ += section(7, "Inference in semantic networks", "lecture slides")
S_.append(P("The main inference is <b>inheritance</b>: to find property P of node n, look at n; if it is not there, follow is_a to n's class, then ako links "
            "upward, and take the <b>first</b> (nearest) value found. This is what the engine behind these notes does, level by level."))
S_.append(table([["Question", "Path followed", "Answer (computed)"],
                 ["Does Tom have fur?", "Tom —is_a→ Cat —ako→ Mammal —has→ Fur", answer(TOM, "Tom", "has")],
                 ["Does Fido have fur?", "Fido —is_a→ Dog —ako→ Mammal —has→ Fur", answer(TOM, "Fido", "has")],
                 ["What does Tom like?", "Tom —is_a→ Cat —likes→ Cream", answer(TOM, "Tom", "likes")],
                 ["What does Fido like?", "no likes arc on Fido, Dog, Mammal or Animal", answer(TOM, "Fido", "likes")],
                 ["Is Tom an animal?", "Tom → Cat → Mammal → Animal", f"{TICK} yes (ancestors: {', '.join(ancestors(TOM, 'Tom'))})"]],
                [110, 230, W - 340]))
S_.append(Spacer(1, 6))
S_.append(box("deeper", "Go deeper: the logic behind it  ·  inheritance is a fast, special-purpose proof", [
    "\"Tom has fur\" is a two-step modus ponens chain in logic: Cat(Tom), ∀x Cat(x) ⇒ Mammal(x), ∀x Mammal(x) ⇒ Has(x, Fur). The net finds it by walking "
    "two links, with no search over rules. That is the inferential efficiency of nets.",
    "\"Unknown\" for Fido's likes is <b>not</b> \"Fido likes nothing\". A net answers only what is reachable; treating unreachable as false is the "
    "<b>closed-world assumption</b>, which databases make and logic does not."]))

# ---------------------------------------------------------------- 8
S_ += section(8, "Frames", "lecture slides  ·  Minsky 1975")
S_.append(P("A <b>frame</b> bundles everything about one class or instance: a name plus <b>slots</b> with <b>fillers</b>. Frames are linked by "
            "<b>subclass</b> (specialisation) and <b>instance</b> links, and inherit along them exactly like a net. A filler can be:"))
S_ += bullets(["a <b>value</b> (Colour: Black), possibly a <b>default</b> that a lower frame may override;",
               "a <b>pointer to another frame</b> (Owns: Tweety), which is how frames form a network;",
               "a <b>procedure</b> (a <b>demon</b>): <b>if-needed</b> computes the value when asked (section 11), <b>if-added</b> runs when a value is stored "
               "(e.g. update a total), <b>if-removed</b> when it is deleted.",
               "<b>Facets</b> refine a slot: its type, its range, its default, its demons."])
S_.append(fig(birds_fig(), "Figure 3. The lecture's Birds / Vet / Owners example as a net (frame naming: subclass and instance)."))
BF = frames_from(BIRDS, ["Birds", "Ravens", "Pet Canaries", "Edgar", "Tweety", "Cheepy", "Person", "Vet", "Sally", "John", "Mary"], classes=BIRD_CLASSES)
S_.append(KeepTogether([grid(BF[:6], 3), grid(BF[6:], 3),
                        P("Figure 4. The same knowledge as frames, generated from the net's triples: the two views carry identical information.", CAP)]))
S_.append(table([["Query", "Answer (computed)"], ["colour of Tweety", answer(BIRDS, "Tweety", "colour")],
                 ["can Edgar fly?", answer(BIRDS, "Edgar", "flying")], ["planet of Sally", answer(BIRDS, "Sally", "planet")],
                 ["Cheepy's vet", answer(BIRDS, "Cheepy", "vet")]], [150, W - 150]))
S_.append(Spacer(1, 6))
S_.append(box("warn", "Frame typo on the slide", "Cheepy's slot is printed \"Vett: Sally\". It is <b>Vet: Sally</b>."))
S_.append(box("lect", "When to use which (lecture)", "Frames suit <b>structured, causal</b> knowledge and describing <b>devices</b> (a car, with its parts and "
              "computed slots). Semantic nets suit <b>broad</b>, loosely connected knowledge. Underneath they are the same idea: a frame is a node together "
              "with all its outgoing arcs."))

# ---------------------------------------------------------------- 9
S_ += section(9, "Defaults, exceptions and conflicts", "AIMA 12.6  ·  not in the slides")
S_.append(P("Real categories have exceptions. <b>Default inheritance</b> stores \"usually\" values high up and lets a more specific node <b>override</b> them: "
            "the nearest value wins. This makes inheritance <b>non-monotonic</b>: adding \"Opus is a penguin\" withdraws the conclusion \"Opus flies\", "
            "which ordinary logic (week 8) can never do."))
S_.append(table([["Query", "Answer (computed)", "Why"],
                 ["Does Rocky the robin fly?", answer(PENG, "Rocky", "flies"), "nothing below Bird says otherwise"],
                 ["Does Opus the penguin fly?", answer(PENG, "Opus", "flies"), "Penguin's own value overrides Bird's default"],
                 ["Does Opus have feathers?", answer(PENG, "Opus", "has"), "a strict property, still inherited"],
                 ["Is Nixon a pacifist?", answer(NIXON, "Nixon", "pacifist"), "Quaker and Republican are equally near"]],
                [120, 200, W - 320]))
S_.append(Spacer(1, 6))
S_.append(box("beyond", "The Nixon diamond and the two fixes (AIMA 12.6)", [
    "Nixon is a Quaker (Quakers are pacifists, by default) and a Republican (Republicans are not, by default). Both parents are one step away, "
    "so \"nearest wins\" cannot decide: this is the classic conflict of <b>multiple inheritance with defaults</b>.",
    "<b>Default logic</b> (Reiter 1980) writes rules like Bird(x) : Flies(x) / Flies(x) (\"if x is a bird and it is consistent to assume it flies, "
    "conclude it flies\") and gives Nixon <b>two extensions</b>. <b>Circumscription</b> (McCarthy 1980) adds an abnormality predicate, "
    "Bird(x) ∧ ¬Abnormal(x) ⇒ Flies(x), and assumes as few abnormal things as possible. Section 10 shows the Ab trick working."]))

# ---------------------------------------------------------------- 10
S_ += section(10, "Tutorial 6(a): blood vessels, four ways", "Tutorial6.pdf  ·  Q1(a)")
S_.append(P("<i>\"The aorta is a particular kind of artery which has a diameter of 2.5 cm. An artery is a kind of blood vessel. An artery always has a muscular "
            "wall, and generally has a diameter of 0.4 cm. A vein is a kind of blood vessel, but has a fibrous wall. Blood vessels all have tubular form "
            "and contain blood.\"</i> (Tutorial naming: isa = subclass.)", SMALL))
S_.append(fig(vessel_fig(), "Figure 5. (1) The semantic network. \"Generally\" marks the 0.4 cm diameter as a default."))
S_.append(KeepTogether([grid([frame_box("BloodVessel", [("form", "tubular", ""), ("contains", "blood", "")], w=W / 4 - 6),
                              frame_box("Artery", [("isa", "BloodVessel", ""), ("wall", "muscular", "always"), ("diameter", "0.4 cm", "default")], w=W / 4 - 6),
                              frame_box("Aorta", [("isa", "Artery", ""), ("diameter", "2.5 cm", "overrides")], w=W / 4 - 6),
                              frame_box("Vein", [("isa", "BloodVessel", ""), ("wall", "fibrous", "")], w=W / 4 - 6)], 4),
                        P("Figure 6. (2) The frames: each frame lists only its own slots; everything else is inherited.", CAP)]))
S_.append(table([["Query", "Answer (computed by inheritance)"]] + [[f"{r} of {n}", a] for (n, r), a in zip(VQ, VA)], [150, W - 150]))
S_.append(Spacer(1, 6))
S_.append(P("<b>(3) Logic.</b> ∀x Aorta(x) ⇒ Artery(x); ∀x Artery(x) ⇒ BloodVessel(x); ∀x Vein(x) ⇒ BloodVessel(x); ∀x BloodVessel(x) ⇒ Form(x, Tubular) ∧ "
            "Contains(x, Blood); ∀x Artery(x) ⇒ Wall(x, Muscular); ∀x Vein(x) ⇒ Wall(x, Fibrous); ∀x Aorta(x) ⇒ Diameter(x, 2.5). The default is the hard part:"))
S_.append(box("deeper", "Go deeper: the logic behind it  ·  why \"generally\" breaks plain logic", [
    "Write the default naively as ∀x Artery(x) ⇒ Diameter(x, 0.4). Since a vessel has one diameter, an aorta would need both 0.4 and 2.5: the KB has "
    f"<b>{len(NAIVE_AORTA)} models</b> containing an aorta, so it is inconsistent (checked).",
    f"With an abnormality predicate, ∀x Artery(x) ∧ ¬Ab(x) ⇒ Diameter(x, 0.4) and ∀x Aorta(x) ⇒ Ab(x), there are {len(AB_AORTA)} model(s) with an aorta, "
    "every one with diameter 2.5 and a muscular wall; and an ordinary artery assumed not abnormal gets 0.4 (checked). That is circumscription in miniature."]))
S_.append(P("<b>(4) Production rules.</b> IF x isa Artery THEN wall(x) = muscular.  IF x isa Artery AND diameter(x) unknown THEN diameter(x) = 0.4 cm.  "
            "IF x isa Aorta THEN diameter(x) = 2.5 cm.  The \"unknown\" test plus firing the more specific rule first (specificity, week 8) gives the override."))

# ---------------------------------------------------------------- 11
S_ += section(11, "Tutorial 6(b): cars and the demon", "Tutorial6.pdf  ·  Q1(b)")
S_.append(P("<i>Cars have 4 wheels, are moved by an engine and run on fuel (petrol or diesel). VW is a type of car, made in Germany. Golf is a type of VW with a "
            "sunroof. TDi is a type of Golf that runs on diesel, with 4 cylinders and a 1.8 litre engine. My car C637SRK is a Golf TDi without a sunroof. "
            "Cylinder size = engine capacity / number of cylinders.</i> Relations: instance, isa, haspart.", SMALL))
S_.append(fig(car_fig(), "Figure 7. (i) The semantic network for the cars."))
S_.append(KeepTogether([grid([frame_box("Car", [("haspart", "Wheel ×4, Engine", ""), ("moved_by", "Engine", ""), ("fuel", "petrol or diesel", ""),
                                                ("cylinder_size", "if-needed: CalculateSize", "demon")]),
                              frame_box("C637SRK", [("instance", "TDi", ""), ("sunroof", "no", "overrides Golf"),
                                                    ("cylinder_size", f"{CS:.2f} L", "computed on demand")], "instance"),
                              frame_box("CalculateSize(frame1, frame2)", [("attached to", "Car.cylinder_size", ""), ("kind", "if-needed demon", ""),
                                                                          ("returns", "engine_capacity / cylinders", ""),
                                                                          ("inputs", "looked up from frame1 by inheritance", "")], "procedure", col=PINK)], 3),
                        P(f"Figure 8. (ii) The frames for Car and C637SRK, and the demon. For C637SRK both inputs are inherited from {CS_FROM1}: "
                          f"1.8 / 4 = {CS:.2f} L per cylinder (450 cc).", CAP)]))
S_.append(table([["Slot of C637SRK", "Answer (computed by inheritance)"]] +
                [[r, (", ".join(CAR_PARTS) + " (both from Car)") if r == "haspart" else CA[r]] for r in CQ] +
                [["cylinder_size", f"{CS:.2f} L (the demon, inputs from {CS_FROM1})"]], [150, W - 150]))
S_.append(Spacer(1, 6))
S_.append(box("exam", "Assumptions to state (the tutorial asks for them)", [
    "frame1 = the car asked about (C637SRK); frame2 = the frame the inputs come from (TDi). \"A particular type of\" is read as a subclass (isa); "
    "C637SRK is an instance. C637SRK's sunroof = no <b>overrides</b> Golf's yes; TDi's fuel = diesel <b>narrows</b> Car's petrol-or-diesel.",
    "The demon is attached to the <b>class</b> (Car) so that every car, present or future, gets it by inheritance."]))

# ---------------------------------------------------------------- 12
S_ += section(12, "Final exam 2026 Q2(a), worked", "20 May 2026  ·  7 marks")
S_.append(P("<i>\"A bird and an insect form part of living-being. However, insects are a subset of invertebrates. An ant, a fly and a dragonfly are insects. "
            "A bird and an ant can build a nest. A fly and a dragonfly are flying insects with wings. All apterygotes are insects and a silverfish is a "
            "wingless apterygote.\"</i> Use ako and is_a.", SMALL))
S_.append(fig(exam_fig(), "Figure 9. A model answer: ako for class → class, is_a for the four named insects."))
S_.append(table([["Question you can now answer", "Answer (computed)"]] + [[f"{r} of {n}", a] for (n, r), a in zip(EQ, EA)] +
                [["everything Silverfish is", ", ".join(ancestors(EXAM, "Silverfish"))]], [180, W - 180]))
S_.append(Spacer(1, 6))
S_.append(box("tip", "Choices to state in the answer", [
    "Ant, fly, dragonfly and silverfish are species, so drawing them with <b>ako</b> is defensible; the question asks for <b>both</b> link types, so treat the "
    "four named creatures as the individuals (is_a) and say so. \"Flying insects with wings\" needs a new class FlyingInsect; \"wingless\" goes on "
    "Apterygote (all apterygotes are wingless) or on Silverfish; either way Silverfish gets has_wings = no, never FlyingInsect's Wings."]))

# ---------------------------------------------------------------- 13
S_ += section(13, "Production rules as a representation", "links to week 8")
S_.append(P("A <b>production rule</b> is IF <i>condition</i> THEN <i>action</i>: the action may add a fact, change a slot or ask the user. A production system "
            "is a rule base + working memory + an interpreter running the match → resolve → act cycle (week 8). As a representation, rules capture "
            "<b>procedural</b> and <b>heuristic</b> knowledge (\"if the engine cranks but does not start, check the fuel\") that nets and frames do not."))
S_.append(P("<b>The cars as rules.</b> " + "  ".join(f"<b>{n}</b>: IF x is a {c} THEN {s}(x) = {v}." for n, c, s, v in PR), SMALL))
S_.append(table([["Interpreter", "sunroof", "fuel", "What went wrong / right"],
                 ["rule order, overwrite any slot", NAIVE_RUN["sunroof"], NAIVE_RUN["fuel"],
                  "P1 overwrote the car's own \"no\"; P3 (general) fired after P2 and overwrote diesel"],
                 ["most specific class first, never overwrite a filled slot", GOOD_RUN["sunroof"], GOOD_RUN["fuel"],
                  "the same answers as frame inheritance (section 11)"]], [170, 50, 90, W - 310]))
S_.append(Spacer(1, 6))
S_.append(box("deeper", "Go deeper: the logic behind it  ·  exceptions cost the same everywhere", "Frames get exceptions from \"nearest value wins\"; rules get them "
              "from conflict resolution (specificity) plus a \"slot is empty\" test; logic needs abnormality predicates (section 10). It is the same "
              "non-monotonic idea three times: a more specific piece of knowledge silences a general one."))

# ---------------------------------------------------------------- 14
S_ += section(14, "Rule-, case- and model-based reasoning", "lecture slides  ·  the third learning outcome")
S_.append(table([["", "Rule-based", "Case-based (CBR)", "Model-based"],
                 ["Knowledge is", "IF-THEN rules from experts", "a library of past cases and their solutions", "a model of how the system works"],
                 ["Reasoning", "chain rules forward (facts → conclusions) or backward (goal → facts)",
                  "retrieve the most similar case, adapt its solution", "simulate the model; compare prediction with observation"],
                 ["Lecture's example", "chatbots, customer targeting", "Google Maps journey times from past trips", "monitoring, control, diagnosis"],
                 ["Strength", "transparent, explainable (WHY / HOW)", "no need to understand the domain; learns by storing cases",
                  "handles new faults never seen before; principled"],
                 ["Weakness", "brittle outside its rules; rule base hard to maintain", "needs a good similarity measure and many cases",
                  "a correct model is expensive to build"]], [70, 140, 150, W - 360]))
S_.append(Spacer(1, 6))
S_.append(fig(cbr_fig(), "Figure 10. The CBR cycle (Aamodt and Plaza 1994): retrieve, reuse, revise, retain."))
CB_ROWS = [["Case", "km", "hour", "rush", "rain", "time (min)", "distance to query (computed)"]]
dmap = {c[0]: dv for dv, c in CD}
for c in CASES: CB_ROWS.append([c[0], str(c[1]), f"{c[2]}:00", str(rush(c[2])), str(c[3]), str(c[4]), f"{dmap[c[0]]:.3f}"])
S_.append(KeepTogether([P(f"<b>Worked CBR example (journey times, like the lecture's Google Maps).</b> Query: {Q1[0]} km at {Q1[1]}:00, no rain. "
                          "Similarity is week 6's Euclidean distance on scaled features: d = √[(Δkm/10)² + Δrush² + Δrain²].", BODY),
                        table(CB_ROWS, [40, 40, 50, 40, 40, 60, W - 270]),
                        P(f"Table 4. <b>Retrieve</b>: {BEST[0]} is nearest (d = {CD[0][0]:.1f}). <b>Reuse</b>: its {BEST[4]} min, adapted for distance: "
                          f"{BEST[4]} × {Q1[0]}/{BEST[1]} = {ADAPT:.2f} ≈ {round(ADAPT)} min. <b>Revise</b>: if the trip actually takes, say, 52 min, correct it. "
                          "<b>Retain</b>: store the new case. Retrieval is 1-nearest-neighbour (week 12).", CAP)]))
S_.append(P("<b>Model-based diagnosis.</b> A torch: battery, switch and bulb in series. The model predicts the light is on when all three are OK and the switch "
            "is closed. Observing \"off\" contradicts the prediction; a <b>diagnosis</b> is a minimal set of faulty components that restores consistency."))
S_.append(fig(mbd_fig(), "Figure 11. Model-based diagnosis, computed by trying every ok/faulty assignment and keeping the minimal ones."))

# ---------------------------------------------------------------- 15
S_ += section(15, "Comparing the representations", "the first learning outcome")
CMP = [["", "Logic (FOL)", "Semantic networks", "Frames", "Production rules"],
       ["Representational adequacy", "high: ¬, ∨, ∃, ∀, any relation", "low-medium: binary relations, no ¬ or ∨ in general",
        "medium: structured objects, defaults, procedures", "medium: conditions and actions; facts only in working memory"],
       ["Inferential adequacy", "complete proof methods (resolution)", "inheritance only (plus spreading activation)",
        "inheritance + defaults + demons", "forward / backward chaining"],
       ["Inferential efficiency", "low: undecidable in general", "high: follow links", "high: slot look-up", "medium: matching many rules each cycle"],
       ["Acquisitional efficiency", "low: needs a logician", "high: easy to draw and extend", "medium: designing slots takes care",
        "medium: rules are natural for experts but interact"],
       ["Strengths", "precise semantics; sound and complete", "visual, intuitive, fast inheritance", "packages all knowledge of an object; defaults; procedures",
        "modular; explainable; good for heuristics"],
       ["Weaknesses", "no defaults; hard to read; slow", "ambiguous nodes and links; no quantifiers; hard to scale",
        "no standard semantics; multiple-inheritance conflicts", "rule interactions; brittle; conflict resolution needed"]]
S_.append(KeepTogether([table(CMP, [88, (W - 88) / 4, (W - 88) / 4, (W - 88) / 4, (W - 88) / 4]),
                        P("Table 5. The comparison the slides do not give, against the lecture's four properties.", CAP)]))
S_.append(box("exam", "Answering \"compare and contrast\"", "Pick two or three of the four properties, say how each representation fares, and give one example "
              "each (Tom the cat net; the C637SRK frame with its demon; a MYCIN-style rule). End with when you would choose each: frames for devices, nets "
              "for broad taxonomies, rules for expert heuristics, logic when you need exact proofs."))

# ---------------------------------------------------------------- 16
S_ += section(16, "Beyond: description logics and ontologies", "AIMA 12.1-12.3, 12.5  ·  not in the slides")
S_.append(box("beyond", "Description logics (DL)", [
    "A family of logics built to describe categories precisely while keeping inference decidable: the formal heir of nets and frames. Concepts "
    "(classes) are combined with ⊓ (and), ⊔ (or), ¬, and role restrictions: <b>Bachelor ≡ Man ⊓ ¬Married</b>; "
    "<b>Parent ≡ Person ⊓ ∃hasChild.Person</b>; <b>HappyParent ≡ Parent ⊓ ∀hasChild.Happy</b>.",
    "A <b>TBox</b> holds the definitions (like class frames), an <b>ABox</b> the facts about individuals (like instance frames). The key inferences are "
    "<b>subsumption</b> (is every Bachelor a Man? yes) and <b>classification</b> (place a new concept in the hierarchy automatically). The web ontology "
    "language <b>OWL</b> is a description logic; medical ontologies such as SNOMED CT use one."]))
S_.append(box("beyond", "Ontological engineering (AIMA 12.1-12.3)", [
    "An <b>upper ontology</b> gives the general framework: Anything → AbstractObjects (sets, numbers, categories) and GeneralizedEvents (intervals, places, "
    "physical objects, processes). Measurements (Length(L1) = Inches(1.5)), substances vs objects (\"some butter\" vs \"a basket\"), and "
    "<b>events</b> in time (the event calculus: Happens(e, i), Initiates, Terminates) all need their own representation.",
    "Large projects: Cyc (common sense, since 1984), WordNet (lexical), DBpedia and Wikidata (facts from Wikipedia), Google's Knowledge Graph."]))

# ---------------------------------------------------------------- 17
S_ += section(17, "Exam technique", "how a KR question is marked")
S_ += bullets(["<b>State your link convention</b> first (is_a / ako, or instance / isa), and use the question's names.",
               "<b>Two kinds of node</b>: draw classes and individuals differently; <b>label every arc</b>; put property values in their own small nodes.",
               "<b>Defaults and exceptions are the usual marking point</b>: mark \"generally / usually\" values as defaults and show the more specific value overriding.",
               "<b>Frames</b>: an instance or subclass slot first, then only the frame's own slots; inherited slots are left out unless overridden.",
               "<b>Demons</b>: name the slot it is attached to, its kind (if-needed / if-added), its formula, and where its inputs are inherited from.",
               "<b>\"Does X have P?\"</b>: give the path (X → class → superclass → P), as in section 7.",
               "<b>Logical form of an arc</b>: is_a = C(x); ako = ∀x A(x) ⇒ B(x); property on a class = ∀ rule; existential = a Skolem node."])
S_.append(box("exam", "Marks seen", "Final exam 2026 Q2(a): a 7-mark semantic network requiring both ako and is_a (section 12). Tutorial 6 is the model for "
              "nets and frames with defaults and a demon."))

# ---------------------------------------------------------------- 18
S_ += section(18, "Revision questions", "cover the right-hand column and test yourself")
QA = [("Name the four properties of a good representation.", "lecture", "Representational adequacy, inferential adequacy, inferential efficiency, acquisitional efficiency."),
      ("What is reification?", "Member(...)", "Turning a category into an object, so we can say Member(BB9, Basketballs) and facts about the category itself."),
      ("Define Partition(s, c).", "two parts", "Disjoint(s) ∧ ExhaustiveDecomposition(s, c): no overlap, and together they cover c."),
      ("Why is {Americans, Canadians, Mexicans} not a partition of NorthAmericans?", "dual citizens", "The sets can overlap, so they are not disjoint."),
      ("What property does PartOf have?", "Bucharest", "Transitivity: PartOf(Bucharest, Earth) follows from the chain."),
      ("Correct the slide's prototype formula.", "∀ with ⇒", "∀b (b ∈ Typical(Birds) ⇒ CanFly(b))."),
      ("What is inheritance?", "paths", "Reasoning along is_a/ako paths: a node gets the properties of its ancestors (transitive closure)."),
      ("What can strict inheritance not represent?", "is not", "Negation / exceptions: a link can only add properties."),
      ("is_a vs ako?", "individual vs class", "is_a: individual → class (membership). ako: class → class (subset)."),
      ("What does Tutorial 6's \"isa\" mean?", "careful", "Subclass (the lecture's ako); \"instance\" is membership."),
      ("Logical form of Cat —ako→ Mammal?", "subset", "∀x Cat(x) ⇒ Mammal(x)."),
      ("How does a net draw \"Tom caught a bird\"?", "Skolem", "A new individual node Bird1: Bird(Bird1) ∧ Caught(Tom, Bird1)."),
      ("Does Fido have fur? Give the path.", "up the links", "Yes: Fido is_a Dog ako Mammal has Fur."),
      ("What is a frame?", "slots", "A named bundle of slots and fillers describing a class or an instance, linked by subclass/instance."),
      ("Three kinds of slot filler?", "V, P, P", "A value (maybe a default), a pointer to another frame, a procedure (demon)."),
      ("What is an if-needed demon?", "on demand", "A procedure attached to a slot that computes its value when asked (e.g. CalculateSize)."),
      ("C637SRK's cylinder size?", "1.8 / 4", "0.45 L per cylinder, both inputs inherited from TDi."),
      ("Which slot of C637SRK is an exception?", "sunroof", "sunroof = no overrides Golf's yes."),
      ("Aorta's diameter and wall?", "override", "Diameter 2.5 cm (own slot overrides the 0.4 cm default); wall muscular (from Artery)."),
      ("Why is default inheritance non-monotonic?", "penguin", "New knowledge (Opus is a penguin) can withdraw a conclusion (Opus flies)."),
      ("What is the Nixon diamond?", "two parents", "Conflicting defaults from two equally near parents (Quaker: pacifist; Republican: not)."),
      ("How does logic express a default?", "Ab", "With an abnormality predicate: Artery(x) ∧ ¬Ab(x) ⇒ Diameter(x, 0.4), minimising Ab (circumscription)."),
      ("Rule-based vs case-based vs model-based?", "rules, cases, model", "Chain expert rules; adapt the most similar past case; simulate a model and explain deviations."),
      ("The four Rs of CBR?", "cycle", "Retrieve, reuse, revise, retain."),
      ("What is a diagnosis in model-based reasoning?", "minimal", "A minimal set of faulty components that makes the model agree with the observations."),
      ("Frames vs semantic nets: when to use which?", "lecture", "Frames for structured objects and devices; nets for broad, loosely connected knowledge."),
      ("What is a description logic?", "decidable", "A logic of concepts and roles (⊓, ⊔, ¬, ∃r.C, ∀r.C) with decidable subsumption; OWL is one.")]
S_.append(qa_table(QA))

# ---------------------------------------------------------------- 19
S_ += section(19, "Practice problems", "answers on the next page, checked by code")
S_ += bullets(["<b>P1.</b> Draw a semantic net (ako / is_a): \"Penguins and robins are birds. Birds are animals. Birds have feathers and usually fly; penguins "
               "cannot fly. Pingu is a penguin; Rocky is a robin.\" Does Pingu fly? Does Rocky have feathers? Does Rocky fly?",
               "<b>P2.</b> Write the frames for P1, marking the default.",
               "<b>P3.</b> Give the logical reading of: (a) Rocky —is_a→ Robin; (b) Robin —ako→ Bird; (c) Bird —has→ feathers; (d) \"Pingu ate a fish\".",
               "<b>P4.</b> Universe {a, b, c, d}. A = {a, b}, B = {c}, C = {b, d}. Which hold: Disjoint({A, B}); Partition({A, B, {d}}, U); "
               "ExhaustiveDecomposition({A, C}, U)?",
               "<b>P5.</b> Frames: Rectangle (slots width, height; area if-needed = width × height); Square subclass of Rectangle (height if-needed = width). "
               "Sq1 is a Square with width 3; R1 a Rectangle 4 × 2.5. Compute both areas.",
               "<b>P6.</b> CBR with Table 4's cases: query 26 km at 8:00 in the rain. Which case is retrieved, and what time does distance adaptation give?",
               "<b>P7.</b> The torch of Figure 11 is off, and a meter shows the battery is fine. What are the minimal diagnoses now?"])
P4U = {"a", "b", "c", "d"}; P4A, P4B, P4C = {"a", "b"}, {"c"}, {"b", "d"}
P4R = [disjoint([P4A, P4B]), partition([P4A, P4B, {"d"}], P4U), exhaustive([P4A, P4C], P4U)]
assert P4R == [True, True, False]
S_.append(PageBreak())
S_.append(P("<b>Answers to the practice problems</b>", H2))
P1N = {"Animal": (250, 104, "class"), "Bird": (250, 66, "class"), "Penguin": (170, 30, "class"), "Robin": (330, 30, "class"),
       "Pingu": (60, 30, "ind"), "Rocky": (440, 30, "ind"), "feathers": (120, 98, "val"), "yes (default)": (410, 70, "val"), "no": (80, 72, "val")}
P1E = [("Bird", "Animal", "ako"), ("Penguin", "Bird", "ako"), ("Robin", "Bird", "ako"), ("Pingu", "Penguin", "is_a"), ("Rocky", "Robin", "is_a"),
       ("Bird", "feathers", "has"), ("Bird", "yes (default)", "flies"), ("Penguin", "no", "flies")]
S_.append(KeepTogether([net_fig(W, 116, P1N, P1E),
                        P(f"<b>P1.</b> Pingu flies? <b>{P1A[0]}</b>. Rocky has? <b>{P1A[1]}</b>. Rocky flies? <b>{P1A[2]}</b>.", BODY)]))
S_.append(KeepTogether([grid([frame_box("Bird", [("ako", "Animal", ""), ("has", "feathers", ""), ("flies", "yes", "default")], w=W / 5 - 6),
                              frame_box("Penguin", [("ako", "Bird", ""), ("flies", "no", "overrides")], w=W / 5 - 6), frame_box("Robin", [("ako", "Bird", "")], w=W / 5 - 6),
                              frame_box("Pingu", [("is_a", "Penguin", "")], "instance", w=W / 5 - 6), frame_box("Rocky", [("is_a", "Robin", "")], "instance", w=W / 5 - 6)], 5),
                        P("<b>P2.</b> The frames: only own slots; Bird's flies is the default that Penguin overrides.", BODY)]))
S_ += bullets(["<b>P3.</b> (a) Robin(Rocky). (b) ∀x Robin(x) ⇒ Bird(x). (c) ∀x Bird(x) ⇒ Has(x, Feathers). (d) ∃x Fish(x) ∧ Ate(Pingu, x), drawn as a Skolem node "
               "Fish1: Fish(Fish1) ∧ Ate(Pingu, Fish1).",
               f"<b>P4.</b> Disjoint({{A, B}}): <b>{'yes' if P4R[0] else 'no'}</b>. Partition({{A, B, {{d}}}}, U): <b>{'yes' if P4R[1] else 'no'}</b> "
               f"(disjoint and covers a, b, c, d). ExhaustiveDecomposition({{A, C}}, U): <b>{'yes' if P4R[2] else 'no'}</b> (c is missing).",
               f"<b>P5.</b> Sq1: width 3, height from Square's demon = 3, area = <b>{area(SHAPES, 'Sq1'):g}</b>. R1: 4 × 2.5 = <b>{area(SHAPES, 'R1'):g}</b>. "
               "Both use the area demon inherited from Rectangle.",
               f"<b>P6.</b> Distances: " + ", ".join(f"{c[0]} {dv:.2f}" for dv, c in CD2) + f". Retrieve <b>{BEST2[0]}</b> (25 km, rush hour, rain, {BEST2[4]} min); "
               f"adapt {BEST2[4]} × 26/25 = <b>{ADAPT2:.1f} min</b>.",
               f"<b>P7.</b> With the battery known OK the candidates are <b>{{S}}</b> and <b>{{L}}</b> (computed: "
               + ", ".join("{" + ", ".join(sorted(c)) + "}" for c in DIAG2) + "). Next, test the bulb."])

# ---------------------------------------------------------------- 20
S_.append(PageBreak())
S_ += section(20, "One-page summary", "pin this up")
SB = st("sb", parent=BUL, fontSize=8.3, leading=10.4)
L = [P("<b>Representations</b>", H3)] + bullets([
    "Four properties: representational adequacy, inferential adequacy, inferential efficiency, acquisitional efficiency.",
    "Categories: predicate Cat(Tom) or reified Tom ∈ Cats; Cats ⊂ Mammals.",
    "Disjoint, ExhaustiveDecomposition, Partition (= both).",
    "PartOf is transitive; Biped needs ≠ and \"no third leg\".",
    "Prototypes: ∀b (Typical(b) ⇒ CanFly(b)); the slide's ∃ is wrong.",
    "Inheritance = following is_a / ako up; nearest value wins.",
    "is_a: individual → class = C(x). ako: class → class = ∀x A ⇒ B.",
    "Tutorial 6: instance = is_a, isa = ako.",
    "Existential → Skolem node (Bird1).",
    "Frames: slots + fillers (value, default, pointer, demon); subclass / instance.",
    "Demons: if-needed, if-added, if-removed."], SB)
R_ = [P("<b>Exceptions and reasoning styles</b>", H3)] + bullets([
    "Defaults: \"usually\"; a lower value overrides; non-monotonic.",
    "Nixon diamond: two equally near parents disagree.",
    "Logic needs Ab: Artery ∧ ¬Ab ⇒ 0.4; Aorta ⇒ Ab.",
    "Rules need specificity + \"slot empty\" for the same effect.",
    "Aorta: 2.5 cm (override), muscular (Artery), tubular (BloodVessel).",
    "C637SRK: sunroof no, diesel (TDi), Germany (VW); 1.8 / 4 = 0.45 L.",
    "2026 exam: ako for classes, is_a for Ant, Fly, Dragonfly, Silverfish.",
    "Rule-based: chain rules. Case-based: retrieve, reuse, revise, retain. Model-based: simulate, explain deviations.",
    "Torch off: diagnoses {B}, {S}, {L}.",
    "Nets: visual, fast, ambiguous. Frames: structured, defaults. Rules: modular, explainable. Logic: precise, slow.",
    "DL: Bachelor ≡ Man ⊓ ¬Married; subsumption decidable (OWL)."], SB)
S_ += [summary_table(L, R_), Spacer(1, 8)]
S_.append(P("Further reading: AIMA (Russell and Norvig, 4th ed.) Ch 12; Brachman and Levesque, <i>Knowledge Representation and Reasoning</i> (2004); "
            "Minsky, \"A Framework for Representing Knowledge\" (1975); Aamodt and Plaza (1994) on CBR. Every inheritance answer in these notes is "
            "computed by tools/notes/build_week09_pdf.py.", SMALL))

doc.build(S_)
print("wrote", OUT)
