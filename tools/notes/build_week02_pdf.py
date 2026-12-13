# Builds the printable Week 2 revision notes (A4 PDF).
# Run from the repo root:  python3 -I tools/notes/build_week02_pdf.py
# Every number in these notes is recomputed in tools/verify_sources.py
# (sections "CLASS NOTEBOOK", "TUTORIAL 1 ...", "TUTORIAL 1a Q2", "LECTURE: Search I", "WEEK 2 NOTES").

import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from notelib import *   # noqa: F401,F403  (layout helpers, palette, styles)

OUT = os.path.join(ROOT, "semester-1", "week-02-representation-and-problem-solving", "Week02_Problem_Formulation_Revision.pdf")
IN = st("inner", fontSize=8.6, leading=11, spaceAfter=0)
GREEN = HexColor("#3C8D3A")
ELEM = sym("∈")

# ================================================================ diagrams
def pipeline():
    d = Drawing(W, 118)
    steps = [("1. Formulate the GOAL", "what states count as", "success?", HexColor("#EAF1FB"), NAVY),
             ("2. Formulate the PROBLEM", "states, actions, model,", "costs: the six parts", HexColor("#E3F2EF"), TEAL),
             ("3. SEARCH", "find a sequence of actions", "(a plan) that reaches it", HexColor("#FFF5DD"), AMBER),
             ("4. EXECUTE", "carry out the plan,", "action by action", HexColor("#FDEBDD"), ORANGE)]
    gap = 22; bw = (W - 3 * gap) / 4
    for i, (a, b, c_, f, col) in enumerate(steps):
        x = i * (bw + gap)
        rbox(d, x, 52, bw, 56, f, col, [a, b, c_], size=8.2)
        if i < 3: arrow(d, x + bw + 2, 80, x + bw + gap - 2, 80, col)
    d.add(String(0, 36, "Week 2 = steps 1 and 2", fontName="Body-B", fontSize=8.6, fillColor=TEAL))
    d.add(String(2 * (bw + gap), 36, "Weeks 3-5 = step 3 (search algorithms)", fontName="Body-B", fontSize=8.6, fillColor=AMBER))
    d.add(Line(0, 22, W, 22, strokeColor=RULE, strokeWidth=6))
    d.add(String(0, 6, "Plan everything optimally offline, then act", fontName="Body-I", fontSize=7.8, fillColor=GREY))
    d.add(String(W, 6, "Act on a simple greedy plan, replan when it goes wrong", fontName="Body-I", fontSize=7.8, fillColor=GREY, textAnchor="end"))
    d.add(String(W / 2, 26, "spectrum of deliberativeness", fontName="Body-B", fontSize=7.6, fillColor=GREY, textAnchor="middle"))
    return d

