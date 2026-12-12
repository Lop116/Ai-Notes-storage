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
