# Independent re-computation of every number quoted from received sources.
# Run: python3 -I tools/verify_sources.py   (see AI_CONTEXT.md files for what each output backs up)

from fractions import Fraction as F
from math import log2, sqrt
from itertools import product

print("=== K-MEANS ===")
def kmeans(points, cents, maxit=20):
    cents = [tuple(F(c) for c in (x if isinstance(x, tuple) else (x,))) for x in cents]
    pts = [tuple(F(c) for c in (p if isinstance(p, tuple) else (p,))) for p in points]
    prev = None; sses = []; it = 0
    while True:
        it += 1
        assign = []
        for p in pts:
            d = [sum((a - b) ** 2 for a, b in zip(p, c)) for c in cents]
            assign.append(d.index(min(d)))
        sses.append(sum(sum((a - b) ** 2 for a, b in zip(p, cents[k])) for p, k in zip(pts, assign)))
        if assign == prev:
            return assign, [tuple(float(round(v, 4)) for v in c) for c in cents], it, [round(float(s), 2) for s in sses]
        prev = assign
        new = []
        for k, c in enumerate(cents):
            mem = [p for p, a in zip(pts, assign) if a == k]
            new.append(tuple(sum(x) / len(mem) for x in zip(*mem)) if mem else c)
        cents = new

def show(name, pts, labels, cents):
    a, c, it, s = kmeans(pts, cents)
    groups = {}
    for l, k in zip(labels, a): groups.setdefault(k, []).append(l)
    print(name, "clusters", [groups.get(k, []) for k in range(len(cents))], "centroids", c, "steps", it, "SSE", s)

P2 = [(2,10),(2,5),(8,4),(5,8),(7,5),(6,4),(1,2),(4,9)]
L2 = "A1 A2 A3 B1 B2 B3 C1 C2".split()
show("2D lecture", P2, L2, [(2,10),(5,8),(1,2)])
D1 = [2,4,10,12,3,20,30,11,25]
show("1D lecture", D1, D1, [2,4])
show("Q3", [1,2,3,10,11,12], [1,2,3,10,11,12], [1,12])
P4 = [(1,1),(1,2),(2,1),(8,8),(8,9),(9,8)]
show("Q4", P4, "P1 P2 P3 P4 P5 P6".split(), [(1,1),(8,8)])
show("Q5", P4, "P1 P2 P3 P4 P5 P6".split(), [(1,1),(1,2)])
show("Q6", [1,3,5,7,9], [1,3,5,7,9], [1,9])
P7 = [(1,1),(2,1),(1,2),(4,3),(5,4),(6,5),(7,5)]
show("Q7", P7, "Q1 Q2 Q3 Q4 Q5 Q6 Q7".split(), [(1,1),(2,1)])
D8 = [1,2,3,50,51,52,100,101]
show("Q8", D8, D8, [1,2,3])
P9 = [(2,2),(3,2),(2,3),(7,7),(8,7),(7,8),(8,8)]
show("Q9", P9, "R1 R2 R3 R4 R5 R6 R7".split(), [(2,2),(7,7)])
show("Q10", [1,2,3,4], [1,2,3,4], [1,2,100])

print("\n=== DECISION TREES ===")
def H(rows, t):
    n = len(rows)
    if n == 0: return 0
    from collections import Counter
    return -sum(c/n*log2(c/n) for c in Counter(r[t] for r in rows).values())
def gain(rows, a, t):
    n = len(rows); vals = {r[a] for r in rows}
    return H(rows, t) - sum(len(s)/n*H(s, t) for s in ([r for r in rows if r[a]==v] for v in vals))
def splitinfo(rows, a):
    n = len(rows); from collections import Counter
    return -sum(c/n*log2(c/n) for c in Counter(r[a] for r in rows).values())
tennis = [dict(zip(["O","T","H","W","Y"], r.split())) for r in """S Hot High Weak No
S Hot High Strong No
O Hot High Weak Yes
R Mild High Weak Yes
R Cool Normal Weak Yes
R Cool Normal Strong No
O Cool Normal Strong Yes
S Mild High Weak No
S Cool Normal Weak Yes
R Mild Normal Weak Yes
S Mild Normal Strong Yes
O Mild High Strong Yes
O Hot Normal Weak Yes
R Mild High Strong No""".splitlines()]
print("H(S)", round(H(tennis,"Y"),4))
for a in "OHWT": print(a, "gain", round(gain(tennis,a,"Y"),4), "split", round(splitinfo(tennis,a),4), "ratio", round(gain(tennis,a,"Y")/splitinfo(tennis,a),4))
sunny=[r for r in tennis if r["O"]=="S"]; rain=[r for r in tennis if r["O"]=="R"]
print("sunny", {a: round(gain(sunny,a,"Y"),4) for a in "THW"})
print("rain", {a: round(gain(rain,a,"Y"),4) for a in "THW"})
for i,r in enumerate(tennis): r["D"]=i
print("Day gain", round(gain(tennis,"D","Y"),4), "ratio", round(gain(tennis,"D","Y")/splitinfo(tennis,"D"),4))
loan=[dict(zip("PHERY",r.split())) for r in """Car Poor No East Yes
Home Poor Yes East Yes
Home Poor No North No
Study Poor Yes East No
Home Poor Yes South No
Car Good No South Yes
Car Poor No East Yes
Business Good No South Yes
Study Good Yes North Yes
Study Poor Yes East No""".splitlines()]
print("loan", {a:(round(gain(loan,a,"Y"),4), round(gain(loan,a,"Y")/splitinfo(loan,a),4)) for a in "PHER"})
tick=[dict(zip("PSCKY",r.split())) for r in """Switch Low Email Premium Yes
Firewall High Email Premium No
Firewall Low Chat Premium Yes
Router Low Email Premium Yes
Switch High Phone Premium Yes
Modem Low Phone Premium No
Modem Low Chat Premium Yes
Firewall Low Chat Premium Yes
Router High Phone Premium No
Switch High Chat Premium Yes
Router Low Phone Standard No""".splitlines()]
print("tickets", {a:(round(gain(tick,a,"Y"),4), round(gain(tick,a,"Y")/splitinfo(tick,a),4)) for a in "PSCK"})
def thresholds(vals, ys):
    pairs = sorted(zip(vals, ys)); vs = sorted(set(vals)); out=[]
    rows=[{"v":v,"y":y} for v,y in pairs]
    for a,b in zip(vs,vs[1:]):
        t=(a+b)/2
        for r in rows: r["b"]= r["v"]<=t
        g=gain(rows,"b","y"); out.append((t, round(g,4), round(g/splitinfo(rows,"b"),4)))
    return out
flu=thresholds([36.5,36.8,37,37.2,37.4,37.6,38,38.2,38.5,39],"N N Y N N Y Y N Y Y".split())
print("flu best by gain", max(flu,key=lambda x:x[1]), "best by ratio", max(flu,key=lambda x:x[2]))
dl=thresholds([5,8,12,15,18,22,26,30,35,40,44,50],"Y Y Y Y N Y N N N N N N".split())
print("delivery best by gain", max(dl,key=lambda x:x[1]), "best by ratio", max(dl,key=lambda x:x[2]))

print("\n=== MINIMAX ===")
def mm(t, is_max):
    if not isinstance(t, list): return t
    vals=[mm(c, not is_max) for c in t]
    return max(vals) if is_max else min(vals)
reads=[0]
def ab(t, is_max, a=float("-inf"), b=float("inf")):
    if not isinstance(t, list): reads[0]+=1; return t
    v = float("-inf") if is_max else float("inf")
    for c in t:
        x = ab(c, not is_max, a, b)
        if is_max:
            v=max(v,x)
            if v>=b: return v
            a=max(a,v)
        else:
            v=min(v,x)
            if v<=a: return v
            b=min(b,v)
    return v
def run(name, t, is_max=True):
    reads[0]=0; v=ab(t,is_max); print(name, "minimax", mm(t,is_max), "alphabeta", v, "leaves read", reads[0])
run("lecture", [[[4,8],[9,3]],[[2,-2],[9,-1]]])
run("worst-order lecture", [[[-1,9],[-2,2]],[[3,9],[4,8]]])
run("Q1", [[3,12],[8,2]]); run("Q2", [[3,12,8],[2,4,6],[14,5,2]])
run("Q3", [[[5,3],[6,9]],[[1,2],[0,7]]]); run("Q4 MIN first", [[[4,8],[9,3]],[[2,-2],[9,-1]]], False)
run("Q5", [[7,[2,9]],[[4,4,1],6]])
q6=[[[[3,5],[6,9]],[[1,2],[0,-1]]],[[[8,4],[7,7]],[[2,6],[5,3]]]]
run("Q6", q6); run("Q7", [[0,-3],[-3,0],[-5,-1]])
run("Q8", [[[4,8],[9,20]],[[2,-2],[-5,-7]]]); run("Q9", [[[2,-2],[-5,-7]],[[4,8],[9,20]]])
def order(t, is_max, best):
    if not isinstance(t, list): return t
    kids=[order(c, not is_max, best) for c in t]
    kids.sort(key=lambda c: mm(c, not is_max), reverse=(is_max==best))
    return kids
run("Q6 best-first", order(q6,True,True)); run("Q6 worst-first", order(q6,True,False))

print("\n=== BAYES NETS ===")
def net_query(nodes, query, evidence={}):
    # nodes: list of (name, parents, func(parent_vals)->P(true))
    names=[n for n,_,_ in nodes]
    def joint(asg):
        p=1.0
        for n,par,f in nodes:
            pt=f(*[asg[x] for x in par]); p*= pt if asg[n] else 1-pt
        return p
    num=den=0.0
    for vals in product([True,False], repeat=len(names)):
        asg=dict(zip(names,vals))
        if any(asg[k]!=v for k,v in evidence.items()): continue
        p=joint(asg); den+=p
        if all(asg[k]==v for k,v in query.items()): num+=p
    return num/den
T,Fa=True,False
alarm=[("B",[],lambda:0.001),("E",[],lambda:0.002),
 ("A",["B","E"],lambda b,e:{(T,T):.95,(T,Fa):.94,(Fa,T):.29,(Fa,Fa):.001}[(b,e)]),
 ("J",["A"],lambda a:.9 if a else .05),("M",["A"],lambda a:.7 if a else .01)]
print("alarm P(a)", round(net_query(alarm,{"A":T}),8), "P(j)", round(net_query(alarm,{"J":T}),8),
      "P(b|j,m)", round(net_query(alarm,{"B":T},{"J":T,"M":T}),5),
      "joint ¬b¬e a j m", round(net_query(alarm,{"B":Fa,"E":Fa,"A":T,"J":T,"M":T}),8))
stu=[("I",[],lambda:.7),("H",[],lambda:.6),("G",["I"],lambda i:.8 if i else .5),
 ("U",["I","H"],lambda i,h:{(T,T):.9,(T,Fa):.3,(Fa,T):.5,(Fa,Fa):.1}[(i,h)]),
 ("E",["G","U"],lambda g,u:{(T,T):.9,(T,Fa):.5,(Fa,T):.7,(Fa,Fa):.3}[(g,u)])]
print("student joint", round(net_query(stu,{"I":T,"H":T,"G":T,"U":T,"E":T}),5), "P(g)", round(net_query(stu,{"G":T}),4),
      "P(u)", round(net_query(stu,{"U":T}),4), "P(i|g)", round(net_query(stu,{"I":T},{"G":T}),5), "P(e)", round(net_query(stu,{"E":T}),5))
sprk=[("R",[],lambda:.2),("S",[],lambda:.4),("W",["R","S"],lambda r,s:{(T,T):.99,(T,Fa):.9,(Fa,T):.9,(Fa,Fa):.02}[(r,s)])]
print("Q3 P(w)", round(net_query(sprk,{"W":T}),4), "P(s|w)", round(net_query(sprk,{"S":T},{"W":T}),5), "P(s|w,r)", round(net_query(sprk,{"S":T},{"W":T,"R":T}),5))
chest=[("P",[],lambda:.1),("S",[],lambda:.3),("L",["P","S"],lambda p,s:{(T,T):.6,(T,Fa):.1,(Fa,T):.3,(Fa,Fa):.01}[(p,s)]),
 ("X",["L"],lambda l:.9 if l else .2),("D",["L"],lambda l:.7 if l else .1)]
print("Q6 P(l)", round(net_query(chest,{"L":T}),4), "P(l|x)", round(net_query(chest,{"L":T},{"X":T}),5), "P(s|x,d)", round(net_query(chest,{"S":T},{"X":T,"D":T}),5))
car=[("B",[],lambda:.05),("F",[],lambda:.1),("S",["B","F"],lambda b,f:{(T,T):.01,(T,Fa):.02,(Fa,T):.03,(Fa,Fa):.95}[(b,f)]),
 ("L",["B"],lambda b:.02 if b else .98),("G",["F"],lambda f:.1 if f else .9)]
print("Q7 P(b|¬s,¬l)", round(net_query(car,{"B":T},{"S":Fa,"L":Fa}),5), "P(b|¬s)", round(net_query(car,{"B":T},{"S":Fa}),5), "P(b|¬l)", round(net_query(car,{"B":T},{"L":Fa}),5))
svc=[("P",[],lambda:.02),("N",[],lambda:.08),("M",[],lambda:.2),
 ("D",["P","N","M"],lambda p,n,m:{(T,T,T):.99,(T,T,Fa):.98,(T,Fa,T):.97,(T,Fa,Fa):.95,(Fa,T,T):.9,(Fa,T,Fa):.85,(Fa,Fa,T):.6,(Fa,Fa,Fa):.01}[(p,n,m)]),
 ("R",["D"],lambda d:.95 if d else .03),("G",["R"],lambda r:.99 if r else .05)]
print("Q8 P(d)", round(net_query(svc,{"D":T}),7), "P(d|g)", round(net_query(svc,{"D":T},{"G":T}),5), "P(m|d)", round(net_query(svc,{"M":T},{"D":T}),5))
fire=[("F",[],lambda:.02),("S",["F"],lambda f:.9 if f else .05),("A",["S"],lambda s:.95 if s else .02),("V",["A"],lambda a:.9 if a else .01)]
print("Q11 P(a)", round(net_query(fire,{"A":T}),5), "P(f|v)", round(net_query(fire,{"F":T},{"V":T}),5))
harv=[("R",[],lambda:.45),("F",[],lambda:.6),("G",["R","F"],lambda r,f:{(T,T):.9,(T,Fa):.6,(Fa,T):.5,(Fa,Fa):.15}[(r,f)]),
 ("P",["R"],lambda r:.35 if r else .1),("Y",["G","P"],lambda g,p:{(T,T):.55,(T,Fa):.9,(Fa,T):.2,(Fa,Fa):.4}[(g,p)])]
print("Q15 P(y)", round(net_query(harv,{"Y":T}),5), "P(y|r)", round(net_query(harv,{"Y":T},{"R":T}),5), "P(y|¬r)", round(net_query(harv,{"Y":T},{"R":Fa}),5), "P(r|¬y)", round(net_query(harv,{"R":T},{"Y":Fa}),5))
# independence checks numerically
def indep(nodes,a,b,given={}):
    pa=net_query(nodes,{a:T},given); pab=net_query(nodes,{a:T},{**given,b:T})
    return abs(pa-pab)<1e-12
cloud=[("C",[],lambda:.5),("S",["C"],lambda c:.1 if c else .5),("R",["C"],lambda c:.8 if c else .2),
 ("W",["S","R"],lambda s,r:{(T,T):.99,(T,Fa):.9,(Fa,T):.9,(Fa,Fa):0}[(s,r)])]
print("Q5 S,R indep knowing nothing?", indep(cloud,"S","R"), "given C?", indep(cloud,"S","R",{"C":T}), "P(r|w)", round(net_query(cloud,{"R":T},{"W":T}),5))
print("Q7 L,G indep?", indep(car,"L","G"), "B,F indep given S?", indep(car,"B","F",{"S":Fa}))
print("Q15 F,P indep?", indep(harv,"F","P"), "given Y?", indep(harv,"F","P",{"Y":T}), "G,P indep?", indep(harv,"G","P"))

print("\n=== LOGIC (truth tables) ===")
import re
def valid(expr, atoms):
    def imp(a,b): return (not a) or b
    bad=[]
    for vals in product([T,Fa],repeat=len(atoms)):
        env=dict(zip(atoms,vals)); env["imp"]=imp
        if not eval(expr,{},env): bad.append(dict(zip(atoms,vals)))
    return bad
tests={
 "DeMorgan ¬(P∧Q)↔(¬P∨¬Q)":("(not(P and Q))==((not P) or (not Q))","PQ"),
 "converse (P→Q)→(Q→P)":("imp(imp(P,Q),imp(Q,P))","PQ"),
 "(P∨Q)→(P∧Q)":("imp(P or Q, P and Q)","PQ"),
 "exportation":("imp(P and Q,R)==imp(P,imp(Q,R))","PQR"),
 "constructive dilemma":("imp(imp(P,Q) and imp(R,S) and (P or R), Q or S)","PQRS"),
 "affirming consequent":("imp(imp(P,Q) and Q, P)","PQ"),
 "denying antecedent":("imp(imp(P,Q) and not P, not Q)","PQ"),
 "Q11 translation vs wrong":("(imp(S and W,O) and imp(not(S and W),I)) == (imp(S and W,O) and imp((not S) and (not W),I))","SWOI"),
}
for k,(e,at) in tests.items():
    b=valid(e,at); print(k, "VALID" if not b else f"INVALID e.g. {b[0]}")

print("\n=== LOGIC Ch04: all 20 truth-tree questions ===")
def sat(expr, atoms):
    def imp(a,b): return (not a) or b
    out=[]
    for vals in product([T,Fa],repeat=len(atoms)):
        env=dict(zip(atoms,vals)); env["imp"]=imp
        if eval(expr,{},env): out.append(dict(zip(atoms,vals)))
    return out