def template():
    d = Drawing(W, 150)
    parts = [("STATE SPACE", "every configuration", "the world can be in", "Romania: the 20 cities", HexColor("#2B6CB0")),
             ("ACTIONS(s)", "what the agent can do", "in state s", "Go(Sibiu), Go(Zerind)...", HexColor("#2F855A")),
             ("RESULT(s, a)", "transition model: the", "state after doing a in s", "Result(Arad, Go(Sibiu)) = Sibiu", HexColor("#B7791F")),
             ("COST c(s, a, s')", "step cost of one action;", "path cost = sum of steps", "c(Arad, Go(Sibiu), Sibiu) = 140", HexColor("#C05621")),
             ("START STATE", "where the agent", "begins", "In(Arad)", HexColor("#6B46C1")),
             ("GOAL TEST", "is this state", "a goal?", "In(Bucharest)?", HexColor("#B83280"))]
    gap = 6; bw = (W - 2 * gap) / 3; bh = 66
    for i, (a, b, c_, e, col) in enumerate(parts):
        x = (i % 3) * (bw + gap); y = 78 - (i // 3) * (bh + 8)
        d.add(Rect(x, y, bw, bh, rx=5, ry=5, fillColor=colors.white, strokeColor=col, strokeWidth=1.6))
        d.add(Rect(x, y + bh - 18, bw, 18, rx=5, ry=5, fillColor=col, strokeColor=col))
        d.add(String(x + bw / 2, y + bh - 13, f"{i + 1}. {a}", fontName="Body-B", fontSize=8.6, fillColor=colors.white, textAnchor="middle"))
        d.add(String(x + bw / 2, y + 32, b, fontName="Body", fontSize=8, textAnchor="middle"))
        d.add(String(x + bw / 2, y + 22, c_, fontName="Body", fontSize=8, textAnchor="middle"))
        d.add(String(x + bw / 2, y + 6, e, fontName="Body-I", fontSize=7.6, fillColor=col, textAnchor="middle"))
    return d

def elevator():
    d = Drawing(W, 112)
    x0, dx = 36, 40
    d.add(String(0, 76, "Open", fontName="Body-B", fontSize=8, fillColor=TEAL))
    d.add(String(0, 46, "Closed", fontName="Body-B", fontSize=8, fillColor=NAVY))
    for f in range(10):
        x = x0 + f * dx
        d.add(String(x, 96, f"F{f + 1}", fontName="Body-B", fontSize=8, fillColor=GREY, textAnchor="middle"))
        d.add(Circle(x, 79, 10, fillColor=HexColor("#E3F2EF"), strokeColor=TEAL, strokeWidth=1))
        d.add(Circle(x, 49, 10, fillColor=HexColor("#EAF1FB"), strokeColor=NAVY, strokeWidth=1))
        d.add(Line(x, 69, x, 59, strokeColor=GREY, strokeWidth=0.8))
    mx = x0 + 10 * dx + 18
    d.add(Rect(mx - 20, 36, 46, 56, rx=8, ry=8, fillColor=HexColor("#FDEBDD"), strokeColor=ORANGE, strokeWidth=1.3))
    d.add(String(mx + 3, 66, "Moving", fontName="Body-B", fontSize=8.4, fillColor=ORANGE, textAnchor="middle"))
    d.add(String(mx + 3, 54, "(doors", fontName="Body", fontSize=7.4, textAnchor="middle"))
    d.add(String(mx + 3, 45, "closed)", fontName="Body", fontSize=7.4, textAnchor="middle"))
    d.add(String(0, 14, "10 floors × 2 door states = 20 circles, + 1 \"moving\" state = 21 states (class answer)",
                 fontName="Body-B", fontSize=8.8, fillColor=NAVY))
    return d

def board(d, x, y, cells, size=22, title=None, hl=None):
    for i, v in enumerate(cells):
        r, c_ = divmod(i, 3)
        fill = HexColor("#FFF5DD") if v == "_" else (HexColor("#E2F3DF") if hl and v != "_" and hl[i] == v else colors.white)
        d.add(Rect(x + c_ * size, y + (2 - r) * size, size, size, fillColor=fill, strokeColor=NAVY, strokeWidth=1))
        if v != "_":
            d.add(String(x + c_ * size + size / 2, y + (2 - r) * size + size / 2 - 4, v, fontName="Body-B", fontSize=11, textAnchor="middle"))
    if title: d.add(String(x + 1.5 * size, y - 12, title, fontName="Body-B", fontSize=8.4, fillColor=GREY, textAnchor="middle"))

def puzzle_pic():
    d = Drawing(W, 104)
    start, goal = "2831647_5", "1238_4765"
    board(d, 10, 22, start, title="Start (lecture)", hl=goal)
    arrow(d, 86, 55, 150, 55, AMBER, w=1.8)
    d.add(String(118, 62, "5 moves", fontName="Body-B", fontSize=8.4, fillColor=AMBER, textAnchor="middle"))
    board(d, 156, 22, goal, title="Goal")
    tx = 250
    lines = [("Actions move the BLANK:", "Body-B"), ("Up, Down, Left, Right (2 to 4 legal).", "Body"),
             ("Green tiles are already in their goal place;", "Body"), ("h = misplaced tiles = 4 here (week 4).", "Body"),
             ("Reachable states: 9!/2 = 181,440.", "Body-B"), ("Hardest positions for this goal: 30 moves.", "Body")]
    for i, (t, f) in enumerate(lines):
        d.add(String(tx, 88 - i * 13, t, fontName=f, fontSize=8.4, fillColor=NAVY if f == "Body-B" else colors.black))
    return d

ROM_POS = {"Arad": (14, 150), "Zerind": (24, 176), "Oradea": (40, 200), "Timisoara": (16, 106), "Lugoj": (56, 88),
           "Mehadia": (58, 62), "Drobeta": (54, 36), "Craiova": (122, 24), "Rimnicu Vilcea": (98, 118), "Sibiu": (82, 142),
           "Fagaras": (156, 140), "Pitesti": (160, 92), "Bucharest": (220, 66), "Giurgiu": (206, 24), "Urziceni": (262, 82),
           "Hirsova": (316, 82), "Eforie": (330, 36), "Vaslui": (300, 134), "Iasi": (276, 176), "Neamt": (226, 196)}
ROM_E = [("Arad", "Zerind", 75), ("Arad", "Sibiu", 140), ("Arad", "Timisoara", 118), ("Zerind", "Oradea", 71), ("Oradea", "Sibiu", 151),
         ("Timisoara", "Lugoj", 111), ("Lugoj", "Mehadia", 70), ("Mehadia", "Drobeta", 75), ("Drobeta", "Craiova", 120),
         ("Craiova", "Rimnicu Vilcea", 146), ("Craiova", "Pitesti", 138), ("Sibiu", "Fagaras", 99), ("Sibiu", "Rimnicu Vilcea", 80),
         ("Rimnicu Vilcea", "Pitesti", 97), ("Fagaras", "Bucharest", 211), ("Pitesti", "Bucharest", 101), ("Bucharest", "Giurgiu", 90),
         ("Bucharest", "Urziceni", 85), ("Urziceni", "Hirsova", 98), ("Hirsova", "Eforie", 86), ("Urziceni", "Vaslui", 142),
         ("Vaslui", "Iasi", 92), ("Iasi", "Neamt", 87)]

def romania():
    d = Drawing(W, 222)
    sx, ox, oy = 1.05, 6, 0
    P_ = lambda n: (ox + ROM_POS[n][0] * sx, oy + ROM_POS[n][1])
    class_path = {("Arad", "Sibiu"), ("Sibiu", "Fagaras"), ("Fagaras", "Bucharest")}
    best = {("Arad", "Sibiu"), ("Sibiu", "Rimnicu Vilcea"), ("Rimnicu Vilcea", "Pitesti"), ("Pitesti", "Bucharest")}
    for a, b, w in ROM_E:
        (x1, y1), (x2, y2) = P_(a), P_(b)
        if (a, b) in best: col, wd = GREEN, 3.2
        elif (a, b) in class_path: col, wd = ORANGE, 3.2
        else: col, wd = HexColor("#9AA5B4"), 1
        d.add(Line(x1, y1, x2, y2, strokeColor=col, strokeWidth=wd))
        if (a, b) == ("Arad", "Sibiu"):
            d.add(Line(x1, y1 - 3, x2, y2 - 3, strokeColor=ORANGE, strokeWidth=2))
        d.add(String((x1 + x2) / 2 + 2, (y1 + y2) / 2 + 2, str(w), fontName="Body", fontSize=6.6, fillColor=GREY))
    for n in ROM_POS:
        x, y = P_(n)
        key = n in ("Arad", "Bucharest")
        d.add(Circle(x, y, 4.2 if key else 3, fillColor=NAVY if key else colors.white, strokeColor=NAVY, strokeWidth=1))
        d.add(String(x + 5, y + 4, n, fontName="Body-B" if key else "Body", fontSize=7.4 if not key else 8.4, fillColor=NAVY if key else colors.black))
    lx = 366
    d.add(Line(lx, 200, lx + 22, 200, strokeColor=ORANGE, strokeWidth=3.2))
    d.add(String(lx + 28, 197, "class route: 140 + 99 + 211", fontName="Body", fontSize=8, fillColor=ORANGE))
    d.add(String(lx + 28, 187, "= 450 km, 3 actions", fontName="Body-B", fontSize=8, fillColor=ORANGE))
    d.add(Line(lx, 168, lx + 22, 168, strokeColor=GREEN, strokeWidth=3.2))
    d.add(String(lx + 28, 165, "optimal: 140 + 80 + 97 + 101", fontName="Body", fontSize=8, fillColor=GREEN))
    d.add(String(lx + 28, 155, "= 418 km, 4 actions", fontName="Body-B", fontSize=8, fillColor=GREEN))
    d.add(String(lx, 128, "Fewest actions is not", fontName="Body-I", fontSize=8, fillColor=GREY))
    d.add(String(lx, 118, "the same as cheapest!", fontName="Body-I", fontSize=8, fillColor=GREY))
    return d

def jug(d, x, y, cap, amt, label, col):
    h = cap * 13; w = 30
    d.add(Rect(x, y, w, amt * 13, fillColor=HexColor("#BFE3F5"), strokeColor=None)) if amt else None
    d.add(Line(x, y, x, y + h, strokeColor=col, strokeWidth=1.6)); d.add(Line(x + w, y, x + w, y + h, strokeColor=col, strokeWidth=1.6))
    d.add(Line(x, y, x + w, y, strokeColor=col, strokeWidth=1.6))
    d.add(String(x + w / 2, y - 10, label, fontName="Body", fontSize=7.4, fillColor=GREY, textAnchor="middle"))
    d.add(String(x + w / 2, y + amt * 13 / 2 - 3 if amt else y + 3, str(amt) if amt else "0", fontName="Body-B", fontSize=8.4, textAnchor="middle"))

def jug_strip():
    d = Drawing(W, 132)
    frames = [((0, 0), "start (0, 0)", ""), ((0, 5), "fill the 5 L jug", "water drawn: 5"),
              ((3, 2), "pour 5 L → 3 L", "water drawn: 5"), ((0, 2), "empty the 3 L jug", "GOAL (0, 2)")]
    fw = W / 4
    for i, ((a, b), lab, note) in enumerate(frames):
        x = i * fw + 14
        jug(d, x, 34, 3, a, "3 L", NAVY); jug(d, x + 42, 34, 5, b, "5 L", NAVY)
        d.add(String(x + 36, 116, lab, fontName="Body-B", fontSize=8.2, fillColor=NAVY, textAnchor="middle"))
        d.add(String(x + 36, 6, note, fontName="Body-B" if "GOAL" in note else "Body", fontSize=8, fillColor=GREEN if "GOAL" in note else GREY, textAnchor="middle"))
        if i < 3: arrow(d, x + 82, 70, x + fw - 8, 70, AMBER)
    return d

def queens():
    d = Drawing(W, 150)
    s, x0, y0 = 16, 10, 10
    sol = [1, 5, 8, 6, 3, 7, 2, 4]
    for c_ in range(8):
        for r in range(8):
            d.add(Rect(x0 + c_ * s, y0 + r * s, s, s, fillColor=HexColor("#D9E2EC") if (r + c_) % 2 == 0 else colors.white, strokeColor=None))
        d.add(Circle(x0 + c_ * s + s / 2, y0 + (sol[c_] - 1) * s + s / 2, 5.6, fillColor=PINK, strokeColor=PINK))
        d.add(String(x0 + c_ * s + s / 2, y0 + 8 * s + 4, "abcdefgh"[c_], fontName="Body", fontSize=7, fillColor=GREY, textAnchor="middle"))
    d.add(Rect(x0, y0, 8 * s, 8 * s, fillColor=None, strokeColor=NAVY, strokeWidth=1.2))
    tx = x0 + 8 * s + 24
    rows = [("8-queens: place 8 queens so no two share a row, column or diagonal.", "Body-B", NAVY),
            ("One of the 92 solutions is shown (rows 1, 5, 8, 6, 3, 7, 2, 4 in columns a-h).", "Body", colors.black),
            ("", "Body", colors.black),
            ("Naive incremental (add a queen anywhere): 64 × 63 × ... × 57 ≈ 1.8 × 10^14 sequences", "Body", ORANGE),
            ("Any 8 squares (complete-state): C(64, 8) ≈ 4.4 × 10^9 boards", "Body", ORANGE),
            ("One queen per column: 8^8 = 16,777,216 boards", "Body", AMBER),
            ("Smart incremental (next column, only safe rows): 2,057 states", "Body-B", GREEN),
            ("", "Body", colors.black),
            ("Same puzzle, a better formulation: 10^14 → 2,057.", "Body-B", PINK)]
    for i, (t, f, col) in enumerate(rows):
        d.add(String(tx, 128 - i * 13, t, fontName=f, fontSize=8.2, fillColor=col))
    return d

def graph_vs_tree():
    d = Drawing(W, 176)
    pos = {"S": (20, 96), "a": (80, 136), "b": (80, 56), "G": (140, 96)}
    for (u, v) in [("S", "a"), ("S", "b"), ("a", "G"), ("b", "G")]:
        (x1, y1), (x2, y2) = pos[u], pos[v]
        arrow(d, x1 + (x2 - x1) * 0.18, y1 + (y2 - y1) * 0.18, x2 - (x2 - x1) * 0.18, y2 - (y2 - y1) * 0.18, NAVY)
    arrow(d, 76, 124, 76, 68, NAVY); arrow(d, 84, 68, 84, 124, NAVY)
    for n, (x, y) in pos.items():
        d.add(Circle(x, y, 11, fillColor=HexColor("#E2F3DF") if n == "G" else (HexColor("#FFF5DD") if n == "S" else HexColor("#EAF1FB")),
                     strokeColor=NAVY, strokeWidth=1.2))
        d.add(String(x, y - 4, n, fontName="Body-B", fontSize=10, textAnchor="middle"))
    d.add(String(80, 18, "State-space graph: 4 states", fontName="Body-B", fontSize=8.6, fillColor=NAVY, textAnchor="middle"))
    d.add(String(80, 6, "(a and b point at each other)", fontName="Body-I", fontSize=7.6, fillColor=GREY, textAnchor="middle"))
    # tree
    lv = [166, 126, 86, 46]
    def node(x, y, n):
        fill = HexColor("#E2F3DF") if n == "G" else (HexColor("#FFF5DD") if n == "S" else HexColor("#EAF1FB"))
        d.add(Circle(x, y, 9, fillColor=fill, strokeColor=NAVY, strokeWidth=1))
        d.add(String(x, y - 3.5, n, fontName="Body-B", fontSize=8.6, textAnchor="middle"))
    def edge(x1, y1, x2, y2): d.add(Line(x1, y1 - 9, x2, y2 + 9, strokeColor=GREY, strokeWidth=0.9))
    X0, span = 200, W - 210
    node(X0 + span / 2, lv[0], "S")
    l1 = [(X0 + span * 0.25, "a"), (X0 + span * 0.75, "b")]
    for x, n in l1:
        edge(X0 + span / 2, lv[0], x, lv[1]); node(x, lv[1], n)
    kids = {"a": ["b", "G"], "b": ["a", "G"]}
    for x, n in l1:
        for j, k in enumerate(kids[n]):
            x2 = x + (-1 if j == 0 else 1) * span * 0.125
            edge(x, lv[1], x2, lv[2]); node(x2, lv[2], k)
            if k != "G":
                for jj, kk in enumerate(kids[k]):
                    x3 = x2 + (-1 if jj == 0 else 1) * span * 0.055
                    edge(x2, lv[2], x3, lv[3]); node(x3, lv[3], kk)
                    if kk != "G":
                        d.add(String(x3, lv[3] - 24, "⋮", fontName="Sym-B", fontSize=10, fillColor=RED, textAnchor="middle"))
    d.add(String(X0 + span / 2, 6, "Search tree from S: the a-b loop repeats forever, so the tree is INFINITE",
                 fontName="Body-B", fontSize=8.6, fillColor=RED, textAnchor="middle"))
    return d

def abstraction():
    d = Drawing(W, 92)
    items = [("Level 1: every position", "state = (x, y, heading)", "4n states", HexColor("#FDEBDD"), ORANGE),
             ("Level 2: only junctions matter", "state = (junction, heading)", "about 4k states", HexColor("#FFF5DD"), AMBER),
             ("Level 3: \"go to the next turning point\"", "state = turning point", "k states", HexColor("#E2F3DF"), GREEN)]
    gap = 22; bw = (W - 2 * gap) / 3
    for i, (a, b, c_, f, col) in enumerate(items):
        x = i * (bw + gap)
        rbox(d, x, 24, bw, 60, f, col, [a, b, c_], size=8.2)
        if i < 2: arrow(d, x + bw + 2, 54, x + bw + gap - 2, 54, col)
    d.add(String(W / 2, 6, "n = reachable positions, k = junctions (k much smaller than n). A better abstraction gives a smaller state space and a faster search.",
                 fontName="Body-I", fontSize=7.8, fillColor=GREY, textAnchor="middle"))
    return d

# ================================================================ story
doc = make_doc(OUT, "Week 2  ·  Problem formulation", "Week 2: AI Problem Formulation and Representation - Revision notes",
               "Search-problem formulation, state spaces, the 8-puzzle, Romania, jugs, N-queens")
S = []
S += [Cover("ICT 2210Y(3)  ·  SEMESTER 1  ·  WEEK 2", "Problem Formulation", "and Representation",
            "Turning a real problem into a search problem: states, actions, transitions, costs, goals",
            "Revision notes  ·  lecture (Search I, slides 1-14), class notes, Tutorials 1 and 1a, AIMA Ch. 2-3, Berkeley CS188"), Spacer(1, 12)]
S.append(P("What you must be able to do (catalogue learning outcomes)", H2))
S += bullets([f"{BOX} <b>Abstract a search problem or puzzle</b> (e.g. N-queens, the jug problem): decide what to keep and what to leave out.",
              f"{BOX} <b>Design the state-space representation</b>: define the state space, actions, transition model, cost, start and goal.",
              f"{BOX} Count states under stated assumptions and classify the problem with D-SOAKED (from Week 1)."])
S.append(P("How these notes are colour-coded", H2))
S += [legend_table(), Spacer(1, 10)]
S.append(P("Contents", H2))
S += [toc_table([["1", "From agents to problem solving: planning agents and the four steps"],
                 ["2", "Warm-ups: counting states (elevator, hopscotch)"],
                 ["3", "The search problem: the six parts of a formulation"],
                 ["4", "Exercise 1: the 8-puzzle"], ["5", "Exercise 2: travelling in Romania"],
                 ["6", "Exercise 3: the water-jug problems (3/5 L and 12/8/3 L)"], ["7", "N-queens (catalogue topic, not on the slides)"],
                 ["8", "Methodology: state-space graph vs search tree"],
                 ["9", "Tutorial 1 worked: two friends, missionaries and cannibals, the robot maze"],
                 ["10", "Past paper and exam technique"], ["11", "Revision questions"], ["12", "Practice problems, with answers"],
                 ["13", "One-page summary"]]), Spacer(1, 10)]
S.append(box("lect", "The exam question marked in class",
             "\"<b>Why does a planning agent require a transition model?</b>\" Answer in section 1. "
             "In the 2025 class test the first question was a formulation with exactly the six headings of section 3 (6 marks). "
             "Learn the six headings by heart: they come back in every search question of weeks 3-5."))
S.append(PageBreak())

# ---------------------------------------------------------------- 1
S += section(1, "From agents to problem solving", "slides 5-7  ·  AIMA 3.1")
S.append(P("Week 1 described an <b>agent</b>: it perceives through sensors and acts through actuators. Week 2 asks how an agent can "
           "<b>choose actions that reach a goal</b>. The slide's key sentence: <i>\"the characteristics of the percepts and state, environment, "
           "and action space dictate the techniques for selecting actions\"</i>. This is D-SOAKED in action.", BODY))
S.append(box("def", "Planning agent (slide 6)", bullets([
    "Makes decisions based on the <b>predicted consequences</b> of its actions.",
    "<b>Must have a transition model</b>: how the world evolves in response to actions.",
    "<b>Must formulate a goal</b>, and considers how the world <b>WOULD BE</b> after acting.",
    "Spectrum of deliberativeness: from <b>a complete, optimal plan made offline, then executed</b>, to "
    "<b>a simple greedy plan, started at once and replanned</b> when something goes wrong."])))
S.append(box("exam", "Model answer: \"Why does a planning agent require a transition model?\"",
             "Because it chooses actions by <b>predicting</b> their consequences before acting. The transition model Result(s, a) tells it "
             "which state each action leads to, so it can look ahead, compare action sequences and check whether a sequence reaches the goal. "
             "Without it, the agent could only react to its current percept (a reflex agent). A planning agent therefore needs a goal, a model of the world, "
             "a transition model and the set of possible actions."))
S.append(P("The problem-solving agent in four steps (slide 7)", H2))
S.append(KeepTogether([pipeline(), P("Figure 1. Formulate the goal, formulate the problem, search, execute. The bar underneath is the slide's spectrum of deliberativeness.", CAP)]))
S.append(box("deeper", "What the standard formulation silently assumes", [
    "Writing a problem as \"start state + Result(s, a) + goal test\" and then searching <b>offline</b> only works when the environment sits on the "
    "<b>easy side</b> of D-SOAKED (Week 1):",
    table([["Assumption", "Because...", "If it fails, you need..."],
           ["Fully observable", "the agent must know its start state exactly", "belief states, sensing during execution"],
           ["Deterministic", "Result(s, a) must give ONE next state", "contingency plans (expectimax, MDPs)"],
           ["Known", "someone must be able to write Result(s, a)", "learning the model (reinforcement learning)"],
           ["Static", "the plan must still be valid when executed", "replanning (the greedy end of the spectrum)"],
           ["Discrete", "states and actions can be listed as a graph", "discretisation, or continuous methods"]],
          [30 * mm, 70 * mm, inner_w() - 100 * mm], head_color=PINK, zebra=False),
    Spacer(1, 3),
    "This is why the lecturer pairs every warm-up with \"single or multi-agent? discrete or continuous? ...\": "
    "the classification tells you whether the search methods of weeks 3-4 will work."]))

# ---------------------------------------------------------------- 2
S += section(2, "Warm-ups: counting states", "slides 2-4  ·  class answers")
S.append(P("Warm-up 1: the elevator", H2))
S.append(P("<i>An agent controls the elevator in a 10-storey building. On each floor the doors can be open or closed. The elevator can also be "
           "\"moving\" between floors. How many states could the agent be in?</i>", BODY))
S.append(KeepTogether([elevator(), P("Figure 2. The class model of the elevator: 21 states.", CAP)]))
S.append(table([["Model (class answer)", "Classification (class answer)"],
                ["S = {(F1, Open), (F1, Closed), ..., (F10, Closed), (Moving, Closed)}<br/>"
                 "10 × 2 + 1 = <b>21 states</b>. The doors must be closed while moving, so \"moving\" adds only one state.",
                 "<b>Single agent</b> (one controller) · <b>discrete</b> (finite set of states) · <b>static</b> (treated as unchanging while it decides) · "
                 "<b>deterministic</b> (a known rule gives the next state) · <b>fully observable</b> (it knows floor, motion and doors)"]],
               [W / 2, W / 2], head_color=TEAL))
S.append(Spacer(1, 6))
S.append(P("Warm-up 2: hopscotch", H2))
S.append(P("<i>Squares 1-10 plus a start square. A player throws a stone and hops the squares in order, avoiding the one with the stone. "
           "Count the states with two players (skipper and waiter) and the stone in the middle of the game, including \"not started jumping yet\".</i>", BODY))
S.append(table([["Model (class answer)", "Classification (class answer)"],
                ["Each player: 9 jumping squares (the stone's square is skipped) + 1 start = 10 positions.<br/>"
                 "Stone: 10 possible squares.<br/>2 players × 10 × 10 = <b>200 states</b>.",
                 "<b>Multi-agent</b> (two players) · <b>discrete</b> · <b>static</b> · <b>stochastic</b> (where the stone lands is not fully predictable) · "
                 "fully observable (everyone sees the board)"]],
               [W / 2, W / 2], head_color=TEAL))
S.append(Spacer(1, 6))
S.append(box("tip", "The count depends on your model, so state your assumptions", [
    "Before the class answer arrived, these notes used other reasonable models. They are worth knowing, because the marks go to a <b>clearly stated model</b>:",
    table([["Problem", "Alternative model", "Count"],
           ["Elevator", "\"moving\" is a separate state between each pair of adjacent floors (9 gaps)", "20 + 9 = 29"],
           ["Elevator", "as above, but the direction (up/down) also matters", "20 + 18 = 38"],
           ["Hopscotch", "only the skipper moves; the waiter stands still while watching", "10 × 10 = 100"]],
          [24 * mm, 100 * mm, inner_w() - 124 * mm], head_color=AMBER, zebra=False),
    Spacer(1, 3), "In the exam, write the state as a tuple first, e.g. <b>(floor, doors)</b>, then multiply the number of values of each part."]))

# ---------------------------------------------------------------- 3
S += section(3, "The search problem: six parts", "slide 8  ·  Tutorial 1 intro  ·  AIMA 3.1.1")
S.append(KeepTogether([template(), P("Figure 3. The six parts of a search-problem formulation, each with the Romania example.", CAP)]))
S.append(box("def", "Search problem (slide 8)", [
    "A search problem consists of: a <b>state space</b>; for each state, a set <b>Actions(s)</b> of allowable actions; a <b>transition model Result(s, a)</b>; "
    "a <b>step cost function c(s, a, s')</b>; a <b>start state</b> and a <b>goal test</b>.",
    "A <b>solution</b> is a sequence of actions (a plan) that transforms the start state into a goal state. "
    "An <b>optimal solution</b> has the lowest path cost among all solutions."]))
S.append(table([["Term (class vocabulary)", "Meaning"],
                ["State", "A complete description of the situation relevant to the agent at one moment"],
                ["State space", "All states reachable from the initial state by any sequence of actions"],
                ["Transition model", "R(s, a) = s': the state that results from doing action a in state s"],
                ["Successor", "Any state reachable from s by a single action"],
                ["Path", "A sequence of states connected by actions"],
                ["Step cost / path cost", "c(s, a, s') for one action; the path cost is the sum of the step costs along the path"],
                ["Goal test", "Decides whether a state is a goal: an explicit set (In(Bucharest)) or a property (\"no two queens attack\")"],
                ["Solution / optimal solution", "An action sequence from start to goal / the one with the lowest path cost"]],
               [42 * mm, W - 42 * mm], head_color=NAVY))
S.append(Spacer(1, 6))
S.append(box("deeper", "Three ways to represent a state (AIMA 2.4.7)", table([
    ["Representation", "A state is...", "Example", "Used in"],
    ["Atomic", "a single label with no inner structure", "Romania: the city name, Arad", "Search (weeks 2-5)"],
    ["Factored", "a fixed set of variables, each with a value", "Jugs: (x, y); elevator: (floor, doors)", "Search, CSPs, Bayes nets (week 10), ML"],
    ["Structured", "objects and the relations between them", "\"Truck1 is behind Car2 in lane 3\"", "Logic and KR (weeks 7-9)"]],
    [28 * mm, 50 * mm, 56 * mm, inner_w() - 134 * mm], head_color=PINK, zebra=False)))
S.append(box("deeper", "Abstraction: the art of leaving things out", [
    "A real drive from Arad includes the weather, the radio, the speed and the scenery. The formulation keeps only <b>which city you are in</b>. "
    "Removing irrelevant detail is called <b>abstraction</b> (AIMA 3.1.2).",
    "An abstraction is <b>valid</b> if every abstract solution can be turned into a real one (every \"Go(Sibiu)\" can really be driven). "
    "It is <b>useful</b> if each abstract action is easier than the original problem. "
    "A good formulation is as abstract as possible while staying valid. Tutorial 1 Q3 (section 9) is an exercise in exactly this."]))

# ---------------------------------------------------------------- 4
S += section(4, "Exercise 1: the 8-puzzle", "slide 9  ·  class notes")
S.append(KeepTogether([puzzle_pic(), P("Figure 4. The lecture's start and goal states (the same pair returns in Week 4 and in the 2026 exam).", CAP)]))
S.append(table([["Part", "Model answer"],
                ["State space", "Every arrangement of the 8 tiles and the blank on the 3×3 board. 9! = 362,880 arrangements, but only <b>9!/2 = 181,440</b> are reachable from any given state"],
                ["Actions", "Move the <b>blank</b> Up, Down, Left or Right (only those that stay on the board: 2, 3 or 4 of them)"],
                ["Transition model", "Result(s, a) = s' with the blank swapped with the neighbouring tile in direction a"],
                ["Cost", "1 per move; path cost = number of moves"],
                ["Start", "The given configuration, e.g. 2 8 3 / 1 6 4 / 7 _ 5"],
                ["Goal", "The goal configuration, e.g. 1 2 3 / 8 _ 4 / 7 6 5"],
                ["Solution", "A sequence of blank moves from start to goal; here the optimum is Up, Up, Left, Down, Right (5 moves)"]],
               [30 * mm, W - 30 * mm], head_color=TEAL))
S.append(Spacer(1, 6))
S.append(box("warn", "Class-note slips", bullets([
    "\"State space = 9!\" counts every arrangement, but only <b>half</b> of them (181,440) can be reached; the other half is unsolvable from the start (box below).",
    "One page says \"4! actions\": it means <b>4 actions</b> (up, down, left, right), not 4 factorial = 24."])))
S.append(box("deeper", "Why only half of the 9! arrangements are reachable", [
    "Read the tiles row by row, ignoring the blank, and count the <b>inversions</b>: pairs where a bigger number comes before a smaller one. "
    "A left/right move does not change the reading order. An up/down move jumps one tile over exactly 2 others, which changes the inversion count by "
    "-2, 0 or +2. So <b>the parity (odd/even) of the inversion count never changes</b>.",
    "The lecture's start (2 8 3 1 6 4 7 5) has 11 inversions and the goal (1 2 3 8 4 7 6 5) has 7: both odd, so the goal is reachable. "
    "Swap any two tiles and the parity flips: that puzzle can never be solved. This splits the 9! arrangements into two halves of 181,440."]))
S.append(box("deeper", "State-space explosion: why formulation and heuristics matter", table([
    ["Problem", "Reachable states", "Brute force?"],
    ["8-puzzle (3×3)", "181,440", "Easy for a computer"],
    ["15-puzzle (4×4)", "16!/2 ≈ 1.05 × 10^13", "Needs a good heuristic (week 4)"],
    ["24-puzzle (5×5)", "25!/2 ≈ 7.8 × 10^24", "Very hard even with heuristics"],
    ["Rubik's cube", "≈ 4.3 × 10^19", "Solved with huge precomputed pattern databases"],
    ["8-queens, naive formulation", "≈ 1.8 × 10^14 sequences", "Needless: a better formulation has 2,057 (section 7)"]],
    [40 * mm, 50 * mm, inner_w() - 90 * mm], head_color=PINK, zebra=False)))

# ---------------------------------------------------------------- 5
S += section(5, "Exercise 2: travelling in Romania", "slide 10  ·  class notes  ·  AIMA Fig. 3.2")
S.append(KeepTogether([romania(), P("Figure 5. The AIMA Romania road map (distances in km; layout simplified). Orange = the class route, green = the optimal route.", CAP)]))
S.append(table([["Part", "Model answer (class answer)"],
                ["State space", "The 20 cities; state = In(city)"],
                ["Actions", "Go(c) for each city c joined to the current city by a road"],
                ["Transition model", "Result(In(Arad), Go(Sibiu)) = In(Sibiu); the slide writes Result(A, Go(B)) = B"],
                ["Cost", "Road distance in km, e.g. c(Arad, Go(Sibiu), Sibiu) = 140"],
                ["Start / goal", "In(Arad) / In(Bucharest)"],
                ["A solution", "Arad → Sibiu → Fagaras → Bucharest = 140 + 99 + 211 = <b>450</b> (class answer: valid)"],
                ["The optimal solution", "Arad → Sibiu → Rimnicu Vilcea → Pitesti → Bucharest = 140 + 80 + 97 + 101 = <b>418</b>"]],
               [30 * mm, W - 30 * mm], head_color=TEAL))
S.append(Spacer(1, 6))
S.append(box("warn", "The class route is a solution, but not the optimal one",
             "450 km is a correct <i>solution</i> (it reaches Bucharest), so it answers \"formulate and give a solution\". "
             "If the question says <b>optimal</b> or <b>cheapest</b>, the answer is <b>418 km</b>. Uniform-cost search (week 3) and A* (week 4) find it."))
S.append(box("deeper", "The cost function defines \"best\"",
             "The 450 km route uses <b>3 actions</b>; the 418 km route uses <b>4</b>. If every action cost 1, the 450 route would be optimal. "
             "This is why breadth-first search (fewest actions, week 3) can return a different answer from uniform-cost search (least total cost). "
             "<b>Always read what the cost is before you call a solution optimal.</b> The jug problem (next) is the lecturer's example of an unusual cost."))

# ---------------------------------------------------------------- 6
S += section(6, "Exercise 3: the water-jug problems", "slide 11  ·  Tutorial 1a Q2")
S.append(P("<i>A 3-litre and a 5-litre jug and a water source. Both jugs start empty. Fill one jug with exactly 2 litres, leaving the other empty, "
           "<b>drawing the lowest possible amount of water</b> from the source. You may fill a jug from the source, empty a jug, or pour one jug into the "
           "other until the first is empty or the second is full.</i>", BODY))
S.append(table([["Part", "Model answer"],
                ["State space", f"(x, y) with x {ELEM} {{0, 1, 2, 3}} litres in the 3 L jug and y {ELEM} {{0, ..., 5}} in the 5 L jug: 4 × 6 = 24 states (16 reachable)"],
                ["Initial state", "(0, 0)"],
                ["Goal states", "(2, 0) or (0, 2)"],
                ["Actions", "Fill3, Fill5, Empty3, Empty5, Pour3→5, Pour5→3 (6 actions)"],
                ["Transition model", "Fill3: (x, y) → (3, y). Empty5: (x, y) → (x, 0). Pour5→3: move t = min(y, 3 - x), so (x, y) → (x + t, y - t). The others are similar."],
                ["Path cost", "<b>Litres drawn from the source</b>: Fill3 costs 3 - x, Fill5 costs 5 - y, every other action costs 0"]],
               [30 * mm, W - 30 * mm], head_color=TEAL))
S.append(Spacer(1, 4))
S.append(KeepTogether([jug_strip(), P("Figure 6. The optimal solution (class answer, verified): 3 actions, 5 litres drawn.", CAP)]))
S.append(box("tip", "Why the cost matters here", "Filling the small jug first also works, but the best route of that kind takes <b>11 actions and draws 12 litres</b>. "
             "The question asks for the least <b>water</b>, so the path cost is litres drawn, not the number of actions. In this puzzle the cheapest route "
             "also happens to be the shortest (3 actions); in general they can differ (Romania)."))
S.append(P("Second jug exercise: 12 L, 8 L and 3 L jugs with a tap; measure exactly 1 litre (Tutorial 1a Q2)", H3))
S.append(table([["Part", "Model answer"],
                ["State / start / goal", "(a, b, c) litres in the 12/8/3 jugs; start (0, 0, 0); goal: any jug holds 1"],
                ["Actions and cost", "Fill X, Empty X, Pour X→Y (until X is empty or Y is full); cost 1 per action"],
                ["Solution (3 actions)", "Fill12 → (12, 0, 0); Pour12→8 → (4, 8, 0); Pour12→3 → <b>(1, 8, 3)</b>"],
                ["Depth-limited search (limit 3)", "New states found at depths 1, 2, 3: 3, 9 and 18; the goal appears at depth 3"]],
               [42 * mm, W - 42 * mm], head_color=TEAL))

# ---------------------------------------------------------------- 7
S += section(7, "N-queens", "catalogue topic, not in the deck  ·  AIMA 3.2.1")
S.append(KeepTogether([queens(), P("Figure 7. One solution of 8-queens, and how the size of the search space depends on the formulation.", CAP)]))
S.append(table([["", "Incremental formulation", "Complete-state formulation"],
                ["Idea", "Start with an empty board; add one queen at a time", "Start with all 8 queens on the board; move them around"],
                ["States", "Arrangements of 0-8 queens (better: one per column, in the leftmost columns, none attacking)", "Arrangements of 8 queens, one per column"],
                ["Initial state", "Empty board", "Any arrangement (e.g. random)"],
                ["Actions", "Add a queen to an empty square (better: to a safe square in the leftmost empty column)", "Move a queen to another square in its column"],
                ["Goal test", "8 queens on the board, none attacked", "Same"],
                ["Cost", "Not relevant: only the final board matters", "Not relevant"],
                ["Size", "Naive ≈ 1.8 × 10^14; improved <b>2,057</b> states", "8^8 = 16,777,216 boards"],
                ["Searched with", "Depth-first search with backtracking (week 3)", "Local search such as hill climbing (week 4)"]],
               [26 * mm, (W - 26 * mm) / 2, (W - 26 * mm) / 2], head_color=NAVY))
S.append(Spacer(1, 6))
S.append(box("deeper", "Two kinds of problem", "In the 8-puzzle and Romania, <b>the path is the answer</b> (which moves, which roads). "
             "In N-queens, <b>only the final state matters</b>: nobody cares in which order the queens were placed. "
             "Path problems are solved by the systematic searches of weeks 3-4. For \"final state only\" problems you can use complete-state "
             "formulations and <b>local search</b>, which keeps one state and improves it, using very little memory."))

# ---------------------------------------------------------------- 8
S += section(8, "Methodology: state-space graph vs search tree", "slides 12-13")
S.append(box("def", "Problem solving as search on a graph (slide 12)", bullets([
    "<b>Nodes</b> = states. Specify the initial and goal states (the \"distinguished\" states).",
    "<b>Arcs</b> = transitions caused by actions (rules/operators), each with a cost.",
    "<b>Search</b> = find a path in the graph from the initial state to a goal state."])))
S.append(KeepTogether([graph_vs_tree(), P("Figure 8. The slide's 4-state graph and its search tree. Each tree node is a PATH from S, so loops make the tree infinite.", CAP)]))
S.append(table([["", "State-space graph", "Search tree"],
                ["A node is...", "a state, appearing <b>once</b>", "a path from the start: the same state can appear <b>many times</b>"],
                ["Size", "finite here (4 states)", "infinite here, because of the a ↔ b loop"],
                ["Built?", "rarely built in full (often far too big)", "built on the fly by the search algorithm"],
                ["Lesson", "", "\"Lots of repeated structure\": remember visited states (graph search, week 3)"]],
               [26 * mm, (W - 26 * mm) / 2, (W - 26 * mm) / 2], head_color=NAVY))
S.append(Spacer(1, 6))
S.append(box("tip", "Link to week 3", "TREE-SEARCH may revisit states forever on this graph. GRAPH-SEARCH adds an <b>explored set</b> and "
             "skips any child already in the frontier or the explored set, which makes the search finite. Both are on slides 14-15."))

# ---------------------------------------------------------------- 9
S += section(9, "Tutorial 1 worked (Q1-Q3)", "Tutorial1.pdf  ·  class answers  ·  all verified")
S.append(P("Q1. Two friends on the Romania map (AIMA Ex. 3.10)", H2))
S.append(P("<i>Each turn, both friends move at the same time to a neighbouring city. A turn takes as long as the slower of the two moves. "
           "They want to meet as quickly as possible.</i>", BODY))
S.append(table([["Part", "Model answer"],
                ["State", "The pair of cities (i, j), one per friend"],
                ["Initial state", "(home1, home2), e.g. (Arad, Bucharest)"],
                ["Actions", "Move to (i', j') with i' a neighbour of i and j' a neighbour of j"],
                ["Transition", "(i, j) → (i', j')"],
                ["Goal test", "i = j (they are in the same city)"],
                ["Step cost", "max(d(i, i'), d(j, j')): the slower friend decides"],
                ["Class example", "Turn 1: Arad→Sibiu (140), Bucharest→Pitesti (101): cost 140. Turn 2: both to Rimnicu Vilcea (80, 97): cost 97. "
                                  "Total <b>237</b>, which search confirms is optimal"]],
               [30 * mm, W - 30 * mm], head_color=TEAL))
S.append(Spacer(1, 4))
S.append(table([["Q1 part", "Answer and reason"],
                ["Which heuristics are admissible? (D = straight-line distance)",
                 "<b>D(i, j)/2 is admissible.</b> In a turn of cost c each friend travels at most c, so the gap shrinks by at most 2c; "
                 "meeting needs total cost ≥ D/2. <b>D and 2D are not</b>: with cities X-M-Y on a line, each road d/2, they meet at M in one "
                 "turn of cost d/2, but D = d overestimates."],
                ["Can a completely connected map have no solution?",
                 "<b>Yes.</b> Two cities joined by one road, one friend in each: every turn they swap and never meet."],
                ["Must some solution make a friend revisit a city?",
                 "<b>Yes.</b> Triangle A-B-C with a tail A-D-E-F, friends at A and F: the fastest meeting is A→B→C→A while F→E→D→A, "
                 "so one friend returns to A. No repeat-free solution exists (checked by exhaustive search)."]],
               [50 * mm, W - 50 * mm], head_color=NAVY))
S.append(P("Q2. Missionaries and cannibals", H2))
S.append(table([["Part", "Model answer"],
                ["State", "(M, C, B): missionaries and cannibals on the LEFT bank, and the boat side B " + ELEM + " {L, R}"],
                ["Initial / goal", "(3, 3, L) / (0, 0, R)"],
                ["Actions", "Carry M, C, MM, CC or MC across (the boat holds 1-2 people)"],
                ["Legal states", "On each bank, missionaries are 0 or not outnumbered: <b>20 legal states, 16 reachable</b>"],
                ["Cost / solution", "1 per crossing; the optimum is <b>11 crossings</b>"],
                ["One optimal path (M, C, boat on left?)", "(3,3,1) (3,1,0) (3,2,1) (3,0,0) (3,1,1) (1,1,0) (2,2,1) (0,2,0) (0,3,1) (0,1,0) (1,1,1) (0,0,0)"]],
               [38 * mm, W - 38 * mm], head_color=TEAL))
S.append(P("Q3. The robot in a maze", H2))
S.append(P("<i>The robot starts in the centre facing north. It can turn to face N, E, S or W, and can move forward until it stops before a wall.</i>", BODY))
S.append(KeepTogether([abstraction(), P("Figure 9. Three formulations of the same maze, each more abstract than the last.", CAP)]))
S += bullets(["<b>Q3.1</b> State = (x, y, heading); with n reachable positions there are <b>4n</b> states.",
              "<b>Q3.2</b> Turning only matters at junctions, so the state becomes (junction, heading): about <b>4k</b> states.",
              "<b>Q3.3</b> With the action \"go in direction d until the next turning point\", the heading is no longer needed: <b>k</b> states.",
              "<b>Q3.4</b> Simplifications already made, any three of: position is discretised; turning is instant and only to 4 headings; "
              "moves never fail and sensing is perfect; battery, time and speed are ignored; no other agents or moving obstacles."])
S.append(box("warn", "Wording slips on the tutorial sheet", bullets([
    "\"Path cost ... assigns a numeric cost to each path that <i>follows</i> the goal\" should read \"each path that <b>leads to</b> the goal\".",
    "\"The formulation the goal is based on AI agents\" is garbled: leave it out."])))

# ---------------------------------------------------------------- 10
S += section(10, "Past paper and exam technique", "class test, 3 Oct 2025, Q1(a) [6 marks]")
S.append(P("<i>A robot in a lab must push doors open in the direction shown (one-way doors). Locations A, B, C, D, E, F, G, H, J; the robot starts at A "
           "and must reach G. Formulate the problem: state space, actions, transition model Result(s, a), cost c(s, a, s'), initial state, goal state.</i>", BODY))
S.append(table([["Heading", "Model answer (1 mark each)"],
                ["1. State space", "The robot's location: {A, B, C, D, E, F, G, H, J}, 9 states"],
                ["2. Actions", "Go(y) for each location y reachable from the current one through a door pushed in its allowed direction"],
                ["3. Transition model", "Result(x, Go(y)) = y if a one-way link x → y exists; otherwise the action is not applicable"],
                ["4. Cost", "c(x, Go(y), y) = 1 per move (part (b) of the paper then gives distances on the arcs)"],
                ["5. Initial state", "At(A)"],
                ["6. Goal state", "At(G)"]],
               [34 * mm, W - 34 * mm], head_color=TEAL))
S.append(Spacer(1, 6))
S.append(box("exam", "Recipe for any formulation question", bullets([
    "<b>1. Write the state as a tuple</b> and say what each part means: (x, y) litres; (M, C, B); (i, j) cities.",
    "<b>2. Give the size</b> when you can: multiply the number of values of each part, and remove illegal or unreachable states if asked.",
    "<b>3. List the actions by name</b>, with their preconditions (\"Fill3 if x &lt; 3\").",
    "<b>4. Write the transition model</b> as Result(s, a) = s', with at least one concrete example.",
    "<b>5. Define the cost exactly</b>: per action, per km, per litre? Read the question.",
    "<b>6. Start and goal</b>: the goal may be a set of states or a test.",
    "<b>7. If asked for a solution</b>, give the action sequence and its path cost; say whether it is optimal."])))
S.append(box("tip", "Common ways to lose marks", bullets([
    "Describing the <b>problem</b> instead of the <b>state</b> (\"the state is the jugs\" instead of \"(x, y), litres in each jug\").",
    "Forgetting that the <b>8-puzzle actions move the blank</b>, not a tile.",
    "Calling a solution optimal without checking the cost (450 vs 418 km).",
    "Counting states without stating the model (elevator 21 vs 29)."])))

# ---------------------------------------------------------------- 11
S += section(11, "Revision questions", "cover the right-hand column and test yourself")
S.append(P("Fold the page along the answer column, or cover it. The middle column gives a hint. Tick the box when you can answer without looking.", BODY))
QA = [
    ("Name the six parts of a search-problem formulation.", "S, A, R, c, start, goal", "State space; Actions(s); transition model Result(s, a); step cost c(s, a, s'); start state; goal test."),
    ("What is a solution? What is an optimal solution?", "Sequence...", "A sequence of actions from the start state to a goal state. An optimal solution has the lowest path cost of all solutions."),
    ("Why does a planning agent require a transition model?", "Predict", "It chooses actions by predicting their consequences; Result(s, a) tells it which state each action leads to, so it can look ahead and check that a plan reaches the goal."),
    ("Give the four steps of a problem-solving agent.", "Goal ...", "Formulate the goal, formulate the problem, search for a solution, execute it."),
    ("Describe the spectrum of deliberativeness.", "Offline vs greedy", "From a complete, optimal plan computed offline and then executed, to a simple greedy plan executed at once and replanned when something goes wrong."),
    ("How many states does the class elevator model have, and why?", "10 × 2 + 1", "21: 10 floors × doors open/closed = 20, plus one \"moving\" state (doors closed)."),
    ("Classify the elevator (class answer).", "5 properties", "Single agent, discrete, static, deterministic, fully observable."),
    ("How many states in the class hopscotch model?", "2 × 10 × 10", "200: 2 players × 10 positions each (9 jumping squares + start) × 10 stone positions."),
    ("Formulate the 8-puzzle.", "Move the blank", "States: arrangements of tiles and blank; actions: move the blank U/D/L/R; Result swaps the blank with a neighbour; cost 1 per move; start and goal configurations."),
    ("How many 8-puzzle states are reachable, and why not 9!?", "Parity", "9!/2 = 181,440. Moves never change the parity of the inversion count, so the other half can never be reached."),
    ("Give Result and c for Arad to Sibiu.", "Slide 10", "Result(Arad, Go(Sibiu)) = Sibiu; c(Arad, Go(Sibiu), Sibiu) = 140."),
    ("Class route Arad to Bucharest vs the optimal route?", "450 vs ...", "Class: Arad-Sibiu-Fagaras-Bucharest = 450 (a valid solution). Optimal: Arad-Sibiu-Rimnicu Vilcea-Pitesti-Bucharest = 418."),
    ("Formulate the 3 L / 5 L jug problem.", "(x, y)", "State (x, y), x in 0-3, y in 0-5; start (0, 0); goal (2, 0) or (0, 2); actions fill, empty, pour (6); cost = litres drawn from the source."),
    ("Give the optimal jug solution and its cost.", "Fill the big one", "Fill5 (0, 5), Pour5→3 (3, 2), Empty3 (0, 2): 5 litres drawn, 3 actions."),
    ("12/8/3 jugs: how do you measure 1 litre?", "3 actions", "Fill12 (12, 0, 0); Pour12→8 (4, 8, 0); Pour12→3 (1, 8, 3)."),
    ("Incremental vs complete-state formulation of N-queens?", "Add vs move", "Incremental: start empty, add queens one at a time. Complete-state: all 8 on the board, move them. The improved incremental version has 2,057 states."),
    ("How many solutions does 8-queens have?", "Under 100", "92."),
    ("State-space graph vs search tree?", "Once vs many", "In the graph each state appears once; in the tree each node is a path, so a state can appear many times and loops make the tree infinite."),
    ("Atomic, factored and structured states: one example each.", "Label, variables, relations", "Atomic: Romania city. Factored: jug (x, y). Structured: objects and relations, as in logic."),
    ("What makes an abstraction valid? Useful?", "Expand / easier", "Valid: every abstract solution can be expanded into a real one. Useful: the abstract actions are easier than the original problem."),
    ("Formulate the two-friends problem.", "(i, j)", "State (i, j); actions move both to neighbours; goal i = j; step cost max(d(i, i'), d(j, j'))."),
    ("Which two-friends heuristic is admissible: D, D/2 or 2D?", "Both move", "D/2: each turn of cost c closes the gap by at most 2c. D and 2D can overestimate."),
    ("Formulate missionaries and cannibals. How many crossings are optimal?", "(M, C, B)", "State (M, C, B); actions carry M, C, MM, CC, MC; legal if missionaries are not outnumbered; optimum 11 crossings."),
    ("Robot maze: how does the state space shrink as you abstract?", "4n, 4k, k", "(x, y, heading): 4n; (junction, heading): about 4k; turning points only: k."),
    ("What does the standard search formulation assume about the environment?", "Easy side of D-SOAKED", "Fully observable, deterministic, known, static and discrete; otherwise you need belief states, contingency plans, learning or replanning."),
]
S.append(qa_table(QA))

# ---------------------------------------------------------------- 12
S += section(12, "Practice problems", "formulate first, then check the answers")
S.append(P("Write the six parts for each problem, count the states, and give a solution. These are not in the lecture.", BODY))
S += bullets(["<b>P1. Tower of Hanoi, 3 discs</b>: three pegs; move all discs from peg 1 to peg 3; never put a larger disc on a smaller one.",
              "<b>P2. Farmer, wolf, goat and cabbage</b>: the farmer's boat carries him and at most one item. Left alone, the wolf eats the goat and the goat eats the cabbage.",
              "<b>P3. Vacuum world</b> (AIMA): two squares, each clean or dirty; the robot can move Left, move Right or Suck.",
              "<b>P4.</b> Formulate a delivery robot on a campus map where some paths are one-way (as in the 2025 class test)."])
S.append(Spacer(1, 4))
S.append(table([["Problem", "Answer (verified by code where there are numbers)"],
                ["P1 Hanoi", f"State (p1, p2, p3) = the peg of each disc, p {ELEM} {{1, 2, 3}}: 3^3 = <b>27 states</b>. Actions: move the top disc of peg X to peg Y if it is smaller than Y's top disc. Cost 1 per move. Start (1, 1, 1), goal (3, 3, 3). Optimum <b>7 moves</b> (2^3 - 1)."],
                ["P2 Farmer", "State (F, W, G, C): the bank (L/R) of each: 2^4 = 16, of which <b>10 are legal</b> (never wolf+goat or goat+cabbage without the farmer). "
                              "Actions: farmer crosses alone or with one item on his bank. Optimum <b>7 crossings</b>: goat over, back, wolf over, goat back, cabbage over, back, goat over."],
                ["P3 Vacuum", "State (robot square, dirt in A, dirt in B): 2 × 2 × 2 = <b>8 states</b>. Actions Left, Right, Suck. Goal: both squares clean. Cost 1 per action."],
                ["P4 Robot", "As the class-test answer in section 10: state = location; actions Go(y) along allowed one-way links; Result(x, Go(y)) = y; cost per link; start and goal locations."]],
               [24 * mm, W - 24 * mm], head_color=TEAL))
S.append(Spacer(1, 6))
S.append(box("beyond", "Real-world problems with the same structure (AIMA 3.2.2)", bullets([
    "<b>Route finding</b>: GPS navigation and network packet routing (states = locations, cost = time or distance).",
    "<b>Touring problems</b>, such as the travelling salesperson: the state must also record <i>which cities have been visited</i>.",
    "<b>VLSI layout and robot navigation</b>: continuous spaces made discrete before searching.",
    "<b>Automatic assembly sequencing</b> and protein design: finding an order of operations that works."])))

# ---------------------------------------------------------------- 13
S += section(13, "One-page summary", "pin this up")
L = [P("<b>Problem-solving agent</b>", H3)] + bullets([
    "Formulate goal → formulate problem → search → execute.",
    "A planning agent needs a <b>transition model</b> to predict what actions do.",
    "Spectrum: optimal offline plan ↔ greedy plan + replanning."], s=SMALL) + \
    [P("<b>The six parts</b>", H3)] + bullets([
    "State space · Actions(s) · Result(s, a) · c(s, a, s') · start · goal test.",
    "Solution = action sequence to a goal; optimal = lowest path cost."], s=SMALL) + \
    [P("<b>Warm-ups (class answers)</b>", H3)] + bullets([
    "Elevator: 10 × 2 + 1 = <b>21</b>; single, discrete, static, deterministic, fully observable.",
    "Hopscotch: 2 × 10 × 10 = <b>200</b>; multi-agent, discrete, static, stochastic."], s=SMALL) + \
    [P("<b>Representation</b>", H3)] + bullets([
    "Atomic (city) · factored (x, y) · structured (relations).",
    "Abstraction: keep only what matters; valid + useful."], s=SMALL) + \
    [P("<b>Graph vs tree</b>", H3)] + bullets([
    "Graph: each state once. Tree: each node is a path; loops make it infinite, so remember visited states."], s=SMALL)
R = [P("<b>8-puzzle</b>", H3)] + bullets([
    "Move the <b>blank</b> U/D/L/R; cost 1 per move.",
    "9!/2 = <b>181,440</b> reachable (inversion parity). Lecture start: 5 moves."], s=SMALL) + \
    [P("<b>Romania</b>", H3)] + bullets([
    "State In(city); Go(c); cost = km.",
    "Class route <b>450</b> (valid) vs optimal <b>418</b> via Rimnicu Vilcea and Pitesti."], s=SMALL) + \
    [P("<b>Jugs</b>", H3)] + bullets([
    "3/5 L: (x, y), 6 actions, cost = <b>litres drawn</b>; Fill5, Pour5→3, Empty3 = 5 L.",
    "12/8/3 L: Fill12, Pour12→8, Pour12→3 = (1, 8, 3)."], s=SMALL) + \
    [P("<b>N-queens</b>", H3)] + bullets([
    "Incremental (add) vs complete-state (move). 10^14 → 2,057 states. 92 solutions."], s=SMALL) + \
    [P("<b>Tutorial 1</b>", H3)] + bullets([
    "Friends: (i, j), cost max(...), D/2 admissible, Arad/Bucharest 237.",
    "Missionaries: (M, C, B), 11 crossings. Maze: 4n → 4k → k."], s=SMALL) + \
    [P('<font color="#B83280"><b>The logic</b></font>', H3)] + bullets([
    "The formulation assumes the easy side of D-SOAKED; the cost function defines \"best\"; a smarter formulation shrinks the space."], s=SMALL)
S += [summary_table(L, R), Spacer(1, 10), template(), Spacer(1, 8)]
S.append(P("<b>Further reading.</b> Russell &amp; Norvig, <i>Artificial Intelligence: A Modern Approach</i>, 4th ed., Ch. 2 (2.4.7) and Ch. 3 (3.1-3.3) · "
           "UC Berkeley CS188, lecture 2 \"Search\" (ai.berkeley.edu) · Harvard CS50's <i>Introduction to AI with Python</i>, lecture 0 \"Search\" "
           "(cs50.harvard.edu/ai) · W. W. Johnson &amp; W. E. Story, \"Notes on the 15 puzzle\", <i>American Journal of Mathematics</i>, 1879 (the parity argument).", TINY))

doc.build(S)
print("wrote", OUT)