tree_valid = {
 "Q1 (P∧Q)→P":("imp(P and Q,P)","PQ"), "Q2 P→(P∨Q)":("imp(P,P or Q)","PQ"),
 "Q3 DS":("imp((P or Q) and not P,Q)","PQ"), "Q4 MT":("imp(imp(P,Q) and not Q,not P)","PQ"),
 "Q5 ¬(P↔¬P)":("not(P==(not P))","P"), "Q6 converse":("imp(imp(P,Q),imp(Q,P))","PQ"),
 "Q7 (P∨Q)→(P∧Q)":("imp(P or Q,P and Q)","PQ"), "Q8 contraposition":("imp(P,Q)==imp(not Q,not P)","PQ"),
 "Q9 switcheroo":("((not P) or Q)==imp(P,Q)","PQ"), "Q10 De Morgan 2":("(not(P or Q))==((not P) and (not Q))","PQ"),
 "Q11 HS":("imp(imp(P,Q) and imp(Q,R),imp(P,R))","PQR"), "Q12 either way Q":("imp(imp(P,Q) and imp(not P,Q),Q)","PQ"),
 "Q13 exportation one way":("imp(imp(P and Q,R),imp(P,imp(Q,R)))","PQR"),
 "Q14 distributing arrow":("imp(imp(P,imp(Q,R)),imp(imp(P,Q),imp(P,R)))","PQR"),
 "Q15 proof by cases":("imp((P or Q) and imp(P,R) and imp(Q,R),R)","PQR"),
 "Q16 constructive dilemma":("imp(imp(P,Q) and imp(R,S) and (P or R),Q or S)","PQRS"),
}
for k,(e,at) in tree_valid.items():
    b=valid(e,at); print(k, "VALID" if not b else f"INVALID e.g. {b[0]}")
tree_sat = {
 "Q17 ¬(P∧Q)∧P∧Q":("(not(P and Q)) and P and Q","PQ"),
 "Q18 (P→Q)∧(Q→R)∧P∧¬R":("imp(P,Q) and imp(Q,R) and P and not R","PQR"),
 "Q19 (P↔Q)∧(Q↔R)∧P∧¬R":("(P==Q) and (Q==R) and P and not R","PQR"),
 "Q20 (P∨Q)∧(¬P∨¬Q)":("(P or Q) and ((not P) or (not Q))","PQ"),
}
for k,(e,at) in tree_sat.items():
    m=sat(e,at); print(k, f"SATISFIABLE {m}" if m else "UNSATISFIABLE")

# ======================================================================
# LECTURE SLIDES (B Durgahee 2025): AI_logic, AI_logic_II_m, AI_Bayesian_Nets,
# AI_Dist_measures (AI_knowledge_represntation has no numeric examples)
# ======================================================================
print("\n=== LECTURE: Propositional logic (AI_logic.pdf) ===")
def models(expr, atoms):
    return sat(expr, atoms)
def entails(kb, q, atoms):
    return all(eval(q, {}, {**m, "imp": lambda a,b:(not a) or b}) for m in models(kb, atoms))
# Wumpus: symbols P12 P22 P31; KB = no pit in [1,2] (no breeze in [1,1]) and breeze in [2,1] -> pit in [2,2] or [3,1]
wkb = "(not P12) and (P22 or P31)"
print("wumpus KB models", len(models(wkb, ["P12","P22","P31"])), "of 8;",
      "KB |= a1 (no pit [1,2])?", entails(wkb, "not P12", ["P12","P22","P31"]),
      "KB |= a2 (no pit [2,2])?", entails(wkb, "not P22", ["P12","P22","P31"]))
mc = "imp(P and not Q, R) and P and not Q"
print("model checking KB rows", models(mc, "PQR"), "KB |= R?", entails(mc, "R", "PQR"))
print("CNF A->(W<->B) equivalent to (¬A∨¬W∨B)∧(¬A∨¬B∨W)?",
      not valid("imp(A, W==B) == (((not A) or (not W) or B) and ((not A) or (not B) or W))", "AWB"))
print("res ex (A∨B)∧(¬B∨C)∧¬C |= A?", entails("(A or B) and ((not B) or C) and not C", "A", "ABC"))
print("wumpus resolution KB |= ¬P12?",
      entails("((not P21) or B11) and ((not B11) or P12 or P21) and ((not P12) or B11) and not B11", "not P12", ["P21","B11","P12"]))
print("exercise (¬Und⇔(¬Gt∨Party))∧Und |= Gt?",
      entails("((not U) == ((not G) or Y)) and U", "G", "UGY"),
      "|= ¬Party?", entails("((not U) == ((not G) or Y)) and U", "not Y", "UGY"))
def forward_chain(rules, facts, goal):
    facts=list(facts); order=[]
    changed=True
    while changed and goal not in facts:
        changed=False
        for body, head in rules:
            if head not in facts and all(b in facts for b in body):
                facts.append(head); order.append(head); changed=True
                break
    return order, goal in facts
print("forward chaining order, Q derived?", forward_chain(
    [(["P"],"Q"),(["L","M"],"P"),(["B","L"],"M"),(["A","P"],"L"),(["A","B"],"L")], ["A","B"], "Q"))

print("\n=== LECTURE: First-order logic resolution (AI_logic_II_m.pdf) ===")
VARS = set("xyzmnwt")
def is_var(t): return isinstance(t,str) and t in VARS
def walk(t, s):
    while is_var(t) and t in s: t = s[t]
    return t
def unify(a, b, s):
    if s is None: return None
    a, b = walk(a, s), walk(b, s)
    if a == b: return s
    if is_var(a): return {**s, a: b}
    if is_var(b): return {**s, b: a}
    if isinstance(a, tuple) and isinstance(b, tuple) and len(a)==len(b):
        for x, y in zip(a, b): s = unify(x, y, s)
        return s
    return None
def subst(t, s):
    t = walk(t, s)
    return tuple(subst(x, s) for x in t) if isinstance(t, tuple) else t
K = lambda *a: ("Knows",)+a
print("unify examples",
      unify(K("alice","arithmetic"), K("x","arithmetic"), {}),
      unify(K("alice","y"), K("x","z"), {}),
      unify(K("alice","y"), K("bob","z"), {}),
      {k: subst(v, s) for s in [unify(K("alice","y"), K("x",("F","x")), {})] for k, v in s.items()})
# clauses: list of (sign, atom)
c = {1:[(1,("Animal",("F","x"))),(1,("Loves",("G","x"),"x"))],
     2:[(0,("Loves","x",("F","x"))),(1,("Loves",("G","x"),"x"))],
     3:[(0,("Loves","m","n")),(0,("Animal","z")),(0,("Kills","n","z"))],
     4:[(1,("Kills","Jack","Tuna")),(1,("Kills","Curiosity","Tuna"))],
     5:[(0,("Animal","w")),(1,("Loves","Jack","w"))],
     6:[(0,("Cat","t")),(1,("Animal","t"))],
     7:[(1,("Cat","Tuna"))],
     8:[(0,("Kills","Curiosity","Tuna"))]}
def resolve(c1, c2):
    out=[]
    for i,(s1,a1) in enumerate(c1):
        for j,(s2,a2) in enumerate(c2):
            if s1!=s2:
                th = unify(a1, a2, {})
                if th is not None:
                    rest = [(s,subst(a,th)) for k,(s,a) in enumerate(c1) if k!=i] + [(s,subst(a,th)) for k,(s,a) in enumerate(c2) if k!=j]
                    dedup=[]
                    for l in rest:
                        if l not in dedup: dedup.append(l)
                    out.append((dedup, th))
    return out
def show_cl(cl): return " ∨ ".join(("" if s else "¬")+str(a) for s,a in cl) or "False"
steps = [(9,4,8),(10,6,7),(11,3,10),(12,9,11),(13,2,5),(14,1,13),(15,12,14)]
for n,i,j in steps:
    r = resolve(c[i], c[j])
    # the slide's clauses already use distinct variables where it matters (13 is ground before it meets 1)
    c[n] = r[0][0]
    print(n, f"Res {i}&{j}", show_cl(c[n]), r[0][1])

print("\n=== LECTURE: Bayesian networks (AI_Bayesian_Nets.pdf) ===")
jt = {(0,0):.20,(0,1):.08,(1,0):.70,(1,1):.02}
pr1 = jt[(0,1)]+jt[(1,1)]
print("review: P(S=0|R=1)", round(jt[(0,1)]/pr1,4), "P(S=1|R=1)", round(jt[(1,1)]/pr1,4),
      "P(S=0)", round(jt[(0,0)]+jt[(0,1)],4), "P(S=1)", round(jt[(1,0)]+jt[(1,1)],4))
print("alarm story query P(b | j, ¬m)", round(net_query(alarm,{"B":T},{"J":T,"M":Fa}),6))
icy=[("I",[],lambda:0.7),("W",["I"],lambda i:.8 if i else .1),("H",["I"],lambda i:.8 if i else .1)]
print("icy P(W)", round(net_query(icy,{"W":T}),4), "P(I|W)", round(net_query(icy,{"I":T},{"W":T}),5),
      "P(H|W)", round(net_query(icy,{"H":T},{"W":T}),5), "P(H|W,¬I)", round(net_query(icy,{"H":T},{"W":T,"I":Fa}),4),
      "P(I|W,¬H)", round(net_query(icy,{"I":T},{"W":T,"H":Fa}),5))
la=[("S",[],lambda:0.1),("R",[],lambda:0.2),
    ("H",["R","S"],lambda r,s:{(T,T):1.0,(T,Fa):1.0,(Fa,T):0.9,(Fa,Fa):0.1}[(r,s)]),
    ("W",["R"],lambda r:1.0 if r else 0.2)]
print("LA exercise P(s,r,h,w)", round(net_query(la,{"S":T,"R":T,"H":T,"W":T}),4),
      "P(H)", round(net_query(la,{"H":T}),4), "P(R|H)", round(net_query(la,{"R":T},{"H":T}),5),
      "P(S|H)", round(net_query(la,{"S":T},{"H":T}),5), "P(W|H)", round(net_query(la,{"W":T},{"H":T}),5),
      "P(R|W,H)", round(net_query(la,{"R":T},{"W":T,"H":T}),5), "P(S|W,H)", round(net_query(la,{"S":T},{"W":T,"H":T}),5))

print("\n=== LECTURE: Distance measures (AI_Dist_measures.pdf) ===")
def lp(a,b): 
    d=[abs(x-y) for x,y in zip(a,b)]
    return sum(d), sqrt(sum(x*x for x in d)), max(d)
print("(2,7)-(6,4) L1,L2,Linf", lp((2,7),(6,4)), " (5,5)-(9,8)", lp((5,5),(9,8)))
from math import acos, degrees
def cos(a,b): return sum(x*y for x,y in zip(a,b))/sqrt(sum(x*x for x in a))/sqrt(sum(x*x for x in b))
for a,b in [((1,2,-1),(2,1,1)),((3,-1,2),(-2,3,1))]:
    cs=cos(a,b); print("cos", a, b, round(cs,4), "1-cos", round(1-cs,4), "angle deg", round(degrees(acos(cs)),2))
Ds,Dd_big,Dd=(10,50,200),(200,50,10),(20,5,1)
for n,(a,b) in {"Ds-Dd(Dhoni)":(Ds,Dd_big),"Ds-dsub":(Ds,Dd),"Dd(Dhoni)-dsub":(Dd_big,Dd)}.items():
    print(n, "common words", sum(min(x,y) for x,y in zip(a,b)), "cos", round(cos(a,b),4), "L2", round(lp(a,b)[1],2))
def edit(a,b,sub=1,allow_sub=True):
    D=[[0]*(len(b)+1) for _ in range(len(a)+1)]
    for i in range(len(a)+1): D[i][0]=i
    for j in range(len(b)+1): D[0][j]=j
    for i in range(1,len(a)+1):
        for j in range(1,len(b)+1):
            best=min(D[i-1][j]+1, D[i][j-1]+1)
            if a[i-1]==b[j-1]: best=min(best, D[i-1][j-1])
            elif allow_sub: best=min(best, D[i-1][j-1]+sub)
            D[i][j]=best
    return D
def lcs(a,b):
    L=[[0]*(len(b)+1) for _ in range(len(a)+1)]
    for i in range(1,len(a)+1):
        for j in range(1,len(b)+1):
            L[i][j]=L[i-1][j-1]+1 if a[i-1]==b[j-1] else max(L[i-1][j],L[i][j-1])
    return L[-1][-1]
for a,b in [("mines","smiles"),("abcde","acfdeg"),("aba","bab"),("cart","score"),("abcdef","bdaefc")]:
    print(f"indel {a}->{b}", edit(a,b,allow_sub=False)[-1][-1], "via LCS", len(a)+len(b)-2*lcs(a,b),
          "| lev sub=1", edit(a,b,1)[-1][-1])
D2=edit("INTENTION","EXECUTION",2)
print("intention->execution sub=1", edit("INTENTION","EXECUTION",1)[-1][-1], "sub=2", D2[-1][-1])
for i,ch in enumerate("#INTENTION"): print("  ", ch, D2[i])
for s in (1,2):
    D=edit("STALL","TABLE",s); print(f"STALL->TABLE sub={s}", D[-1][-1])
    for i,ch in enumerate("#STALL"): print("  ", ch, D[i])

# ======================================================================
# LECTURE SLIDES, batch 2 (B Durgahee 2025/2026): IntroToAI, AI_Search_I, AI_Search_II,
# AI_Search_III, Essential_Translation_FOL handout
# ======================================================================
import heapq
from collections import deque
print("\n=== LECTURE: Search I (uninformed) ===")
# CS188-style graph used for the BFS/DFS exercises (children in alphabetical order, dashed q-r edge ignored)
G1 = {"S":["d","e","p"],"d":["b","c","e"],"b":["a"],"c":["a"],"a":[],"e":["h","r"],
      "h":["p","q"],"p":["q"],"q":[],"r":["f"],"f":["c","G"],"G":[]}
def tree_bfs(g, s, goal):
    fr=deque([[s]]); order=[]
    while fr:
        path=fr.popleft(); n=path[-1]; order.append(n)
        if n==goal: return order, path
        for c in g[n]: fr.append(path+[c])
def tree_dfs(g, s, goal):
    fr=[[s]]; order=[]
    while fr:
        path=fr.pop(); n=path[-1]; order.append(n)
        if n==goal: return order, path
        for c in reversed(g[n]): fr.append(path+[c])
for name,f in [("BFS",tree_bfs),("DFS",tree_dfs)]:
    o,p=f(G1,"S","G"); print(f"S-graph {name} tree search: expanded {len(o)}: {' '.join(o)} | path {'-'.join(p)}")
GA = {"A":["B","C","E"],"B":["D","E"],"E":["D"],"C":["F","G"],"D":[],"F":[],"G":[]}
for name,f in [("BFS",tree_bfs),("DFS",tree_dfs)]:
    o,p=f(GA,"A","G"); print(f"A-graph (alphabetical children) {name}: {' '.join(o)} | path {'-'.join(p)}")
# 2x2 "3-puzzle": blank moves in order Up, Down, Left, Right
def puzzle_moves(s, w):
    i=s.index("_"); r,c=divmod(i,w); out=[]
    for name,dr,dc in [("U",-1,0),("D",1,0),("L",0,-1),("R",0,1)]:
        rr,cc=r+dr,c+dc
        if 0<=rr<len(s)//w and 0<=cc<w:
            j=rr*w+cc; t=list(s); t[i],t[j]=t[j],t[i]; out.append((name,"".join(t)))
    return out
def graph_bfs_puzzle(start, goal, w):
    fr=deque([(start,[])]); seen={start}; order=[]
    while fr:
        s,path=fr.popleft(); order.append(s)
        if s==goal: return order, path
        for m,t in puzzle_moves(s,w):
            if t not in seen: seen.add(t); fr.append((t,path+[m]))
o,p=graph_bfs_puzzle("_132","123_",2)
print("3-puzzle BFS (graph search, blank U,D,L,R): states popped", o, "moves", p)
# DFID on the lecture tree (children left to right)
T_id={"A":["B","C","D"],"B":["E"],"C":["F","G"],"D":["H"],"G":["I"],"H":["J","K"]}
def dls(n, lim, goal, out):
    out.append(n)
    if n==goal: return True
    if lim==0: return False
    return any(dls(c, lim-1, goal, out) for c in T_id.get(n,[]))
for lim in range(4):
    out=[]; found=dls("A",lim,"I",out); print(f"DFID limit {lim}: {' '.join(out)}{'  <- goal' if found else ''}")
    if found: break
def ucs(g, s, goal):  # g: {n: [(child, cost)]}; graph search with replace-if-cheaper
    fr=[(0,s,[s])]; best={s:0}; explored=set(); order=[]
    while fr:
        c,n,path=heapq.heappop(fr)
        if n in explored or c>best.get(n,1e18): continue
        order.append((n,c))
        if n==goal: return c, path, order
        explored.add(n)
        for ch,w in g.get(n,[]):
            if ch not in explored and c+w<best.get(ch,1e18):
                best[ch]=c+w; heapq.heappush(fr,(c+w,ch,path+[ch]))
ucs_walk={"S":[("A",1),("B",4)],"A":[("C",2)],"C":[("D",4)],"B":[("D",1)],"D":[("G",3)]}
print("UCS walk-through:", ucs(ucs_walk,"S","G"))
ucs_ex={"S":[("d",3),("e",9),("p",1)],"d":[("b",1),("c",8),("e",2)],"b":[("a",2)],"c":[("a",2)],
        "e":[("h",8),("r",2)],"h":[("p",4),("q",4)],"p":[("q",15)],"r":[("f",2)],"f":[("c",3),("G",2)]}
c,p,o=ucs(ucs_ex,"S","G"); print("UCS exercise: cost",c,"path","-".join(p),"pop order",o)
# Jug problem: (3L, 5L), start (0,0), goal one jug = 2 and other empty, cost = litres drawn from source
def jug():
    fr=[(0,(0,0),[])]; best={(0,0):0}
    while fr:
        c,(x,y),path=heapq.heappop(fr)
        if c>best[(x,y)]: continue
        if (x,y) in [(2,0),(0,2)]: return c,path
        nxt=[("fill3",(3,y),3-x),("fill5",(x,5),5-y),("empty3",(0,y),0),("empty5",(x,0),0)]
        t=min(x,5-y); nxt.append(("pour3->5",(x-t,y+t),0))
        t=min(y,3-x); nxt.append(("pour5->3",(x+t,y-t),0))
        for name,s,w in nxt:
            if c+w<best.get(s,1e9): best[s]=c+w; heapq.heappush(fr,(c+w,s,path+[(name,s)]))
print("jug problem min water drawn:", jug())

print("\n=== LECTURE: Search II (informed) ===")
def best_first(g, h, s, goal, mode):
    # mode "greedy": priority h; "astar": g+h. Graph search, replace-if-better, ties by insertion order.
    cnt=0; fr=[(h[s] if mode=="greedy" else h[s], cnt, 0, s, [s])]; best={s:0}; closed=set(); order=[]
    while fr:
        f,_,c,n,path=heapq.heappop(fr)
        if n in closed: continue
        order.append(f"{n}({f})")
        if n==goal: return c, path, order
        closed.add(n)
        for ch,w in g.get(n,[]):
            if ch in closed: continue
            nc=c+w
            if mode=="astar" and nc>=best.get(ch,1e18): continue
            best[ch]=min(nc,best.get(ch,1e18)); cnt+=1
            heapq.heappush(fr,((h[ch] if mode=="greedy" else nc+h[ch]),cnt,nc,ch,path+[ch]))
def undirected(edges):
    g={}
    for a,b,w in edges: g.setdefault(a,[]).append((b,w)); g.setdefault(b,[]).append((a,w))
    for k in g: g[k].sort()
    return g
cls=undirected([("a","b",100),("a","f",120),("b","c",80),("b","d",90),("b","e",70),("c","i",145),
                ("d","h",80),("e","h",80),("f","g",50),("g","i",250),("h","i",60)])
v={"a":300,"b":195,"c":120,"d":123,"e":125,"f":260,"g":235,"h":55,"i":0}
print("class exercise greedy:", best_first(cls,v,"a","i","greedy"))
print("class exercise A*:   ", best_first(cls,v,"a","i","astar"))
def true_cost(g, goal):
    return {n: ucs(g, n, goal)[0] for n in g}
tc=true_cost(cls,"i"); print("  v admissible?", all(v[n]<=tc[n] for n in v), "true costs", tc)
ax=undirected([("a","b",9),("a","c",4),("a","d",7),("b","e",11),("c","e",17),("c","f",12),("d","f",14),("e","z",5),("f","z",9)])
hx={"a":21,"b":14,"c":18,"d":18,"e":5,"f":8,"z":0}
print("A* exercise a->z:", best_first(ax,hx,"a","z","astar"))
tcx=true_cost(ax,"z"); print("  h admissible?", all(hx[n]<=tcx[n] for n in hx), "true costs", tcx)
teg={"S":[("a",1)],"a":[("b",1),("d",3),("e",8)],"b":[("c",1)],"e":[("d",1)],"d":[("G",2)]}
ht={"S":6,"a":5,"b":6,"c":7,"d":2,"e":1,"G":0}
print("Teg Grenager greedy:", best_first(teg,ht,"S","G","greedy")[:2], "UCS:", ucs(teg,"S","G")[:2], "A*:", best_first(teg,ht,"S","G","astar")[:2])
# 'Is A* optimal?': tree-search A*, goal test on pop
bad={"S":[("A",1),("G",5)],"A":[("G",3)]}; hb={"S":7,"A":6,"G":0}
print("inadmissible example A* returns:", best_first(bad,hb,"S","G","astar")[:2], "true optimum:", ucs(bad,"S","G")[:2])
# 8-puzzle A*, h = misplaced tiles (blank not counted), g = depth
start, goal = "2831647_5", "1238_4765"
def misplaced(s): return sum(1 for a,b in zip(s,goal) if a!="_" and a!=b)
def astar_puzzle():
    cnt=0; fr=[(misplaced(start),cnt,0,start,[])]; seen={start:0}; exp=0
    while fr:
        f,_,gg,s,path=heapq.heappop(fr)
        if s==goal: return gg, path, exp
        exp+=1
        for m,t in puzzle_moves(s,3):
            if t not in seen or gg+1<seen[t]:
                seen[t]=gg+1; cnt+=1; heapq.heappush(fr,(gg+1+misplaced(t),cnt,gg+1,t,path+[m]))
print("8-puzzle h(start) =", misplaced(start), "| A* solution depth, blank moves, nodes expanded:", astar_puzzle())

print("\n=== LECTURE: Search III (adversarial) ===")
run("3-12-8 lecture tree", [[3,12,8],[2,4,6],[14,5,2]])
run("minimax exercise (3 levels)", [[[4,3],[6,2]],[[2,1],[9,5],[3,1]],[[5,4],[7,5]]])
big=[[ [[4,3,5],[2,1]], [[4,2,3]], [[5,4],[7],[3,2]] ],
     [ [[1,4,0]], [[5,3],[0]], [[2,7,4],[3,6],[5,3,1]] ]]
run("big exercise", big)
def ab_named(t, is_max, a=float("-inf"), b=float("inf"), seen=None):
    # t: ("label", value) leaf or ("label", [children]); returns value, records visited leaf labels
    lab, x = t
    if not isinstance(x, list): seen.append(lab); return x
    v = float("-inf") if is_max else float("inf")
    for c in x:
        y = ab_named(c, not is_max, a, b, seen)
        if is_max:
            v=max(v,y)
            if v>=b: break
            a=max(a,v)
        else:
            v=min(v,y)
            if v<=a: break
            b=min(b,v)
    return v
ex1=("root",[("a",[("b",10),("c",8)]),("d",[("e",4),("f",50)])])
seen=[]; print("exercise 1 value", ab_named(ex1,True,seen=seen), "edges to leaves read", seen, "-> pruned: f")
ex2=("root",[("a",[("b",[("c",10),("d",6)]),("e",[("f",100),("g",8)])]),
             ("h",[("i",[("j",1),("k",2)]),("l",[("m",20),("n",4)])])])
seen=[]; print("exercise 2 value", ab_named(ex2,True,seen=seen), "leaves read", seen, "-> pruned: g, and the whole subtree l (m, n)")
def gen_mm(t, player):  # utility tuples; player index maximises its own component
    if isinstance(t, tuple): return t
    vals=[gen_mm(c,(player+1)%3) for c in t]
    return max(vals, key=lambda u: u[player])
gtree=[[[(1,1,6),(0,0,7)],[(9,9,0),(8,8,1)]],[[(9,9,0),(7,7,2)],[(0,0,8),(0,0,7)]]]
print("generalized minimax root (red, blue, pacman):", gen_mm(gtree,0))
print("expected airport time:", 0.25*20+0.5*30+0.25*60)
ex={"Left":[(F(1,4),12),(F(1,4),8),(F(1,2),4)],"Center":[(F(1,2),8),(F(1,2),6)],"Right":[(F(1,3),12),(F(2,3),6)]}
vals={k:sum(p*x for p,x in v) for k,v in ex.items()}; print("expectimax:", vals, "best", max(vals,key=vals.get))

print("\n=== HANDOUT: Essential translation to FOL (finite-model checks) ===")
from itertools import combinations
D=range(4)
def subsets(n):
    for r in range(n+1):
        for c in combinations(range(n),r): yield set(c)
ok=True
for H in subsets(4):
    h=lambda x:x in H
    exactly1=any(all(h(x) and ((not h(y)) or x==y) for y in D) for x in D)
    exactly2=any(all(h(x) and h(y) and x!=y and ((not h(z)) or z==x or z==y) for z in D) for x in D for y in D)
    atleast2=any(h(x) and h(y) and x!=y for x in D for y in D)
    atmost1=all((not h(x)) or (not h(y)) or x==y for x in D for y in D)
    atmost2=all(not(h(x) and h(y) and x!=y) or (not h(z)) or z==x or z==y for x in D for y in D for z in D)
    only0=h(0) and all(x==0 or not h(x) for x in D)          # "only Socrates (=0) is human"
    allbut0=(not h(0)) and all(x==0 or h(x) for x in D)      # "all but Socrates are human"
    n=len(H)
    ok &= (exactly1==(n==1)) and (exactly2==(n==2)) and (atleast2==(n>=2)) and (atmost1==(n<=1)) \
          and (atmost2==(n<=2)) and (only0==(H=={0})) and (allbut0==(H=={1,2,3}))
print("numerical / only / all-but formulas correct on every subset of a 4-element domain:", ok)
# quantifier-order table: which of the 10 attracts() sentences are equivalent (all relations on a 3-element domain)
D3=range(3); pairs=[(x,y) for x in D3 for y in D3]
forms={1:lambda R:all((x,y) in R for x in D3 for y in D3), 2:lambda R:all((x,y) in R for y in D3 for x in D3),
 3:lambda R:any((x,y) in R for x in D3 for y in D3), 4:lambda R:any((x,y) in R for y in D3 for x in D3),
 5:lambda R:all((x,y) not in R for x in D3 for y in D3), 6:lambda R:all((x,y) not in R for y in D3 for x in D3),
 7:lambda R:all(any((x,y) in R for y in D3) for x in D3), 8:lambda R:any(all((x,y) in R for x in D3) for y in D3),
 9:lambda R:all(any((x,y) in R for x in D3) for y in D3), 10:lambda R:any(all((x,y) in R for y in D3) for x in D3)}
rels=[{p for i,p in enumerate(pairs) if m>>i&1} for m in range(1<<len(pairs))]
eq=lambda a,b: all(forms[a](R)==forms[b](R) for R in rels)
print("1≡2", eq(1,2), "3≡4", eq(3,4), "5≡6", eq(5,6), "7≡9", eq(7,9), "8≡10", eq(8,10), "7≡8", eq(7,8))

print("\n=== IMAGE: Rules of inference table (Calcworkshop) — every tautology column ===")
rules={
 "Modus Ponens ((p→q)∧p)⇒q":("imp(imp(p,q) and p, q)","pq"),
 "Modus Tollens CORRECT ((p→q)∧¬q)⇒¬p":("imp(imp(p,q) and not q, not p)","pq"),
 "Modus Tollens AS PRINTED ((p→q)∧¬q)⇒¬q":("imp(imp(p,q) and not q, not q)","pq"),
 "Hypothetical syllogism ((p→q)∧(q→r))⇒(p→r)":("imp(imp(p,q) and imp(q,r), imp(p,r))","pqr"),
 "Disjunctive syllogism ((p∨q)∧¬p)⇒q":("imp((p or q) and not p, q)","pq"),
 "Addition p⇒p∨q":("imp(p, p or q)","pq"),
 "Simplification (p∧q)⇒p":("imp(p and q, p)","pq"),
 "Conjunction p∧q⇒(p∧q)":("imp(p and q, p and q)","pq"),
 "Resolution ((p∨q)∧(¬p∨r))⇒(q∨r)":("imp((p or q) and ((not p) or r), q or r)","pqr"),
}
for k,(e,a) in rules.items(): print(" ", k, "tautology:", not valid(e,a))
# The printed Modus Tollens line is a tautology only because its conclusion repeats a premise (¬q ⇒ ¬q);
# it does not license the inference ¬p, which is what the rule column (∴ ¬p) states.
print("  printed MT conclusion ¬q follows from premise ¬q alone (trivial):", not valid("imp(not q, not q)","q"),
      "| ¬q alone does NOT give ¬p:", bool(valid("imp(not q, not p)","pq")))
print("  fallacies for contrast: affirming the consequent ((p→q)∧q)⇒p tautology?", not valid("imp(imp(p,q) and q, p)","pq"),
      "| denying the antecedent ((p→q)∧¬p)⇒¬q tautology?", not valid("imp(imp(p,q) and not p, not q)","pq"))

print("\n=== IMAGE: AIMA Fig 7.11 standard logical equivalences (a=α, b=β, c=γ) ===")
equivs={
 "commutativity of ∧":("(a and b)==(b and a)","ab"),
 "commutativity of ∨":("(a or b)==(b or a)","ab"),
 "associativity of ∧":("((a and b) and c)==(a and (b and c))","abc"),
 "associativity of ∨":("((a or b) or c)==(a or (b or c))","abc"),
 "double-negation elimination":("(not (not a))==a","a"),
 "contraposition":("imp(a,b)==imp(not b, not a)","ab"),
 "implication elimination":("imp(a,b)==((not a) or b)","ab"),
 "biconditional elimination":("(a==b)==(imp(a,b) and imp(b,a))","ab"),
 "de Morgan ¬(α∧β)":("(not (a and b))==((not a) or (not b))","ab"),
 "de Morgan ¬(α∨β)":("(not (a or b))==((not a) and (not b))","ab"),
 "distributivity of ∧ over ∨":("(a and (b or c))==((a and b) or (a and c))","abc"),
 "distributivity of ∨ over ∧":("(a or (b and c))==((a or b) and (a or c))","abc"),
}
print("  all 12 equivalences valid:", all(not valid(e,s) for e,s in equivs.values()), "| count", len(equivs))
print("  common wrong 'equivalences': converse imp(a,b)≡imp(b,a)?", not valid("imp(a,b)==imp(b,a)","ab"),
      "| inverse imp(a,b)≡imp(¬a,¬b)?", not valid("imp(a,b)==imp(not a,not b)","ab"),
      "| ¬(α⇒β)≡(α∧¬β)?", not valid("(not imp(a,b))==(a and not b)","ab"))

print("\n=== LAB 5: Tic Tac Toe minimax vs alpha-beta (see week-05 lab5_tictactoe_alphabeta.py) ===")
import importlib.util, os
_p=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","semester-1","week-05-adversarial-search","lab5_tictactoe_alphabeta.py")
_spec=importlib.util.spec_from_file_location("lab5",_p); lab5=importlib.util.module_from_spec(_spec); _spec.loader.exec_module(lab5)
_g=lab5.Game()
_a=_g.best_move(False,'X'); _b=_g.best_move(True,'X')
print("  empty board, X(MIN) to move: minimax value", _a[0], "move", _a[1:3], "nodes", _a[4],
      "| alpha-beta value", _b[0], "move", _b[1:3], "nodes", _b[4], "| node ratio", round(_a[4]/_b[4],1))
print("  AI never loses (results over every X strategy):", sorted(lab5._ai_never_loses()))

# ======================================================================
# TUTORIALS 1-5 (lecturer's tutorial sheets)
# ======================================================================
print("\n=== TUTORIAL 1 Q4.10: S-A-B-C graph (h: S8 A8 B4 C3 D∞ E∞ G0) ===")
INF=float("inf")
T1={"S":[("A",3),("B",1),("C",8)],"A":[("D",3),("E",7),("G",15)],"B":[("G",20)],"C":[("G",5)],"D":[],"E":[],"G":[]}
T1h={"S":8,"A":8,"B":4,"C":3,"D":INF,"E":INF,"G":0}
def hstar(n):
    if n=="G": return 0
    return min([w+hstar(c) for c,w in T1[n]] or [INF])
print("h* :", {n:hstar(n) for n in T1}, "| admissible (h<=h* everywhere):", all(T1h[n]<=hstar(n) for n in T1))
T1u={n:[c for c,_ in T1[n]] for n in T1}
cost=lambda p: sum(dict(T1[a])[b] for a,b in zip(p,p[1:]))
for name,f in [("DFS",tree_dfs),("BFS",tree_bfs)]:
    o,p=f(T1u,"S","G"); print(f"{name} (alphabetical, goal test on pop): popped {' '.join(o)} | path {'-'.join(p)} cost {cost(p)}")
c,p,o=ucs(T1,"S","G"); print("UCS:", " ".join(f"{n}({g})" for n,g in o), "| path", "-".join(p), "cost", c)
for m in ("astar","greedy"):
    c,p,o=best_first(T1,T1h,"S","G",m); print(m, " ".join(o), "| path", "-".join(p), "cost", c)

print("\n=== TUTORIAL 1 Q2: missionaries and cannibals ===")
def mc_ok(m,c): return 0<=m<=3 and 0<=c<=3 and (m==0 or m>=c) and (3-m==0 or 3-m>=3-c)
start=(3,3,1); goal=(0,0,0); prev={start:None}; q=deque([start])
while q:
    s=q.popleft()
    m,c,b=s; d=-1 if b else 1
    for dm,dc in [(1,0),(2,0),(0,1),(0,2),(1,1)]:
        t=(m+d*dm,c+d*dc,1-b)
        if mc_ok(t[0],t[1]) and t not in prev: prev[t]=s; q.append(t)
path=[]; s=goal
while s: path.append(s); s=prev[s]
path.reverse()
legal=[(m,c,b) for m in range(4) for c in range(4) for b in (0,1) if mc_ok(m,c)]
print("optimal crossings", len(path)-1, "| path (M_left,C_left,boat_left)", path, "| legal states", len(legal), "| reachable from the start", len(prev))

print("\n=== TUTORIAL 1 Q1: two friends meeting ===")
def meet(adj, a, b):
    # BFS on joint states; returns min turns, and whether some optimal-or-any solution avoids repeats
    seen={(a,b):0}; q=deque([(a,b)])
    while q:
        s=q.popleft()
        if s[0]==s[1]: return seen[s]
        for x in adj[s[0]]:
            for y in adj[s[1]]:
                if (x,y) not in seen: seen[(x,y)]=seen[s]+1; q.append((x,y))
    return None
two={"A":["B"],"B":["A"]}
print("Q1.3 two cities joined by one road, friends at A and B: meeting possible?", meet(two,"A","B"))
def simple_solution_exists(adj,a,b):
    # DFS over joint moves where neither friend ever revisits a city it has been in
    def go(x,y,v1,v2):
        if x==y: return True
        return any(go(nx,ny,v1|{nx},v2|{ny}) for nx in adj[x] for ny in adj[y] if nx not in v1 and ny not in v2)
    return go(a,b,{a},{b})
# smallest example found by brute force over all connected maps of up to 6 cities (none exists with 5 or fewer):
# triangle A-B-C with a tail A-D-E-F; friends start at A and F (an odd distance apart, 3 roads)
tri={"A":["B","C","D"],"B":["A","C"],"C":["A","B"],"D":["A","E"],"E":["D","F"],"F":["E"]}
print("Q1.4 triangle+tail, friends at A and F: fewest turns", meet(tri,"A","F"),
      "| solvable without either friend repeating a city?", simple_solution_exists(tri,"A","F"))

print("\n=== TUTORIAL 2: Jaccard and cosine ===")
from fractions import Fraction as Fr
A={0,1,2,5,6}; B={0,2,3,5,7,9}
print("Q1a JS(A,B) =", Fr(len(A&B),len(A|B)), "=", len(A&B)/len(A|B))
docs={1:"I am Sam",2:"Sam I am",3:"I do not like green eggs and ham",4:"I do not like them Sam I am"}
g2={k:{tuple(v.split()[i:i+2]) for i in range(len(v.split())-1)} for k,v in docs.items()}
for i,j in [(1,2),(1,3),(1,4),(2,3),(2,4),(3,4)]:
    print(f"  JS(D{i},D{j}) =", Fr(len(g2[i]&g2[j]),len(g2[i]|g2[j])), round(len(g2[i]&g2[j])/len(g2[i]|g2[j]),4))
union=set().union(*g2.values()); print("  union of per-document 2-grams:", len(union), "| contains (Sam,Sam)?", ("Sam","Sam") in union, "(am,I)?", ("am","I") in union)
corp="I am Sam Sam I am I do not like green eggs and ham I do not like them Sam I am".split()
cg={tuple(corp[i:i+2]) for i in range(len(corp)-1)}; print("  2-grams of the concatenated corpus:", len(cg), "| = sheet's list of 14?", len(cg)==14)
c3=lambda s:{s[i:i+3] for i in range(len(s)-2)}
print("  char 3-grams of D1 ∪ D2:", sorted(c3("iamsam")|c3("samiam")))
vocab="I am Sam do not like green eggs and ham them".split()
def ctx(pos,r=2):
    v=[0]*len(vocab)
    for k in range(max(0,pos-r),min(len(corp),pos+r+1)):
        if k!=pos: v[vocab.index(corp[k])]+=1
    return tuple(v)
likes=[i for i,w in enumerate(corp) if w=="like"]; v1,v2=ctx(likes[0]),ctx(likes[1])
print("  v1 like", v1, "matches sheet:", v1==(0,0,0,1,1,0,1,1,0,0,0), "| v2 like", v2, "matches sheet:", v2==(0,0,1,1,1,0,0,0,0,0,1))
import math
cs=cos(v1,v2); print("  Q1c cosine similarity", round(cs,4), "| 1 - cos =", round(1-cs,4), "| angular distance arccos =", round(math.degrees(math.acos(cs)),2), "deg =", round(math.acos(cs),4), "rad (π/3)")

print("\n=== TUTORIAL 3: dice expectimax, initial roll (1,2,4) ===")
def score(d):
    s=sum(d); a=sorted(d)
    if a[0]==a[2]: sp=15
    elif a[0]==a[1] or a[1]==a[2]: sp=10
    elif a in ([1,2,3],[2,3,4]): sp=7
    else: sp=0
    return max(sp,s)
roll=(1,2,4)
chance=[]
for k in range(3):
    outs=[score(roll[:k]+(x,)+roll[k+1:]) for x in range(1,5)]
    chance.append((f"reroll die {k+1} (the {roll[k]})", outs, Fr(sum(outs),4)))
for n,o,v in chance: print(" ", n, "outcomes 1..4 ->", o, "expected", v, "=", float(v))
print("  no reroll (terminal child of root):", score(roll))
best=max(chance+[("no reroll",[],Fr(score(roll)))], key=lambda t:t[2]); print("  root =", float(best[2]), "->", best[0])

print("\n=== TUTORIAL 4: propositional logic ===")
from itertools import product as _prod
def count_models(expr, atoms="ABCD"):
    return sum(1 for v in _prod([True,False],repeat=len(atoms)) if eval(expr,{},dict(zip(atoms,v))))
print("Q2 models over A,B,C,D: a", count_models("(A and B) or (B and C)"), "b", count_models("A or B"),
      "c", count_models("(A==B)==C"), "(c as A⇔(B⇔C):", count_models("A==(B==C)"), ")")
q3={"p∨(p∧q) ≡ p":("(p or (p and q))==p","pq"),
    "¬(p∨(¬p∧q)) ≡ ¬p∧¬q":("(not (p or ((not p) and q)))==((not p) and (not q))","pq"),
    "(p∧q)→r ≡ p→(q→r)":("imp(p and q, r)==imp(p, imp(q, r))","pqr"),
    "¬(p→q) ≡ p∧¬q":("(not imp(p,q))==(p and not q)","pq")}
for k,(e,a) in q3.items(): print("  Q3.1", k, "valid:", not valid(e,a))
f="imp(q,p) and ((not q)==(p or q))"
print("  Q3.2 models of (q→p)∧(¬q↔(p∨q)):", [m for m in ({"p":a,"q":b} for a in (True,False) for b in (True,False)) if eval(f,{},{**m,"imp":lambda x,y:(not x) or y})],
      "| ≡ (p∨¬q)∧(p∨q)∧(¬p∨¬q)∧¬q ?", not valid(f"({f})==((p or not q) and (p or q) and ((not p) or (not q)) and (not q))","pq"),
      "| ≡ p∧¬q ?", not valid(f"({f})==(p and not q)","pq"))
def status(e,a):
    n=len(a); m=sum(1 for v in _prod([True,False],repeat=n) if eval(e,{},{**dict(zip(a,v)),"imp":lambda x,y:(not x) or y}))
    return "valid" if m==2**n else ("unsatisfiable" if m==0 else "neither")
q4={"a":("imp(S,S)","S"),"b":("imp(S,F)","SF"),"c":("imp(imp(S,F),imp(not S,not F))","SF"),"d":("S or F or not F","SF"),
    "e":("imp(S and H,F)==(imp(S,F) or imp(H,F))","SFH"),"f":("imp(imp(S,F),imp(S and H,F))","SFH"),
    "g":("B or D or imp(B,D)","BD"),"h":("(B and D) or not D","BD")}
print("  Q4", {k:status(*v) for k,v in q4.items()})
print("  Q5 password KB |= ¬S?", entails("imp(not P, O) and imp(S, R) and not (O and R) and not P", "not S", "POSR"))
print("  Q6 KB |= t?", entails("imp(p,q) and ((not q) and r) and imp(not p, s) and imp(s,t)", "t", "pqrst"))
print("  Q7 KB |= s∨t?", entails("p and imp(p,q) and (s or r) and imp(r, not q)", "s or t", "pqrst"))
print("  Q8 KB |= v?", entails("imp(p,q) and imp(r,s) and (p or r) and imp(s,t) and (not t) and imp(q, imp(u,v)) and u", "v", "pqrstuv"))
print("  Q9 (P∧Q→R)∧(P∨Q∨R)→((P↔Q)→R) valid:", not valid("imp(imp(P and Q, R) and (P or Q or R), imp(P==Q, R))","PQR"))
print("  Q10 (a) (P→Q) |= (¬Q→¬P):", entails("imp(P,Q)","imp(not Q, not P)","PQ"),
      "| (b) ((Q→P)∧Q)→P valid:", not valid("imp(imp(Q,P) and Q, P)","PQ"),
      "| (c) (P→Q) |= ((P→R)→(Q→R)):", entails("imp(P,Q)","imp(imp(P,R),imp(Q,R))","PQR"),
      "countermodels:", [m for m in valid("imp(imp(P,Q), imp(imp(P,R),imp(Q,R)))","PQR")])
# propositional resolution for Q9, clause by clause
def pres(c1,c2):
    out=[]
    for l in c1:
        if -l in c2: out.append(sorted(set(c1)-{l}|set(c2)-{-l}))
    return out
P_,Q_,R_=1,2,3
cl={1:[-1,-2,3],2:[1,2,3],3:[-1,2],4:[1,-2],5:[-3]}
for n,i,j in [(6,1,5),(7,2,5),(8,6,3),(9,6,4),(10,7,8),(11,9,10)]:
    cl[n]=pres(cl[i],cl[j])[0]
names={1:"P",2:"Q",3:"R"}; sh=lambda c:" ∨ ".join(("¬" if l<0 else "")+names[abs(l)] for l in c) or "□"
print("  Q9 resolution:", "; ".join(f"{n}. {sh(cl[n])} (Res {i}&{j})" for n,i,j in [(6,1,5),(7,2,5),(8,6,3),(9,6,4),(10,7,8),(11,9,10)]))

print("\n=== TUTORIAL 5: first-order logic ===")
# Q1(b) Hoofers club, brute force over all models (members Tony, ShiKuo, Ellen; things rain, snow)
Ms=["Tony","ShiKuo","Ellen"]; Th=["rain","snow"]
ans=set(); nmod=0
for sk in _prod([0,1],repeat=3):
  for mc in _prod([0,1],repeat=3):
    for lk in _prod([0,1],repeat=6):
      S_=dict(zip(Ms,sk)); M_=dict(zip(Ms,mc)); L_={(m,t):lk[i*2+j] for i,m in enumerate(Ms) for j,t in enumerate(Th)}
      kb=all(S_[x] or M_[x] for x in Ms) and all(not(M_[x] and L_[(x,"rain")]) for x in Ms) and all((not S_[x]) or L_[(x,"snow")] for x in Ms) \
         and all((not L_[("Ellen",y)]) or not L_[("Tony",y)] for y in Th) and all(L_[("Tony",y)] or L_[("Ellen",y)] for y in Th) \
         and L_[("Tony","rain")] and L_[("Tony","snow")]
      if kb:
          nmod+=1; ans.add(tuple(x for x in Ms if M_[x] and not S_[x]))
print("Q1b models of KB:", nmod, "| members who are climber-not-skier, per model:", ans)
# FOL resolution proofs using the lecture's unify/resolve (variables: x y z m n w t)
def proof(title, cls, steps):
    print(" ", title)
    for n,i,j,pick in steps:
        r=resolve(cls[i],cls[j]); cls[n]=r[pick][0]
        print(f"    {n}. {show_cl(cls[n])}  [Res {i}&{j}] {r[pick][1]}")
proof("Q1a who is a parent of Jane (answer literal Ans(z))",
      {1:[(1,("Father","Tom","Jane"))],2:[(1,("Father","Bob","Anne"))],3:[(0,("Father","x","y")),(1,("Parent","x","y"))],
       4:[(0,("Parent","z","Jane")),(1,("Ans","z"))]},
      [(5,4,3,0),(6,5,1,0)])
proof("Q2 Ravi likes peanuts (adds the missing link Alive(x)→¬Killed(x))",
      {1:[(0,("Food","x")),(1,("Likes","Ravi","x"))],2:[(1,("Food","Apple"))],3:[(1,("Food","Chicken"))],
       4:[(0,("Eats","y","z")),(1,("Killed","y")),(1,("Food","z"))],5:[(1,("Eats","Ajay","Peanuts"))],6:[(1,("Alive","Ajay"))],
       7:[(0,("Eats","Ajay","w")),(1,("Eats","Rita","w"))],8:[(0,("Alive","m")),(0,("Killed","m"))],
       9:[(0,("Likes","Ravi","Peanuts"))]},
      [(10,9,1,0),(11,10,4,0),(12,11,5,0),(13,12,8,0),(14,13,6,0)])
proof("Q3 Lulu (intended reading: the PARENT is alive); query Older(Lulu, x) with answer literal",
      {1:[(1,("Mother","Lulu","Fifi"))],2:[(1,("Alive","Lulu"))],3:[(0,("Mother","x","y")),(1,("Parent","x","y"))],
       4:[(0,("Parent","m","n")),(0,("Alive","m")),(1,("Older","m","n"))],5:[(0,("Older","Lulu","z")),(1,("Ans","z"))]},
      [(6,5,4,0),(7,6,3,0),(8,7,1,0),(9,8,2,0)])
proof("Q4 Marcus hates Caesar",
      {1:[(1,("Person","Marcus"))],2:[(1,("Pompeian","Marcus"))],3:[(0,("Pompeian","x")),(1,("Roman","x"))],4:[(1,("Ruler","Caesar"))],
       5:[(0,("Roman","y")),(1,("Loyalto","y","Caesar")),(1,("Hate","y","Caesar"))],6:[(1,("Loyalto","z",("f","z")))],
       7:[(0,("Person","m")),(0,("Ruler","n")),(0,("Tryassassinate","m","n")),(0,("Loyalto","m","n"))],
       8:[(1,("Tryassassinate","Marcus","Caesar"))],9:[(0,("Hate","Marcus","Caesar"))]},
      [(10,9,5,0),(11,10,3,0),(12,11,2,0),(13,12,7,0),(14,13,1,0),(15,14,4,0),(16,15,8,0)])
proof("Q4' (second 'Question 4') Is Harry faster than Ralph?  G = Skolem constant for the greyhound",
      {1:[(0,("Horse","x")),(0,("Dog","y")),(1,("Faster","x","y"))],21:[(1,("Greyhound","G"))],22:[(0,("Rabbit","z")),(1,("Faster","G","z"))],
       3:[(0,("Greyhound","w")),(1,("Dog","w"))],4:[(0,("Faster","m","n")),(0,("Faster","n","t")),(1,("Faster","m","t"))],
       5:[(1,("Horse","Harry"))],6:[(1,("Rabbit","Ralph"))],7:[(0,("Faster","Harry","Ralph"))]},
      [(8,7,4,0),(9,8,22,0),(10,9,6,0),(11,10,1,0),(12,11,5,0),(13,12,3,0),(14,13,21,0)])

# ======================================================================
# BATCH: Lab 2 (DP), Lab 6 (logic), Tutorial 1a, minimax tutorial, class notebook
# ======================================================================
print("\n=== MINIMAX TUTORIAL (in the class notebook, pp. 186-187) ===")
def ab_trace(t, is_max, a=float("-inf"), b=float("inf"), path="R", log=None, skipped=None):
    # t: number (leaf) or list; records (path, value, alpha, beta) for every node explored, and skipped child paths
    if not isinstance(t, list):
        log.append((path, t, None, None)); return t
    v = float("-inf") if is_max else float("inf")
    for i, c in enumerate(t):
        x = ab_trace(c, not is_max, a, b, f"{path}.{i+1}", log, skipped)
        if is_max:
            v = max(v, x)
            if v >= b:
                skipped += [f"{path}.{j+1}" for j in range(i+1, len(t))]; break
            a = max(a, v)
        else:
            v = min(v, x)
            if v <= a:
                skipped += [f"{path}.{j+1}" for j in range(i+1, len(t))]; break
            b = min(b, v)
    log.append((path, v, a, b)); return v
def leaves(t): return [t] if not isinstance(t, list) else [x for c in t for x in leaves(c)]
def mm_all(t, is_max, path="R", out=None):
    if not isinstance(t, list): return t
    v = (max if is_max else min)(mm_all(c, not is_max, f"{path}.{i+1}", out) for i, c in enumerate(t))
    out[path] = v; return v
def show_tut(name, t):
    vals = {}; root = mm_all(t, True, "R", vals)
    log, sk = [], []; v = ab_trace(t, True, log=log, skipped=sk)
    read = [p for p, x, a, b in log if a is None]
    print(name, "| minimax root", root, "| internal values", {k: vals[k] for k in sorted(vals, key=lambda s: (len(s), s))})
    print("   alpha-beta root", v, "| leaves read", len(read), "of", len(leaves(t)), "| pruned subtrees/leaves:", sk)
    print("   final (value, alpha, beta) at explored internal nodes:", [(p, x, a, b) for p, x, a, b in log if a is not None])
q1 = [[[4, 13], [2, 10], 16], [[1, 9, 6], 12], [[10, 8, 2], [7, 4]]]
show_tut("Q1", q1)
q2 = [[[0, 8, 6], [7, 11, 5], [1, 4, 6]], [[4, 1, 3], [3, 1, 7], [5, 1, 3]], [[3, 2, 0], [4, 9, 9], [5, 9, 10]]]
show_tut("Q2", q2)
show_tut("handwritten tree in Ai_261010 notes p9", [[[4, 6], [7, 9]], [[1, 2], [0, 1]], [[8, 1], [9, 2]]])

print("\n=== TUTORIAL 1a Q1: graph search A -> L (repeated states eliminated) ===")
T1a = {"A": [("B", 1), ("E", 3), ("F", 3)], "B": [("C", 1)], "C": [("D", 1)], "D": [("B", 1)],
       "E": [("A", 1), ("F", 2), ("G", 4)], "F": [("H", 1)], "G": [("F", 3), ("I", 1), ("L", 3)],
       "H": [("G", 2), ("I", 2)], "I": [], "L": [("E", 2), ("I", 1)]}
def gs(g, s, goal, kind):
    # graph search; alphabetical children; goal test on pop; a state is skipped if already expanded or already on the frontier
    fr = [(0, s, [s])]; closed = []; order = []
    while fr:
        if kind == "bfs": c, n, p = fr.pop(0)
        elif kind == "dfs": c, n, p = fr.pop()
        else:
            fr.sort(key=lambda x: (x[0], x[1])); c, n, p = fr.pop(0)
        if n in closed: continue
        order.append(f"{n}({c})" if kind == "ucs" else n)
        if n == goal: return order, p, c
        closed.append(n)
        kids = g[n] if kind != "dfs" else list(reversed(g[n]))
        for ch, w in kids:
            if ch in closed: continue
            if kind != "ucs" and any(ch == x[1] for x in fr): continue
            if kind == "ucs":
                old = [x for x in fr if x[1] == ch]
                if old and old[0][0] <= c + w: continue
                fr = [x for x in fr if x[1] != ch]
            fr.append((c + w, ch, p + [ch]))
for k in ("bfs", "ucs", "dfs"):
    o, p, c = gs(T1a, "A", "L", k); print(f"  {k.upper()}: expanded {' '.join(o)} | path {'-'.join(p)} cost {c}")

print("\n=== TUTORIAL 1a Q2: 12/8/3-litre jugs, measure exactly 1 litre ===")
CAP = (12, 8, 3)
def jug3_moves(s):
    out = []
    for i in range(3):
        if s[i] < CAP[i]: t = list(s); t[i] = CAP[i]; out.append((f"fill{CAP[i]}", tuple(t)))
    for i in range(3):
        if s[i] > 0: t = list(s); t[i] = 0; out.append((f"empty{CAP[i]}", tuple(t)))
    for i in range(3):
        for j in range(3):
            if i != j and s[i] > 0 and s[j] < CAP[j]:
                m = min(s[i], CAP[j] - s[j]); t = list(s); t[i] -= m; t[j] += m; out.append((f"pour{CAP[i]}->{CAP[j]}", tuple(t)))
    return out
start = (0, 0, 0); prev = {start: None}; q = deque([start]); goal = None
while q:
    s = q.popleft()
    if 1 in s: goal = s; break
    for a, t in jug3_moves(s):
        if t not in prev: prev[t] = (s, a); q.append(t)
path = []; s = goal
while prev[s]: s0, a = prev[s]; path.append(a); s = s0
print("  shortest solution:", list(reversed(path)), "->", goal, f"({len(path)} actions)")
# depth-limited search, limit 3, repeated states eliminated (a state already generated anywhere is not generated again)
seen = {start}; level = [start]; counts = []
for d in range(1, 4):
    nxt = []
    for s in level:
        for a, t in jug3_moves(s):
            if t not in seen: seen.add(t); nxt.append(t)
    counts.append(len(nxt)); level = nxt
print("  new states per depth 1..3 (repeats removed):", counts, "| goal states at depth 3:", [s for s in level if 1 in s])

print("\n=== LAB 2: edit distance and Jaccard (matches nltk 3.10 edit_distance / jaccard_distance) ===")
def lev(a, b):
    D = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1): D[i][0] = i
    for j in range(len(b) + 1): D[0][j] = j
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            D[i][j] = min(D[i-1][j] + 1, D[i][j-1] + 1, D[i-1][j-1] + (a[i-1] != b[j-1]))
    return D[-1][-1]
print("  Problem 1: ed('Shakespeare', 'shake spear') =", lev("Shakespeare", "shake spear"))
import re as _re
L = {1: "It might help to re-install Python if possible.", 2: "It can help to install Python again if possible.",
     3: "It can be so helpful to reinstall C++ if possible.", 4: "help It possible Python to re-install if might.",
     5: "I love Python programming."}
jd = lambda A, B: (len(A | B) - len(A & B)) / len(A | B)
W = lambda s: set(_re.findall(r"[A-Za-z+\-]+", s))
for k in range(2, 6):
    print(f"  S1 vs S{k}: edit {lev(L[1], L[k])} | Jaccard dist on character sets {round(jd(set(L[1]), set(L[k])), 4)}"
          f" | on raw .split() words {round(jd(set(L[1].split()), set(L[k].split())), 4)} | on words without punctuation {round(jd(W(L[1]), W(L[k])), 4)}")

print("\n=== LAB 6: model checking (harry.py and Clue) ===")
print("  harry KB |= rain?", entails("imp(not R, H) and (H or D) and not (H and D) and D", "R", "RHD"),
      "| KB |= not hagrid?", entails("imp(not R, H) and (H or D) and not (H and D) and D", "not H", "RHD"))
clue_kb = ("(Mu or Pl or Sc) and (Kn or Re or Wr) and (Ba or Ki or Li) and (not Mu) and (not Ki) and (not Re)"
           " and ((not Sc) or (not Wr) or (not Li)) and (not Pl) and (not Ba)")
syms = ["Mu", "Pl", "Sc", "Kn", "Re", "Wr", "Ba", "Ki", "Li"]
def ent(kb, q):
    for v in _prod([True, False], repeat=len(syms)):
        e = dict(zip(syms, v))
        if eval(kb, {}, e) and not eval(q, {}, e): return False
    return True
print("  Clue: entailed true:", [s for s in syms if ent(clue_kb, s)], "| entailed false:", [s for s in syms if ent(clue_kb, f"not {s}")])

print("\n=== CLASS NOTEBOOK: in-class answers ===")
ROM = {("Arad","Zerind"):75,("Arad","Sibiu"):140,("Arad","Timisoara"):118,("Zerind","Oradea"):71,("Oradea","Sibiu"):151,
       ("Timisoara","Lugoj"):111,("Lugoj","Mehadia"):70,("Mehadia","Drobeta"):75,("Drobeta","Craiova"):120,("Craiova","Rimnicu Vilcea"):146,
       ("Craiova","Pitesti"):138,("Sibiu","Fagaras"):99,("Sibiu","Rimnicu Vilcea"):80,("Rimnicu Vilcea","Pitesti"):97,
       ("Fagaras","Bucharest"):211,("Pitesti","Bucharest"):101,("Bucharest","Giurgiu"):90,("Bucharest","Urziceni"):85,
       ("Urziceni","Hirsova"):98,("Hirsova","Eforie"):86,("Urziceni","Vaslui"):142,("Vaslui","Iasi"):92,("Iasi","Neamt"):87}
RG = {}
for (u, v), w in ROM.items(): RG.setdefault(u, []).append((v, w)); RG.setdefault(v, []).append((u, w))
c, p, _ = ucs({k: sorted(v) for k, v in RG.items()}, "Arad", "Bucharest")
print("  Romania: class path Arad-Sibiu-Fagaras-Bucharest =", 140 + 99 + 211, "| optimal", c, "-".join(p))
# two friends: UCS over (i, j) with step cost max(d1, d2)
fr = [(0, ("Arad", "Bucharest"), [("Arad", "Bucharest")])]; best = {}
while fr:
    fr.sort(key=lambda x: x[0]); cst, (i, j), pth = fr.pop(0)
    if (i, j) in best: continue
    best[(i, j)] = cst
    if i == j: print("  two friends Arad/Bucharest: optimal meeting time", cst, "via", pth); break
    for a, wa in RG[i]:
        for b, wb in RG[j]:
            if (a, b) not in best: fr.append((cst + max(wa, wb), (a, b), pth + [(a, b)]))
print("  class example route: max(140,101) + max(80,97) =", max(140, 101) + max(80, 97))
g10 = {"S": [("A", 1), ("B", 5), ("C", 15)], "A": [("G", 10)], "B": [("G", 5)], "C": [("G", 5)], "G": []}
c, p, o = ucs(g10, "S", "G"); print("  class UCS example: cost", c, "path", "-".join(p), "| expanded", o)
print("  elevator (class model): 10 floors x 2 door states + 1 moving =", 10 * 2 + 1, "| hopscotch (class model): 2 x 10 x 10 =", 2 * 10 * 10)
from functools import lru_cache
@lru_cache(None)
def calls(i, j):   # number of calls edDistRecursive makes on prefixes of length i, j (base cases are 1 call)
    return 1 if i == 0 or j == 0 else 1 + calls(i-1, j-1) + calls(i-1, j) + calls(i, j-1)
print("  Lab 2: recursive edDistRecursive('Shakespeare','shake spear') makes", calls(11, 11), "calls;",
      "the memoised version stores at most", 11 * 11, "results (plus base cases); bottom-up table is 12 x 12 =", 12 * 12, "cells")

# ======================================================================
# PAST PAPERS: class test 1 (3 Oct 2025) and final exam (20 May 2026)
# ======================================================================
print("\n=== CLASS TEST 1, 3 Oct 2025 (AI_test1_25.26.pdf) ===")
TST = {"A": [("B", 2), ("C", 3), ("D", 4)], "B": [("E", 2), ("F", 3)], "C": [("J", 7)], "D": [("H", 4)],
       "E": [], "F": [("D", 2)], "G": [], "H": [("G", 3)], "J": [("G", 4)]}
o, p, c = gs(TST, "A", "G", "bfs"); print("  Q1b(i) BFS (goal test on pop): expanded", " ".join(o), "| path", "-".join(p), "| cost", c)
# goal test on generation: stop as soon as G is generated
fr = deque([("A", ["A"])]); seen = {"A"}; exp = []
while fr:
    n, pth = fr.popleft(); exp.append(n); hit = None
    for ch, _ in TST[n]:
        if ch in seen: continue
        seen.add(ch); fr.append((ch, pth + [ch]))
        if ch == "G": hit = pth + [ch]; break
    if hit: break
print("  Q1b(i) BFS (goal test on generation): expanded", " ".join(exp), "| path", "-".join(hit))
HT = {"A": 7, "B": 5, "C": 9, "D": 6, "E": 3, "F": 5, "G": 0, "H": 3, "J": 4}
print("  Q1b(ii) A*:", best_first(TST, HT, "A", "G", "astar"))
tct = {n: (ucs(TST, n, "G") or [float("inf")])[0] for n in TST}   # E cannot reach G
print("  h admissible?", all(HT[n] <= tct[n] for n in HT), "| true costs", tct,
      "| consistent?", all(HT[n] <= w + HT[m] for n in TST for m, w in TST[n]))
print("  UCS check:", ucs(TST, "A", "G")[:2])
cards = {"L": [[1, 3], [2, 6]], "R": [[4, 8], [7, 5]]}
chance = {k: [F(sum(s), len(s)) for s in v] for k, v in cards.items()}
mins = {k: min(v) for k, v in chance.items()}
print("  Q1c expectiminimax: chance", {k: [float(x) for x in v] for k, v in chance.items()},
      "| MIN", {k: float(v) for k, v in mins.items()}, "| root", float(max(mins.values())), "choose", max(mins, key=mins.get))
proof("Q2(ii) some student loves Star Wars (S1 = Skolem constant from statement 3)",
      {1: [(0, ("Student", "x")), (1, ("Loves", "x", "StarTrek")), (1, ("Loves", "x", "StarWars"))],
       2: [(1, ("Student", "S1"))], 3: [(0, ("Loves", "S1", "StarTrek"))],
       4: [(0, ("Student", "y")), (0, ("Loves", "y", "StarWars"))]},
      [(5, 4, 1, 0), (6, 5, 2, 0), (7, 6, 3, 0)])
# finite-model check of the FOL KB: domain {s1, s2} students + the three movies
mov = ["ST", "SW", "MX"]; ok = True; nm = 0
for stud in [("a",), ("a", "b")]:
    for bits in _prod([0, 1], repeat=3 * len(stud)):
        L_ = {(s, m): bits[i * 3 + j] for i, s in enumerate(stud) for j, m in enumerate(mov)}
        kb = all(L_[(s, "ST")] or L_[(s, "SW")] for s in stud) and any(not L_[(s, "ST")] for s in stud) \
             and all((not L_[(s, "ST")]) or L_[(s, "MX")] for s in stud) and all(any(L_[(s, m)] for m in mov) for s in stud)
        if kb:
            nm += 1; ok &= any(L_[(s, "SW")] for s in stud)
print("  Q2 finite-model check (1-2 students):", nm, "models, alpha true in all?", ok)

print("\n=== FINAL EXAM, 20 May 2026 (AI_25-26.pdf) ===")
# Q1(a) 8-puzzle A*, h = misplaced tiles; label nodes A, B, C ... in generation order, children left to right
# using the paper's own level-1 order (blank moves Left, Up, Right; Down last); no move straight back to the parent.
def pm(s):
    i = s.index("_"); r, c_ = divmod(i, 3); out = []
    for nme, dr, dc in [("L", 0, -1), ("U", -1, 0), ("R", 0, 1), ("D", 1, 0)]:
        rr, cc = r + dr, c_ + dc
        if 0 <= rr < 3 and 0 <= cc < 3:
            j = rr * 3 + cc; t = list(s); t[i], t[j] = t[j], t[i]; out.append((nme, "".join(t)))
    return out
P8S, P8G = "2831647_5", "1238_4765"
mp8 = lambda s: sum(1 for a, b in zip(s, P8G) if a != "_" and a != b)
labels = iter([chr(65 + i) for i in range(26)] + [f"Z{i}" for i in range(100)])
nxt = next(labels)
fr = [(mp8(P8S), nxt, 0, P8S, None, [])]; trace = []; kids_of = {}
while fr:
    fr.sort(key=lambda x: (x[0], x[1]))   # lowest f, ties to the earlier label
    f_, lab, gg, s, par, path = fr.pop(0)
    trace.append(f"{lab}(g{gg}+h{mp8(s)}={f_})")
    if s == P8G: break
    kids_of[lab] = []
    for m, t in pm(s):
        if t == par: continue
        l2 = next(labels); kids_of[lab].append(f"{l2}:{m}:{t[:3]}/{t[3:6]}/{t[6:]} f={gg + 1}+{mp8(t)}={gg + 1 + mp8(t)}")
        fr.append((gg + 1 + mp8(t), l2, gg + 1, t, s, path + [m]))
print("  Q1a A* expansion order:", " ".join(trace))
for k, v in kids_of.items(): print(f"    {k} ->", "; ".join(v))
print("  Q1a solution:", path, "cost", gg, "| tie-free? (frontier f-values at the end)", sorted(x[0] for x in fr))
qx = [[[4, 13], [[5, 10], 11], 16], [[[1, 8], 9, [6, 12]], 12], [[10, 8, [2, 5, 7]], [7, 4]]]
show_tut("  Q1b alpha-beta tree", qx)
print("   note: R.3 returns 10 under alpha-beta only as a bound (<= 10 <= alpha 11); its true minimax value is 7")
ex_kb = "(imp(r,c) or imp(b,c)) and imp(not (e and a), not imp(r,c)) and (not e) and (not c)"
print("  Q2b KB |= ¬b?", entails(ex_kb, "not b", "rcbea"), "| KB models:", models(ex_kb, "rcbea"))
print("  Q2b CNF equivalent?", not valid(f"({ex_kb}) == (((not r) or (not b) or c) and (e or r) and (e or not c) and (a or r) and (a or not c) and (not e) and (not c))", "rcbea"))
r_, c__, b_, e_, a_ = 1, 2, 3, 4, 5
pc = {1: [-r_, -b_, c__], 2: [e_, r_], 3: [e_, -c__], 4: [a_, r_], 5: [a_, -c__], 6: [-e_], 7: [-c__], 8: [b_]}
for n, i, j in [(9, 8, 1), (10, 9, 7), (11, 2, 6), (12, 10, 11)]: pc[n] = pres(pc[i], pc[j])[0]
names = {1: "r", 2: "c", 3: "b", 4: "e", 5: "a"}
print("  Q2b resolution:", "; ".join(f"{n}. {sh(pc[n])} (Res {i}&{j})" for n, i, j in [(9, 8, 1), (10, 9, 7), (11, 2, 6), (12, 10, 11)]))
flu = [("I", [], lambda: .75), ("C", ["I"], lambda i: .2 if i else .5), ("F", ["I"], lambda i: .7 if i else .25),
       ("A", ["C", "F"], lambda c, f: {(T, T): .3, (T, Fa): .25, (Fa, T): .1, (Fa, Fa): .35}[(c, f)])]
print("  Q2c (i) P(C) =", round(net_query(flu, {"C": T}), 4), "| (ii) P(I|C) =", round(net_query(flu, {"I": T}, {"C": T}), 4),
      "| (iii) P(F|C) =", round(net_query(flu, {"F": T}, {"C": T}), 5), "| (iv) P(I=0|C=1) =", round(net_query(flu, {"I": Fa}, {"C": T}), 4))
print("      exact fractions: P(C) = 11/40 =", F(11, 40), "; P(I|C) =", F(15, 100) / F(11, 40), "; P(¬I|C) =", F(125, 1000) / F(11, 40),
      "; P(F|C) =", (F(105, 1000) + F(3125, 100000)) / F(11, 40))
print("      enumeration P(¬I,C) =", round(sum(.25 * .5 * (.25 if f else .75) * (pa if a else 1 - pa)
      for f in (T, Fa) for a in (T, Fa) for pa in [{T: .3, Fa: .25}[f]]), 6),
      "| P(I,C) =", round(sum(.75 * .2 * (.7 if f else .3) * (pa if a else 1 - pa) for f in (T, Fa) for a in (T, Fa) for pa in [{T: .3, Fa: .25}[f]]), 6))
CARS = [("very high", "high", "medium", "high", "no"), ("very high", "medium", "small", "high", "yes"),
        ("high", "very high", "big", "high", "no"), ("high", "medium", "medium", "medium", "yes"),
        ("medium", "very high", "small", "low", "no"), ("medium", "very high", "big", "medium", "yes"),
        ("medium", "high", "medium", "medium", "no"), ("medium", "high", "medium", "high", "yes"),
        ("low", "very high", "big", "low", "no"), ("low", "very high", "big", "medium", "yes")]
TESTS = [("very high", "very high", "big", "medium"), ("low", "medium", "small", "high")]
nvals = [len({r[k] for r in CARS} | {t[k] for t in TESTS}) for k in range(4)]
for laplace in (0, 1):
    for t in TESTS:
        sc = {}; parts = {}
        for y in ("yes", "no"):
            rows = [r for r in CARS if r[4] == y]
            ps = [F(sum(r[k] == t[k] for r in rows) + laplace, len(rows) + laplace * nvals[k]) for k in range(4)]
            sc[y] = F(len(rows), len(CARS)) * ps[0] * ps[1] * ps[2] * ps[3]; parts[y] = [str(x) for x in ps]
        print(f"  Q3a NB{' (Laplace)' if laplace else ''} {t}: yes {parts['yes']} -> {float(sc['yes']):.5f} | no {parts['no']} -> {float(sc['no']):.5f}",
              "=>", max(sc, key=sc.get), f"| P(yes|x) = {float(sc['yes'] / (sc['yes'] + sc['no'])):.3f}")
ORD = {"low": 1, "medium": 2, "high": 3, "very high": 4, "small": 1, "big": 3}
for t in TESTS:
    ham = [(sum(a != b for a, b in zip(r[:4], t)), i + 1, r[4]) for i, r in enumerate(CARS)]
    eu = [(round(sqrt(sum((ORD[a] - ORD[b]) ** 2 for a, b in zip(r[:4], t))), 3), i + 1, r[4]) for i, r in enumerate(CARS)]
    mh = [(sum(abs(ORD[a] - ORD[b]) for a, b in zip(r[:4], t)), i + 1, r[4]) for i, r in enumerate(CARS)]
    near = lambda d: [x for x in sorted(d) if x[0] == min(d)[0]]
    print(f"  Q3b 1-NN {t}: Hamming nearest {near(ham)} | ordinal Euclidean {near(eu)} | ordinal Manhattan {near(mh)}")
    print("      Hamming distances by row:", [h for h, _, _ in ham])
def kmeans_l1(points, cents):
    it = 0
    while True:
        it += 1
        asg = [min(range(len(cents)), key=lambda k: (abs(p[0] - cents[k][0]) + abs(p[1] - cents[k][1]), k)) for p in points]
        dists = [[float(abs(p[0] - c[0]) + abs(p[1] - c[1])) for c in cents] for p in points]
        new = [tuple(F(sum(x), len(x)) for x in zip(*[p for p, a in zip(points, asg) if a == k])) for k in range(len(cents))]
        print(f"    iteration {it}: distances {dists} -> clusters", [[p for p, a in zip(points, asg) if a == k] for k in range(len(cents))],
              "-> new centres", [tuple(float(v) for v in c) for c in new])
        if new == [tuple(F(v) for v in c) for c in cents]: return it
        cents = new
print("  Q3c k-means (Manhattan, mean centres):")
kmeans_l1([(1, 1), (1, 2), (2, 1), (2, 2), (4, 4), (5, 5), (9, 9), (10, 9)], [(1, 1), (5, 5), (9, 9)])
TP, FP = 45, 90 - 45; TN = 395; FN = 410 - 395
assert TP + FN == 60 and TN + FP == 440 and TP + FP + TN + FN == 500
print(f"  Q4b TP={TP} FP={FP} TN={TN} FN={FN} | precision {TP / (TP + FP)} recall {TP / (TP + FN)}",
      f"| accuracy {(TP + TN) / 500} F1 {2 * TP / (2 * TP + FP + FN):.3f} specificity {TN / (TN + FP):.4f}")

# ======================================================================
# WEEK 2 REVISION NOTES (tools/notes/build_week02_pdf.py): extra numbers
# ======================================================================
print("\n=== WEEK 2 NOTES: state-space sizes and practice problems ===")
from math import factorial, comb, perm
g8 = "1238_4765"
dist = {g8: 0}; q = deque([g8])
while q:
    s_ = q.popleft()
    for _, t in puzzle_moves(s_, 3):
        if t not in dist: dist[t] = dist[s_] + 1; q.append(t)
print("  8-puzzle reachable from goal:", len(dist), "= 9!/2?", len(dist) == factorial(9) // 2,
      "| max optimal solution length", max(dist.values()), "| mean", round(sum(dist.values()) / len(dist), 2),
      "| lecture start 2831647_5 is", dist["2831647_5"], "moves from goal")
print("  average branching factor of the blank (4 centre, 3 edge x4, 2 corner x4):", F(4 + 3 * 4 + 2 * 4, 9), "=", round((4 + 12 + 8) / 9, 2))
print("  15-puzzle 16!/2 =", factorial(16) // 2, "| 24-puzzle 25!/2 =", f"{factorial(25) // 2:.3e}",
      "| Rubik's cube 8!*3^7*12!*2^11/2 =", factorial(8) * 3 ** 7 * factorial(12) * 2 ** 11 // 2)
def nq_partial(n):   # non-attacking placements in the first k columns, k = 0..n
    counts = [0] * (n + 1)
    def rec(rows):
        counts[len(rows)] += 1
        if len(rows) == n: return
        c_ = len(rows)
        for r in range(n):
            if all(r != rr and abs(r - rr) != c_ - cc for cc, rr in enumerate(rows)): rec(rows + [r])
    rec([]); return counts
cnt = nq_partial(8)
print("  8-queens: naive incremental sequences 64*63*...*57 =", perm(64, 8), "| any 8 squares C(64,8) =", comb(64, 8),
      "| one per column 8^8 =", 8 ** 8, "| improved incremental states", sum(cnt), cnt, "| solutions", cnt[8])
sol = [1, 5, 8, 6, 3, 7, 2, 4]   # row of the queen in columns a..h (1 = bottom)
print("  notes' example board", sol, "is a solution?",
      all(sol[i] != sol[j] and abs(sol[i] - sol[j]) != j - i for i in range(8) for j in range(i + 1, 8)))
# 3 L / 5 L jugs: least water (Dijkstra) and fewest actions (BFS); reachable states
def jug35(s_):
    x, y = s_; out = [("fill3", (3, y), 3 - x), ("fill5", (x, 5), 5 - y), ("empty3", (0, y), 0), ("empty5", (x, 0), 0)]
    t = min(x, 5 - y); out.append(("pour3->5", (x - t, y + t), 0))
    t = min(y, 3 - x); out.append(("pour5->3", (x + t, y - t), 0))
    return [o for o in out if o[1] != s_]
best_ = {(0, 0): 0}; pq = [(0, (0, 0), [])]; res = None
while pq:
    c_, s_, pth = heapq.heappop(pq)
    if s_ in [(2, 0), (0, 2)]: res = (c_, pth); break
    for nm, t, w in jug35(s_):
        if c_ + w < best_.get(t, 99): best_[t] = c_ + w; heapq.heappush(pq, (c_ + w, t, pth + [(nm, t)]))
seen_ = {(0, 0)}; q = deque([((0, 0), [])]); fewest = None
while q:
    s_, pth = q.popleft()
    if s_ in [(2, 0), (0, 2)]: fewest = pth; break
    for nm, t, _ in jug35(s_):
        if t not in seen_: seen_.add(t); q.append((t, pth + [(nm, t)]))
reach = {(0, 0)}; q = deque([(0, 0)])
while q:
    s_ = q.popleft()
    for _, t, _ in jug35(s_):
        if t not in reach: reach.add(t); q.append(t)
print("  3/5 jugs: least water", res, "| fewest actions", len(fewest), fewest, "| reachable states", len(reach), "of 24")
# the 'fill the 3 L jug first' route, for comparison of water drawn
route = [("fill3", (3, 0)), ("pour3->5", (0, 3)), ("fill3", (3, 3)), ("pour3->5", (1, 5)), ("empty5", (1, 0)), ("pour3->5", (0, 1)),
         ("fill3", (3, 1)), ("pour3->5", (0, 4)), ("fill3", (3, 4)), ("pour3->5", (2, 5)), ("empty5", (2, 0))]
s_ = (0, 0); water = 0
for nm, t in route:
    m = {a: (b, w) for a, b, w in jug35(s_)}; assert m[nm][0] == t, (nm, s_, t); water += m[nm][1]; s_ = t
print("  3/5 jugs, 'always fill the 3 L jug' route:", len(route), "actions, water drawn", water)
# Tower of Hanoi, 3 discs: states = peg of each disc
han = {(0, 0, 0): 0}; q = deque([(0, 0, 0)])
while q:
    s_ = q.popleft()
    for frm in range(3):
        for to in range(3):
            if frm == to: continue
            top = [d for d in range(3) if s_[d] == frm]
            if not top: continue
            d = min(top)
            if any(s_[e] == to and e < d for e in range(3)): continue
            t = tuple(to if i == d else p_ for i, p_ in enumerate(s_))
            if t not in han: han[t] = han[s_] + 1; q.append(t)
print("  Tower of Hanoi (3 discs): states", len(han), "| moves to (2,2,2):", han[(2, 2, 2)])
# farmer, wolf, goat, cabbage: state = side (0 left, 1 right) of (F, W, G, C)
def safe(s_):
    f_, w_, g_, c_ = s_
    return not (w_ == g_ != f_) and not (g_ == c_ != f_)
legal = [s_ for s_ in _prod([0, 1], repeat=4) if safe(s_)]
fd = {(0, 0, 0, 0): 0}; q = deque([(0, 0, 0, 0)])
while q:
    s_ = q.popleft()
    for item in (None, 1, 2, 3):
        if item is not None and s_[item] != s_[0]: continue
        t = list(s_); t[0] = 1 - t[0]
        if item is not None: t[item] = 1 - t[item]
        t = tuple(t)
        if safe(t) and t not in fd: fd[t] = fd[s_] + 1; q.append(t)
print("  farmer-wolf-goat-cabbage: legal states", len(legal), "of 16 | reachable", len(fd), "| crossings to (1,1,1,1):", fd[(1, 1, 1, 1)])
inv = lambda s_: sum(1 for i in range(8) for j in range(i + 1, 8) if s_[i] > s_[j])
print("  8-puzzle inversion parity: lecture start", inv("28316475"), "| goal", inv("12384765"), "| same parity, so solvable",
      "| vacuum world (2 squares): 2 positions x 2^2 dirt =", 2 * 2 ** 2, "states")

# ======================================================================
print("\n=== WEEK 3 NOTES: uninformed-search facts and the practice graph ===")
# ======================================================================
# exponential growth (AIMA-style table): b = 10, 1 million nodes per second, 1 KB per node
for d_ in (2, 4, 6, 8, 10, 12, 14, 16):
    n_ = sum(10 ** i for i in range(d_ + 1)); sec = n_ / 1e6
    print(f"  b=10 depth {d_:2d}: nodes {n_:.3g} | time {sec:.3g} s = {sec/3600:.3g} h = {sec/86400:.3g} days = {sec/3.156e7:.3g} years | memory {n_*1e3:.3g} bytes")
b_, d_ = 10, 5
n_ids = sum((d_ - i + 1) * b_ ** i for i in range(1, d_ + 1)); n_bfs = sum(b_ ** i for i in range(1, d_ + 1))
print("  IDS vs BFS nodes generated (b=10, d=5):", n_ids, "vs", n_bfs, "| ratio", round(n_ids / n_bfs, 3))
print("  bidirectional (b=10, d=6): 2 x b^(d/2) =", 2 * 10 ** 3, "vs b^d =", 10 ** 6)
# the class UCS example: goal test on generation returns the wrong answer
cls = {"S": [("A", 1), ("B", 5), ("C", 15)], "A": [("G", 10)], "B": [("G", 5)], "C": [("G", 5)], "G": []}
print("  class UCS example, goal test on pop:", ucs(cls, "S", "G")[:2], "| goal test on generation would stop at S-A-G cost", 1 + 10)
# the notes' Python search function must agree with gs() on every lecture graph
def nsearch(graph, start, goal, kind):
    frontier = [(0, start, [start])]; explored = []
    while frontier:
        if kind == "bfs": entry = frontier.pop(0)
        elif kind == "dfs": entry = frontier.pop()
        else: entry = min(frontier); frontier.remove(entry)
        g_, node, path = entry
        if node == goal: return path, g_
        explored.append(node)
        kids = graph[node] if kind != "dfs" else graph[node][::-1]
        for child, cost in kids:
            if child in explored: continue
            old = [e for e in frontier if e[1] == child]
            if old:
                if kind != "ucs" or old[0][0] <= g_ + cost: continue
                frontier.remove(old[0])
            frontier.append((g_ + cost, child, path + [child]))
for nm, gr, s_, t_ in [("Tutorial 1a", T1a, "A", "L"), ("Q4.10", T1, "S", "G"), ("class test", TST, "A", "G"), ("UCS exercise", ucs_ex, "S", "G")]:
    gr = {k: v for k, v in gr.items()}; [gr.setdefault(c, []) for v in list(gr.values()) for c, _ in v]
    res = {k: nsearch(gr, s_, t_, k) for k in ("bfs", "dfs", "ucs")}
    ref = {k: gs(gr, s_, t_, k) for k in ("bfs", "dfs", "ucs")}
    ok = all(res[k][0] == ref[k][1] and res[k][1] == ref[k][2] for k in res)
    print(f"  notes' search() on {nm}: " + " | ".join(f"{k.upper()} {'-'.join(res[k][0])} ({res[k][1]})" for k in res), "| matches gs():", ok)
# practice graph for the notes
PG = {"S": [("A", 1), ("B", 4)], "A": [("B", 2), ("C", 5)], "B": [("C", 1), ("D", 6)], "C": [("D", 2), ("G", 7)], "D": [("G", 1)], "G": []}
for k in ("bfs", "dfs", "ucs"):
    o, p, c = gs(PG, "S", "G", k); print(f"  practice graph {k.upper()}: expanded {' '.join(o)} | path {'-'.join(p)} cost {c}")
PGu = {n: [c for c, _ in v] for n, v in PG.items()}
def dls_g(n, lim, out):
    out.append(n)
    if n == "G": return True
    return lim > 0 and any(dls_g(c, lim - 1, out) for c in PGu[n])
for lim in range(5):
    out = []; f_ = dls_g("S", lim, out); print(f"  practice graph IDS limit {lim}: {' '.join(out)}{'  <- goal' if f_ else ''}")
    if f_: break

# ======================================================================
print("\n=== WEEK 4 NOTES: informed-search facts, beam, consistency, Dijkstra, TSP, heuristics ===")
# ======================================================================
import itertools, random
ROM = undirected([("Arad", "Zerind", 75), ("Arad", "Sibiu", 140), ("Arad", "Timisoara", 118), ("Zerind", "Oradea", 71), ("Oradea", "Sibiu", 151),
                  ("Timisoara", "Lugoj", 111), ("Lugoj", "Mehadia", 70), ("Mehadia", "Drobeta", 75), ("Drobeta", "Craiova", 120),
                  ("Craiova", "Rimnicu Vilcea", 146), ("Craiova", "Pitesti", 138), ("Sibiu", "Fagaras", 99), ("Sibiu", "Rimnicu Vilcea", 80),
                  ("Rimnicu Vilcea", "Pitesti", 97), ("Fagaras", "Bucharest", 211), ("Pitesti", "Bucharest", 101), ("Bucharest", "Giurgiu", 90),
                  ("Bucharest", "Urziceni", 85), ("Urziceni", "Hirsova", 98), ("Hirsova", "Eforie", 86), ("Urziceni", "Vaslui", 142),
                  ("Vaslui", "Iasi", 92), ("Iasi", "Neamt", 87)])
SLD = {"Arad": 366, "Bucharest": 0, "Craiova": 160, "Drobeta": 242, "Eforie": 161, "Fagaras": 176, "Giurgiu": 77, "Hirsova": 151,
       "Iasi": 226, "Lugoj": 244, "Mehadia": 241, "Neamt": 234, "Oradea": 380, "Pitesti": 100, "Rimnicu Vilcea": 193, "Sibiu": 253,
       "Timisoara": 329, "Urziceni": 80, "Vaslui": 199, "Zerind": 374}
CLX = undirected([("a","b",100),("a","f",120),("b","c",80),("b","d",90),("b","e",70),("c","i",145),
                  ("d","h",80),("e","h",80),("f","g",50),("g","i",250),("h","i",60)])
VX = {"a":300,"b":195,"c":120,"d":123,"e":125,"f":260,"g":235,"h":55,"i":0}
print("  Romania A*:", best_first(ROM, SLD, "Arad", "Bucharest", "astar"))
print("  Romania greedy:", best_first(ROM, SLD, "Arad", "Bucharest", "greedy"))
tcr = true_cost(ROM, "Bucharest"); print("  SLD admissible?", all(SLD[n] <= tcr[n] for n in SLD), "| consistent?", all(SLD[a] <= w + SLD[b] for a in ROM for b, w in ROM[a]))
def consistent(g, h): return all(h[a] <= w + h[b] for a in g for b, w in g.get(a, []))
def violations(g, h): return [f"{a}->{b}: h({a})={h[a]} > {w}+{h[b]}" for a in g for b, w in g.get(a, []) if h[a] > w + h[b]]
print("  consistent? class exercise v:", consistent(CLX, VX), "| A* exercise h:", consistent(ax, hx),
      "| Q4.10 h:", consistent(T1, T1h), "| class test h:", consistent(TST, {"A": 7, "B": 5, "C": 9, "D": 6, "E": 3, "F": 5, "G": 0, "H": 3, "J": 4}))
print("    class exercise violations:", violations(CLX, VX), "| Q4.10 violations:", violations(T1, T1h))
# beam search: keep the k best (lowest h) of all successors at each level; no revisits on the current path set
def beam(g, h, s, goal, k):
    level = [(h[s], s, [s])]; seen = {s}; levels = []
    while level:
        levels.append([n for _, n, _ in level])
        for _, n, p in level:
            if n == goal: return p, levels
        cand = sorted({(h[c], c, tuple(p + [c])) for _, n, p in level for c, _ in g.get(n, []) if c not in seen})
        level = [(f_, c, list(p)) for f_, c, p in cand[:k]]; seen |= {c for _, c, _ in level}
    return None, levels
HTB = {"A": 7, "B": 5, "C": 9, "D": 6, "E": 3, "F": 5, "G": 0, "H": 3, "J": 4}
for k_ in (1, 2):
    p_, lv = beam(TST, HTB, "A", "G", k_); print(f"  beam k={k_} on the class-test graph: levels {lv} | path {p_}",
                                               "cost", sum(dict(TST[a])[b] for a, b in zip(p_, p_[1:])) if p_ else "-")
p_, lv = beam(CLX, VX, "a", "i", 2); print("  beam k=2 on the class exercise:", lv, p_, sum(dict(CLX[a])[b] for a, b in zip(p_, p_[1:])))
# Dijkstra (single-source shortest paths) from a on the class-exercise graph
dist = {"a": 0}; fin = []; pq = [(0, "a")]; par = {"a": None}
while pq:
    d0, n = heapq.heappop(pq)
    if n in [x for x, _ in fin]: continue
    fin.append((n, d0))
    for c, w in CLX[n]:
        if d0 + w < dist.get(c, 1e18): dist[c] = d0 + w; par[c] = n; heapq.heappush(pq, (d0 + w, c))
print("  Dijkstra from a (finalisation order):", fin, "| parents", par)
# nearest-neighbour TSP vs optimal
TSPD = {("A", "B"): 2, ("A", "C"): 9, ("A", "D"): 10, ("A", "E"): 7, ("B", "C"): 6, ("B", "D"): 4, ("B", "E"): 3, ("C", "D"): 8, ("C", "E"): 5, ("D", "E"): 6}
td = lambda a, b: TSPD.get((a, b)) or TSPD.get((b, a))
tour = ["A"]
while len(tour) < 5: tour.append(min((c for c in "ABCDE" if c not in tour), key=lambda c: (td(tour[-1], c), c)))
tour.append("A"); tl = sum(td(a, b) for a, b in zip(tour, tour[1:]))
opt = min((("A",) + p + ("A",) for p in itertools.permutations("BCDE")), key=lambda t: sum(td(a, b) for a, b in zip(t, t[1:])))
print("  TSP nearest neighbour from A:", "-".join(tour), tl, "| optimal:", "-".join(opt), sum(td(a, b) for a, b in zip(opt, opt[1:])),
      "| tours checked:", len(list(itertools.permutations("BCDE"))))
# 8-puzzle heuristics: misplaced (h1) vs Manhattan (h2), dominance, and nodes expanded by depth
GP = "1238_4765"; gpos = {t: divmod(i, 3) for i, t in enumerate(GP)}
h1 = lambda s: sum(1 for a, b in zip(s, GP) if a != "_" and a != b)
h2 = lambda s: sum(abs(divmod(i, 3)[0] - gpos[t][0]) + abs(divmod(i, 3)[1] - gpos[t][1]) for i, t in enumerate(s) if t != "_")
print("  lecture start 283/164/7_5: h1 =", h1("2831647_5"), "h2 =", h2("2831647_5"), "| true cost 5")
layer = {GP: 0}; q = deque([GP])
while q:
    s_ = q.popleft()
    for _, t in puzzle_moves(s_, 3):
        if t not in layer: layer[t] = layer[s_] + 1; q.append(t)
print("  h1 <= h2 <= h* on all", len(layer), "reachable states:", all(h1(s_) <= h2(s_) <= layer[s_] for s_ in layer))
def astar8(s, h):
    fr = [(h(s), 0, s)]; best = {s: 0}; exp = 0
    while fr:
        f_, g_, n = heapq.heappop(fr)
        if g_ > best[n]: continue
        if n == GP: return exp
        exp += 1
        for _, t in puzzle_moves(n, 3):
            if g_ + 1 < best.get(t, 1e9): best[t] = g_ + 1; heapq.heappush(fr, (g_ + 1 + h(t), g_ + 1, t))
def bstar(N, d):
    lo, hi = 1.0, 10.0
    for _ in range(60):
        m = (lo + hi) / 2
        if sum(m ** i for i in range(d + 1)) < N + 1: lo = m
        else: hi = m
    return lo
rng = random.Random(4)
for dep in (4, 8, 12, 16, 20):
    pool = sorted(s_ for s_, k in layer.items() if k == dep); smp = rng.sample(pool, min(40, len(pool)))
    res = {nm: sum(astar8(s_, h) for s_ in smp) / len(smp) for nm, h in (("UCS", lambda s: 0), ("h1", h1), ("h2", h2))}
    print(f"  depth {dep:2d}: mean nodes expanded UCS {res['UCS']:.0f}, A*h1 {res['h1']:.0f}, A*h2 {res['h2']:.0f}"
          f" | b*: {bstar(res['UCS'], dep):.2f} {bstar(res['h1'], dep):.2f} {bstar(res['h2'], dep):.2f}")
# hill climbing (steepest descent on attacking pairs) for 8-queens, one queen per column
def attacks(b): return sum(1 for i in range(8) for j in range(i + 1, 8) if b[i] == b[j] or abs(b[i] - b[j]) == j - i)
rng = random.Random(8); ok = 0; steps_ok = []; steps_stuck = []
for _ in range(1000):
    b = [rng.randrange(8) for _ in range(8)]; st_ = 0
    while True:
        cur = attacks(b)
        best_v, best_b = cur, None
        for c in range(8):
            for r in range(8):
                if r == b[c]: continue
                nb = b[:]; nb[c] = r; a_ = attacks(nb)
                if a_ < best_v: best_v, best_b = a_, nb
        if best_b is None: break
        b = best_b; st_ += 1
    if attacks(b) == 0: ok += 1; steps_ok.append(st_)
    else: steps_stuck.append(st_)
print(f"  8-queens steepest-descent hill climbing, 1000 random starts: solved {ok/10:.1f}% | mean steps when solved {sum(steps_ok)/len(steps_ok):.1f}, when stuck {sum(steps_stuck)/len(steps_stuck):.1f}")

print("\n=== WEEK 5 NOTES: cut-off evaluation, ordering, chance, practice trees ===")
def w5_mm(t, mx):
    if not isinstance(t, list): return t
    v = [w5_mm(c, not mx) for c in t]; return max(v) if mx else min(v)
def w5_ab(t, mx, a=float("-inf"), b=float("inf"), rd=None):
    if not isinstance(t, list): rd.append(t); return t
    v = float("-inf") if mx else float("inf")
    for c in t:
        x = w5_ab(c, not mx, a, b, rd)
        if mx:
            v = max(v, x)
            if v >= b: break
            a = max(a, v)
        else:
            v = min(v, x)
            if v <= a: break
            b = min(b, v)
    return v
def w5_order(t, mx, best):
    if not isinstance(t, list): return t
    kids = [w5_order(c, not mx, best) for c in t]
    kids.sort(key=lambda c: w5_mm(c, not mx), reverse=(mx == best)); return kids
W5L = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
def w5_eval(b): return sum(all(b[i] != "O" for i in L) for L in W5L) - sum(all(b[i] != "X" for i in L) for L in W5L)
w5_put = lambda b, i, p: b[:i] + p + b[i+1:]
E0 = "." * 9
print("  open-lines Eval after X's first move (centre, corner, edge):", [w5_eval(w5_put(E0, i, "X")) for i in (4, 0, 1)])
two = {i: min(w5_eval(w5_put(w5_put(E0, i, "X"), j, "O")) for j in range(9) if j != i) for i in range(9)}
print("  2-ply backed-up values by X's first move (0..8):", [two[i] for i in range(9)], "-> best: centre", two[4])
print("  position XO./OX./... Eval =", w5_eval("XO.OX...."), "| X wins next move at square 8:",
      all(("XO.OX...X")[i] == "X" for i in (0, 4, 8)))
import math as _m
print("  best-case alpha-beta leaves b^ceil(d/2)+b^floor(d/2)-1 vs b^d:",
      [(b_, d_, b_**d_, b_**_m.ceil(d_/2) + b_**(d_//2) - 1) for b_, d_ in [(2,4),(3,4),(10,4),(35,4),(35,6)]])
print("  chess tree 35^100 ~ 10^%.0f" % (100 * _m.log10(35)))
print("  expectimax scale: A=(0,10 @1/2) vs B=4:", 0.5*0+0.5*10, 4, "| sqrt:", round(0.5*_m.sqrt(10), 2), _m.sqrt(4))
print("  backgammon rolls: 6 doubles @1/36 + 15 others @1/18 =", F(6,36) + 15*F(1,18))
win4 = 6*4 + 7*3 + 2*(3*4)
print("  Connect-4 windows of 4 (rows 24 + columns 21 + diagonals 24):", win4)
def w5_games(b, p):
    w = next((b[L[0]] for L in W5L if b[L[0]] != "." and b[L[0]] == b[L[1]] == b[L[2]]), None)
    if w or "." not in b: return 1
    return sum(w5_games(w5_put(b, i, p), "O" if p == "X" else "X") for i in range(9) if b[i] == ".")
print("  tic-tac-toe complete games:", w5_games(E0, "X"))
pr1 = [[[5,2,7],[3,9]],[[6,1],[8,4,2]],[[2,3],[9,7]]]
for nm, t in [("as given", pr1), ("best order", w5_order(pr1, True, True)), ("worst order", w5_order(pr1, True, False))]:
    rd = []; print(f"  practice P1-P3 ({nm}): minimax", w5_mm(t, True), "| alpha-beta", w5_ab(t, True, rd=rd), "| leaves read", len(rd), "of 14")
L_ = F(1,2)*min(3,7) + F(1,2)*min(5,9); R_ = F(4,5)*min(6,8) + F(1,5)*min(0,10)
print("  practice P4 expectiminimax: Left", L_, "Right", R_, "-> MAX picks", "Right" if R_ > L_ else "Left",
      "| treating chance as MIN: Left", min(3,5), "Right", min(6,0))
print("  practice P5: gamble 1/4 x + 3/4*4 > 6 when x >", (6 - F(3,4)*4) / F(1,4))

print("\n=== WEEK 6 NOTES: metric checks, DP call counts, path-finding DP, practice ===")
from functools import lru_cache as _lru
def w6_cos(a, b): return sum(x*y for x, y in zip(a, b)) / sqrt(sum(x*x for x in a)) / sqrt(sum(x*x for x in b))
_a, _b, _c = (1, 0), (1, 1), (0, 1)
print("  1 - cos triangle check: d(a,c) =", round(1 - w6_cos(_a, _c), 4), "| d(a,b) + d(b,c) =", round(2 - w6_cos(_a, _b) - w6_cos(_b, _c), 4),
      "-> M4 fails | angles:", round(degrees(acos(w6_cos(_a, _c)))), "=", round(degrees(acos(w6_cos(_a, _b)))), "+", round(degrees(acos(w6_cos(_b, _c)))))
print("  Dice(A,B) tutorial sets =", Fr(2 * len(A & B), len(A) + len(B)), "| Hamming karolin/kathrin =", sum(x != y for x, y in zip("karolin", "kathrin")))
@_lru(None)
def _calls(i, j): return 1 if i == 0 or j == 0 else 1 + _calls(i-1, j-1) + _calls(i-1, j) + _calls(i, j-1)
print("  plain-recursion calls for n x n letters (lab's edDistRecursive):", [(n, _calls(n, n), (n + 1) ** 2) for n in (2, 4, 6, 8, 10, 11, 12)])
_BG = {"S": [("A", 1), ("B", 4)], "A": [("B", 2), ("G", 6)], "B": [("G", 1)], "G": []}
_V = {s: (0 if s == "G" else float("inf")) for s in _BG}; _hist = [dict(_V)]
while True:
    _N = {s: (0 if s == "G" else min((c + _V[t] for t, c in _BG[s]), default=float("inf"))) for s in _BG}
    if _N == _V: break
    _V = _N; _hist.append(dict(_V))
print("  Bellman-Ford / value-iteration sweeps (S, A, B, G):", [tuple(h[s] for s in "SABG") for h in _hist])
def _grid(G):
    n = len(G); M = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            prev = [M[i-1][j]] * (i > 0) + [M[i][j-1]] * (j > 0)
            M[i][j] = G[i][j] + (min(prev) if prev else 0)
    return M
print("  grid DP (lecture-style example):", _grid([[1, 3, 1, 2], [1, 5, 1, 3], [4, 2, 1, 1], [2, 1, 4, 1]]), "| practice P6:", _grid([[2, 1, 3], [4, 1, 1], [1, 5, 2]]))
_p, _q = (1, -2, 3), (4, 2, -1); print("  practice P1 L1, L2, Linf:", lp(_p, _q))
_sh = lambda w: {w[i:i+2] for i in range(len(w) - 1)}
print("  practice P2 night/nacht bigrams: Jaccard", Fr(len(_sh("night") & _sh("nacht")), len(_sh("night") | _sh("nacht"))),
      "Dice", Fr(2 * len(_sh("night") & _sh("nacht")), 8), "| P3 cos((3,4),(4,3)) =", w6_cos((3, 4), (4, 3)))
print("  practice P4 kitten->sitting sub1", edit("kitten", "sitting", 1)[-1][-1], "sub2", edit("kitten", "sitting", 2)[-1][-1],
      "| P5 SUNDAY->SATURDAY indel", edit("SUNDAY", "SATURDAY", allow_sub=False)[-1][-1], "LCS", lcs("SUNDAY", "SATURDAY"),
      "lev1", edit("SUNDAY", "SATURDAY", 1)[-1][-1])

print("\n=== WEEK 7 NOTES (propositional and first-order representation) ===")
from itertools import product as _prod, combinations as _comb
def _envs(at): return [dict(zip(at, v)) for v in _prod((True, False), repeat=len(at))]
def _imp(a, b): return (not a) or b
def _nmod(f, at): return sum(1 for e in _envs(at) if f(e))
def _eqv(f, g, at): return all(f(e) == g(e) for e in _envs(at))
def _diff(f, g, at): return next((e for e in _envs(at) if f(e) != g(e)), None)
_W7 = ["B11", "B21", "P11", "P12", "P21", "P22", "P31"]
_full = lambda e: (not e["P11"]) and e["B11"] == (e["P12"] or e["P21"]) and e["B21"] == (e["P11"] or e["P22"] or e["P31"]) and not e["B11"] and e["B21"]
print("  (p and q) or r models:", _nmod(lambda e: (e["p"] and e["q"]) or e["r"], "pqr"), "of 8 | full AIMA Wumpus KB (R1-R5) models:", _nmod(_full, _W7), "of", 2 ** 7,
      "| entails not P12:", all(not e["P12"] for e in _envs(_W7) if _full(e)), "| entails not P22:", all(not e["P22"] for e in _envs(_W7) if _full(e)))
print("  B11 <=> (P12 or P21) CNF equivalent:", _eqv(lambda e: e["B"] == (e["P"] or e["Q"]),
      lambda e: ((not e["B"]) or e["P"] or e["Q"]) and ((not e["P"]) or e["B"]) and ((not e["Q"]) or e["B"]), "BPQ"))
print("  Orion slips (first differing row): only-if vs converse", _diff(lambda e: _imp(e["P"], e["Q"]), lambda e: _imp(e["Q"], e["P"]), "PQ"),
      "| unless vs Q=>notP", _diff(lambda e: e["P"] or e["Q"], lambda e: _imp(e["Q"], not e["P"]), "PQ"),
      "| neither vs notP or notQ", _diff(lambda e: not e["P"] and not e["Q"], lambda e: not e["P"] or not e["Q"], "PQ"))
_p2 = [lambda e: _imp(_imp(e["P"], e["Q"]) and _imp(e["Q"], e["R"]), _imp(e["P"], e["R"])), lambda e: _imp(e["P"] or e["Q"], e["P"]),
       lambda e: (e["P"] or e["Q"]) and not e["P"] and not e["Q"]]
print("  practice P1 (A or B) and not C over ABCD:", _nmod(lambda e: (e["A"] or e["B"]) and not e["C"], "ABCD"),
      "| P2 model counts over PQR (8 = valid, 0 = unsat):", [_nmod(f, "PQR") for f in _p2],
      "| P3 CNF ok:", _eqv(lambda e: _imp(e["P"] or e["Q"], e["R"]), lambda e: ((not e["P"]) or e["R"]) and ((not e["Q"]) or e["R"]), "PQR"),
      "slip row:", _diff(lambda e: _imp(e["P"] or e["Q"], e["R"]), lambda e: (not e["P"]) or (not e["Q"]) or e["R"], "PQR"))
_kb4 = lambda e: (e["P12"] or e["P21"]) and not (e["P22"] or e["P31"])
_W4 = ["P12", "P21", "P22", "P31"]
print("  practice P4 Wumpus variant models:", _nmod(_kb4, _W4), "-> with not P21:", _nmod(lambda e: _kb4(e) and not e["P21"], _W4),
      "| entails P12 then:", all(e["P12"] for e in _envs(_W4) if _kb4(e) and not e["P21"]))
# finite-model FOL checks
def _A(D, f): return all(f(x) for x in D)
def _E(D, f): return any(f(x) for x in D)
_D = ["a", "b", "c"]; _pairs = [(x, y) for x in _D for y in _D]
_rels = [{p for i, p in enumerate(_pairs) if m >> i & 1} for m in range(512)]
_ord = [lambda L: _A(_D, lambda x: _E(_D, lambda y: (x, y) in L)), lambda L: _E(_D, lambda y: _A(_D, lambda x: (x, y) in L)),
        lambda L: _A(_D, lambda x: _E(_D, lambda y: (y, x) in L)), lambda L: _E(_D, lambda y: _A(_D, lambda x: (y, x) in L))]
_cyc, _star = {("a", "b"), ("b", "c"), ("c", "a")}, {("a", "c"), ("b", "c"), ("c", "c")}
print("  quantifier orders on cycle / star:", [(f(_cyc), f(_star)) for f in _ord],
      "| pairwise non-equivalent:", all(any(f(L) != g(L) for L in _rels) for f, g in _comb(_ord, 2)),
      "| ExistsY-ForallX entails ForallX-ExistsY on all 512:", all(_ord[0](L) for L in _rels if _ord[1](L)))
_subs = [set(c) for r in range(4) for c in _comb(_D, r)]
_cnt = _ok = 0; _same = True
for _wz in _subs:
    for _gb in _subs:
        for L in _rels:
            _cnt += 1
            r1 = not _E(_D, lambda x: x in _wz and _A(_D, lambda y: _imp(y in _gb, (x, y) in L)))
            r2 = _A(_D, lambda x: _imp(x in _wz, _E(_D, lambda y: y in _gb and (x, y) not in L)))
            _ok += r1 == r2
            if r1 != _A(_D, lambda x: _imp(x in _wz, _A(_D, lambda y: _imp(y in _gb, (x, y) not in L)))): _same = False
print("  practice P5 two forms agree on", _ok, "of", _cnt, "models | same as 'trusts no goblin':", _same)
_pr = lambda n: n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))
print("  exercise 4 (Goldbach) holds for every even 4..100:", all(any(_pr(y) and _pr(x - y) for y in range(2, x)) for x in range(4, 101, 2)))
# the five exercises: right vs slip on the small models used in the notes
_st, _kn = {"ann"}, {"ann"}; _Dm = ["ann", "rock"]
print("  ex1 right/slip:", _A(_Dm, lambda x: _imp(x in _st, x in _kn)), _A(_Dm, lambda x: x in _st and x in _kn),
      "| ex2 right/slip (Ann knows nothing):", _E(_Dm, lambda x: x in _st and False), _E(_Dm, lambda x: _imp(x in _st, False)))
_Dc = ["ann", "bob", "ai", "db"]; _tk = {("ann", "ai"), ("bob", "db")}
print("  ex3 right/slip:", _E(_Dc, lambda y: y in ("ai", "db") and _A(_Dc, lambda x: _imp(x in ("ann", "bob"), (x, y) in _tk))),
      _A(_Dc, lambda x: _imp(x in ("ann", "bob"), _E(_Dc, lambda y: y in ("ai", "db") and (x, y) in _tk))))
_pk = lambda e: e["SA"] and e["SB"] and _imp(e["SA"], e["PA"]) and _imp(e["SB"], e["PB"]) and _imp(e["PA"] and e["SA"], e["CA"]) and _imp(e["PB"] and e["SB"], e["CB"])
print("  propositionalised Student/Person/Creative KB: models", _nmod(_pk, ["SA", "SB", "PA", "PB", "CA", "CB"]), "of 64 | atoms for 3 unary + 1 binary over 10 constants:",
      3 * 10 + 10 ** 2)

print("\n=== WEEK 8 NOTES (inference, chaining, unification, expert systems) ===")
from itertools import product as _p8
def _bc8(rules, facts, goal):
    tried, proved = [], set()
    def bc(g, stack):
        if g in facts or g in proved: return True
        if g in stack: tried.append(("loop", g)); return False
        for n, body, head in rules:
            if head == g:
                tried.append((n, g))
                if all(bc(b, stack | {g}) for b in body): proved.add(g); return True
        return False
    return bc(goal, frozenset()), tried
_R8 = [(1, ["P"], "Q"), (2, ["L", "M"], "P"), (3, ["B", "L"], "M"), (4, ["A", "P"], "L"), (5, ["A", "B"], "L")]
print("  backward chaining lecture rules:", _bc8(_R8, {"A", "B"}, "Q"))
_R8b = [(1, ["A", "B"], "C"), (2, ["C"], "D"), (3, ["D", "E"], "F"), (4, ["B"], "E"), (5, ["G"], "F")]
print("  practice P4 forward chaining:", forward_chain([(b, h) for _, b, h in _R8b], ["A", "B"], "F"), "| backward:", _bc8(_R8b, {"A", "B"}, "F"))
def _occ(v, t, s):
    while isinstance(t, str) and t in s: t = s[t]
    return t == v or (isinstance(t, tuple) and any(_occ(v, a, s) for a in t[1:]))
def _u8(a, b, s):
    if s is None: return None
    while isinstance(a, str) and a in s: a = s[a]
    while isinstance(b, str) and b in s: b = s[b]
    isv = lambda t: isinstance(t, str) and t.islower() and len(t) <= 2
    if a == b: return s
    if isv(a): return None if _occ(a, b, s) else {**s, a: b}
    if isv(b): return None if _occ(b, a, s) else {**s, b: a}
    if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b) and a[0] == b[0]:
        for x, y in zip(a[1:], b[1:]): s = _u8(x, y, s)
        return s
    return None
print("  unify Knows(John,x)/Knows(y,Mother(y)):", _u8(("Knows", "John", "x"), ("Knows", "y", ("Mother", "y")), {}),
      "| Knows(John,x)/Knows(x,Elizabeth):", _u8(("Knows", "John", "x"), ("Knows", "x", "Elizabeth"), {}),
      "| P(x,F(x))/P(y,y) occurs check:", _u8(("P", "x", ("F", "x")), ("P", "y", "y"), {}))
print("  practice P5:", [_u8(a, b, {}) for a, b in [(("P", "x", ("F", "y")), ("P", "A", ("F", "B"))), (("P", "x", "x"), ("P", "A", "B")),
      (("Q", "x", ("F", "x")), ("Q", "y", "y")), (("Loves", "x", ("G", "x")), ("Loves", ("H", "y"), "z"))]])
_ok8 = _n8 = 0
for _an in _p8((True, False), repeat=2):
    for _lv in _p8((True, False), repeat=4):
        _L = dict(zip([(x, y) for x in (0, 1) for y in (0, 1)], _lv)); _n8 += 1
        _phi = all((not all((not _an[y]) or _L[(x, y)] for y in (0, 1))) or any(_L[(y, x)] for y in (0, 1)) for x in (0, 1))
        _psi = any(all((_an[f[x]] or _L[(g[x], x)]) and ((not _L[(x, f[x])]) or _L[(g[x], x)]) for x in (0, 1))
                   for f in _p8((0, 1), repeat=2) for g in _p8((0, 1), repeat=2))
        _ok8 += _phi == _psi
print("  Skolemised 'loves all animals' CNF equisatisfiable on", _ok8, "of", _n8, "models (2-object domain)")
_zoo = [("R1", ["hair"], "mammal"), ("R2", ["gives milk"], "mammal"), ("R3", ["feathers"], "bird"), ("R4", ["mammal", "eats meat"], "carnivore"),
        ("R5", ["mammal", "pointed teeth", "claws"], "carnivore"), ("R6", ["carnivore", "tawny", "dark spots"], "cheetah"),
        ("R7", ["carnivore", "tawny", "black stripes"], "tiger"), ("R8", ["mammal", "hoofs"], "ungulate")]
_wm = ["hair", "gives milk", "eats meat", "pointed teeth", "claws", "tawny", "black stripes"]; _fired = []
while True:
    _cs = [r for r in _zoo if r[0] not in _fired and r[2] not in _wm and all(c in _wm for c in r[1])]
    if not _cs: break
    _r = max(_cs, key=lambda r: (len(r[1]), -_zoo.index(r))); _fired.append(_r[0]); _wm.append(_r[2])
print("  production system (specificity, then order) fires:", _fired, "-> concludes", _wm[-1])
_cfc = lambda a, b: a + b * (1 - a) if a >= 0 and b >= 0 else (a + b) / (1 - min(abs(a), abs(b)))
print("  certainty factors: 0.7*min(0.8,0.6) =", round(0.7 * min(0.8, 0.6), 4), "combined with 0.5 ->", round(_cfc(0.42, 0.5), 4),
      "| P7:", round(_cfc(0.6, 0.5), 4), round(0.9 * min(0.7, 0.4), 4), round(_cfc(0.6, -0.4), 4))
print("  practice P1 (p or q)=>r, not r, s=>p |= not s:", entails("imp(p or q, r) and (not r) and imp(s, p)", "not s", ["p", "q", "r", "s"]),
      "| P3 {P=>Q, Q=>R, P or S, not S} |= R:", entails("imp(P,Q) and imp(Q,R) and (P or S) and not S", "R", ["P", "Q", "R", "S"]))

print("\n=== WEEK 9 NOTES (knowledge representation: nets, frames, defaults, CBR, diagnosis) ===")
import math as _m9
from itertools import product as _p9
_UP9 = {"is_a", "ako", "instance", "isa", "subclass"}
def _look9(net, n, rel):
    level, seen = [n], {n}
    while level:
        found = [o for m in level for s, r, o in net if s == m and r == rel]
        if found: return sorted(set(found))
        nxt = [o for m in level for s, r, o in net if s == m and r in _UP9 and o not in seen]
        seen.update(nxt); level = nxt
    return []
_ves = [("Aorta", "isa", "Artery"), ("Artery", "isa", "BloodVessel"), ("Vein", "isa", "BloodVessel"), ("BloodVessel", "form", "tubular"),
        ("Artery", "wall", "muscular"), ("Artery", "diameter", "0.4"), ("Aorta", "diameter", "2.5"), ("Vein", "wall", "fibrous")]
print("  Tutorial 6(a) aorta: diameter", _look9(_ves, "Aorta", "diameter"), "wall", _look9(_ves, "Aorta", "wall"), "form", _look9(_ves, "Aorta", "form"))
_car = [("VW", "isa", "Car"), ("Golf", "isa", "VW"), ("TDi", "isa", "Golf"), ("C637SRK", "instance", "TDi"), ("Car", "fuel", "petrol or diesel"),
        ("VW", "made_in", "Germany"), ("Golf", "sunroof", "yes"), ("TDi", "fuel", "diesel"), ("TDi", "cylinders", "4"), ("TDi", "capacity", "1.8"),
        ("C637SRK", "sunroof", "no")]
print("  Tutorial 6(b) C637SRK: sunroof", _look9(_car, "C637SRK", "sunroof"), "fuel", _look9(_car, "C637SRK", "fuel"),
      "made_in", _look9(_car, "C637SRK", "made_in"), "| CalculateSize =",
      float(_look9(_car, "C637SRK", "capacity")[0]) / float(_look9(_car, "C637SRK", "cylinders")[0]), "L")
_ex = [("Insect", "ako", "LivingBeing"), ("Insect", "ako", "Invertebrate"), ("FlyingInsect", "ako", "Insect"), ("Apterygote", "ako", "Insect"),
       ("Silverfish", "is_a", "Apterygote"), ("Dragonfly", "is_a", "FlyingInsect"), ("FlyingInsect", "has", "Wings"), ("Apterygote", "has_wings", "no")]
print("  exam 2026 Q2(a): Silverfish has_wings", _look9(_ex, "Silverfish", "has_wings"), "has", _look9(_ex, "Silverfish", "has"),
      "| Dragonfly has", _look9(_ex, "Dragonfly", "has"))
print("  Nixon diamond pacifist values at equal depth:",
      _look9([("Nixon", "is_a", "Quaker"), ("Nixon", "is_a", "Republican"), ("Quaker", "pac", "yes"), ("Republican", "pac", "no")], "Nixon", "pac"))
_imp = lambda a, b: (not a) or b
_n9 = _a9 = 0; _ok9 = True
for _A, _O, _d4, _d25, _ab, _mu in _p9((True, False), repeat=6):
    if not _O: continue
    _base = _imp(_O, _A) and _imp(_O, _d25) and not (_d4 and _d25) and _imp(_A, _mu)
    _n9 += _base and _imp(_A, _d4)
    if _base and _imp(_A and not _ab, _d4) and _imp(_O, _ab):
        _a9 += 1; _ok9 &= _d25 and _mu and not _d4
print("  aorta default in logic: naive models", _n9, "| with Ab:", _a9, "models, all D25 & muscular:", _ok9)
_U = {"ana", "ben", "cruz", "dual"}; _Am, _Ca, _Me = {"ana", "dual"}, {"ben", "dual"}, {"cruz"}
print("  NorthAmericans exhaustive:", _Am | _Ca | _Me == _U, "| disjoint:", not (_Am & _Ca or _Am & _Me or _Ca & _Me))
_cases = [("C1", 12, 8, 0, 45), ("C2", 12, 11, 0, 20), ("C3", 25, 8, 1, 85), ("C4", 20, 17, 0, 50), ("C5", 30, 14, 0, 40)]
_rush = lambda h: 1 if h in (7, 8, 16, 17) else 0
def _cbr(q):
    d, c = min((_m9.sqrt(((c[1] - q[0]) / 10) ** 2 + (_rush(c[2]) - _rush(q[1])) ** 2 + (c[3] - q[2]) ** 2), c) for c in _cases)
    return c[0], round(d, 3), round(c[4] * q[0] / c[1], 2)
print("  CBR 15 km 8:00 dry:", _cbr((15, 8, 0)), "| P6 26 km 8:00 rain:", _cbr((26, 8, 1)))
def _diag(extra):
    c = [frozenset(k for k, v in zip("BSL", ok) if not v) for ok in _p9((True, False), repeat=3) if not all(ok) and extra(ok)]
    return sorted("".join(sorted(x)) for x in c if not any(o < x for o in c))
print("  torch off, minimal diagnoses:", _diag(lambda ok: True), "| battery OK:", _diag(lambda ok: ok[0]))

print("\n=== WEEK 10 NOTES (Bayes' rule, Bayes nets, d-separation, CFs, utility) ===")
_pp = 0.01 * 0.9 + 0.99 * 0.05
print("  screening test P(+) =", round(_pp, 4), "P(d|+) =", round(0.009 / _pp, 5), "| P1 (2%, 95%, 10%):", round(0.019 / (0.019 + 0.098), 5))
print("  alarm P(b|a) =", round(net_query(alarm, {"B": T}, {"A": T}), 4), "P(b|a,e) =", round(net_query(alarm, {"B": T}, {"A": T, "E": T}), 4),
      "| P2 P(a|b) =", round(net_query(alarm, {"A": T}, {"B": T}), 5), "P(j|b) =", round(net_query(alarm, {"J": T}, {"B": T}), 5))
def _ind10(nodes, x, y, zs):
    for zv in product([T, Fa], repeat=len(zs)):
        ev = dict(zip(zs, zv)); b = net_query(nodes, {x: T}, ev)
        for yv in (T, Fa):
            e2 = dict(ev); e2[y] = yv
            if abs(net_query(nodes, {x: T}, e2) - b) > 1e-9: return "dep"
    return "indep"
_dia = [("A", [], lambda: .4), ("B", ["A"], lambda a: .7 if a else .2), ("D", ["A"], lambda a: .6 if a else .3),
        ("C", ["B", "D"], lambda b, d: {(T, T): .9, (T, Fa): .5, (Fa, T): .4, (Fa, Fa): .1}[(b, d)])]
print("  diamond numeric: B,D", _ind10(_dia, "B", "D", []), "| B,D|A", _ind10(_dia, "B", "D", ["A"]), "| B,D|A,C", _ind10(_dia, "B", "D", ["A", "C"]),
      "| A,C|B", _ind10(_dia, "A", "C", ["B"]), "| A,C|B,D", _ind10(_dia, "A", "C", ["B", "D"]))
print("  student numeric: I,H", _ind10(stu, "I", "H", []), "| I,H|E", _ind10(stu, "I", "H", ["E"]), "| G,U|I", _ind10(stu, "G", "U", ["I"]),
      "| G,U|I,E", _ind10(stu, "G", "U", ["I", "E"]), "| P(g,u) =", round(net_query(stu, {"G": T, "U": T}), 4))
print("  Orion Q7 car L,G numeric:", _ind10(car, "L", "G", []))
_flu = [("I", [], lambda: .75), ("C", ["I"], lambda i: .2 if i else .5), ("F", ["I"], lambda i: .7 if i else .25),
        ("A", ["C", "F"], lambda c, f: {(T, T): .3, (T, Fa): .25, (Fa, T): .1, (Fa, Fa): .35}[(c, f)])]
print("  exam 2026 Q2(c):", [round(net_query(_flu, q, e), 3) for q, e in [({"C": T}, {}), ({"I": T}, {"C": T}), ({"F": T}, {"C": T}), ({"I": Fa}, {"C": T})]],
      "| F,C|I", _ind10(_flu, "F", "C", ["I"]))
print("  icy P(H) =", round(net_query(icy, {"H": T}), 4), "| slide's rounded .95*.8+.05*.1 =", round(.95 * .8 + .05 * .1, 4))
_rng = __import__("random").Random(10); _acc = _hit = 0
for _ in range(20000):
    _i = _rng.random() < .7; _w = _rng.random() < (.8 if _i else .1)
    if _w: _acc += 1; _hit += _i
print("  rejection sampling P(I|W) (20000 samples, seed 10):", round(_hit / _acc, 3))
_cfc10 = lambda a, b: a + b * (1 - a) if a >= 0 and b >= 0 else (a + b * (1 + a) if a < 0 and b < 0 else (a + b) / (1 - min(abs(a), abs(b))))
print("  CF: MB(0.2->0.6) =", round(0.4 / 0.8, 4), "MD(0.2->0.05) =", round(0.15 / 0.2, 4), "| chain 0.42, 0.71 ->", round(_cfc10(_cfc10(0.42, 0.5), -0.4), 4),
      "| both negative", round(_cfc10(-0.3, -0.5), 4), "| P6:", round(0.9 * 0.5, 4), round(_cfc10(0.45, 0.48), 4), round(_cfc10(_cfc10(0.45, 0.48), -0.5), 4))
_U = {("t", 1): 70, ("t", 0): 80, ("l", 1): 0, ("l", 0): 100}; _eu = lambda a, p: p * _U[(a, 1)] + (1 - p) * _U[(a, 0)]
_pf = 0.3 * 0.8 + 0.7 * 0.1; _prf, _prn = 0.24 / _pf, 0.06 / (1 - _pf)
_info = _pf * max(_eu("t", _prf), _eu("l", _prf)) + (1 - _pf) * max(_eu("t", _prn), _eu("l", _prn))
print("  umbrella EU take/leave:", round(_eu("t", .3), 4), round(_eu("l", .3), 4), "| P(rain|fc) =", round(_prf, 4), "P(rain|no fc) =", round(_prn, 4),
      "| EU with forecast", round(_info, 4), "VPI", round(_info - 77, 4), "| P7 EU invest", 0.4 * 100 + 0.6 * -40, "tie p", round(50 / 140, 4))
