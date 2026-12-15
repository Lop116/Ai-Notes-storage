---
week: 3
semester: 1
topic: Search problem formulation, Uninformed Search
coverage: covered
sources: ["Lecture slides: AI_Search_I.pdf, slides 15-36 (B Durgahee 2026, 'Week 2 & 3')", "Tutorial: Tutorial1.pdf ('TUTORIAL 1: Search Problem Formulation, SEARCH STRATEGIES', 4 pp), Q4.1, Q4.4-6, Q4.9, Q4.10 (DFS, BFS, UCS)", "Tutorial: Tutorial_1a.pdf ('AI Search', 1 p; Q1 graph BFS/UCS/DFS)", "Class notebook: Artificial_Intelligence__260922_100935.pdf (291 pp: the lecturer's decks for weeks 1-6 with the user's handwritten class annotations, Tutorial 1, Tutorial 1a and a minimax tutorial), pp. 84-114, 183-185", "Past paper: AI_test1_25.26.pdf (class test, semester 1, 3 Oct 2025, 1 hour, 40 marks), Q1(b)(i)"]
readings: ["AIMA Ch 3.1-3.3", "IAI Ch 1"]
last_reviewed: 2026-12-15
---

# Week 3: AI context

## Status

**Notes generated (2026-12-15):** `Week03_Uninformed_Search_Revision.pdf` (18 pages), built by
`tools/notes/build_week03_pdf.py`. Every trace table (frontier and explored set at each pop) is
produced by the builder's own search code and asserted against the verified results below. It
fills these gaps:
- depth-limited search;
- bidirectional search, with the Tutorial 1 Q4.9 answers;
- the full comparison table (AIMA Fig. 3.15);
- "when does BFS beat DFS";
- the 3-puzzle BFS tree;
- a Python implementation (the same code that made the traces).

It also adds a practice graph with answers: BFS and DFS give S-A-C-G (13); UCS gives
S-A-B-C-D-G (7). Its pink "Go deeper" boxes cover:
- why graph search remembers states;
- exponential growth (b = 10);
- when to test for the goal;
- why IDS is cheap (123,450 vs 111,110);
- why UCS must test on pop (the class example: 11 vs 10);
- UCS as Dijkstra's algorithm, and why it needs non-negative costs.

The new numbers are checked in the "WEEK 3 NOTES" section of `tools/verify_sources.py`.

Covered by the second half of the lecturer's "Week 2 & 3" deck:

- TREE_SEARCH and GRAPH_SEARCH pseudocode;
- BFS (FIFO queue) and DFS (LIFO stack), each with a walk-through graph and exercises;
- properties (complete, optimal, time, space);
- depth-first iterative deepening (DFID);
- UCS, with pseudocode, a walk-through and an exercise.

The walk-throughs and exercises are mostly unanswered graphs. All of them were solved by
code (below). The DFS solution tree on the slide matches the computed expansion. Missing:
depth-limited search as an algorithm (it is mentioned only), bidirectional search, and
formal complexity in d and C*.

## Syllabus requirements vs coverage

- [covered] Select and implement an appropriate uninformed search algorithm. The deck
  covers BFS, DFS, DFID and UCS, with pseudocode and traces. Implementation in code is not
  shown; the Pacman reference is missing.

## Source material received

1. **TREE_SEARCH**: the frontier is a "specific work list" (stack, queue or priority queue).
   Pop a node; if it is a goal, return it; otherwise add its children.
   **GRAPH_SEARCH** adds an explored set: add a child only if its state is in neither the
   frontier nor the explored set. "The frontier separates explored from never-seen states"
   (AIMA Fig 3.8 and 3.9).
2. **Uninformed (blind, brute-force) search** uses no problem knowledge and works the same
   on every problem. BFS uses a FIFO queue; DFS uses a LIFO stack.
3. **Walk-through graph** (start A, goal G): A→B, A→E, A→C; B→E, B→D; E→D; C→F, C→G.
   Used for both BFS and DFS.
4. **BFS exercise, a 2×2 "3-puzzle"**: start [■ 1 / 3 2], goal [1 2 / 3 ■]. Draw the tree,
   the fringe and the visited set at each step; label the states A, B, C…; give the path.
5. **BFS and DFS exercises on the S-graph** (start S, goal G; edges S→d, S→e, S→p;
   d→b, c, e; b→a; c→a; e→h, r; h→p, q; p→q; r→f; f→c, G; a dashed q–r line). The DFS
   solution slide shows the full search tree with the path S-d-e-r-f-G highlighted.
6. **BFS vs DFS**: "When will each outperform the other?" (unanswered).
7. **Properties**:
   - b is the branching factor and m the maximum depth; the tree has 1 + b + … + b^m =
     O(b^m) nodes.
   - DFS: time O(b^m); space O(bm); complete only if the state space is finite and cycles
     are prevented; not optimal ("leftmost" solution).
   - BFS (s is the depth of the shallowest solution): time O(b^s); space O(b^s); complete;
     optimal only when all costs are equal.
8. **DFID**: run DFS with depth cutoff 0, 1, 2, … until a solution is found. It has DFS's
   linear memory and finds a goal of minimal depth.
   - Example tree: A → B(5), C(4), D(3); B→E(2); C→F(2), G(1); G→I(3); D→H(4);
     H→J(4), K(2). The goal is I. "Show the order of nodes visited."
9. **UCS**: expands the lowest path cost g(n). Costs must never decrease along a path (no
   negative costs).
   - The pseudocode is GRAPH_SEARCH with a priority queue, plus "if the child is already in
     the frontier with a higher cost, replace it".
   - Walk-through graph: S→A 1, A→C 2, C→D 4, S→B 4, B→D 1, D→G 3.
   - Exercise: the S-graph with costs START→d 3, START→e 9, START→p 1, d→b 1, d→c 8,
     d→e 2, b→a 2, c→a 2, e→h 8, e→r 2, h→p 4, h→q 4, p→q 15, r→f 2, f→c 3, f→GOAL 2.
   - Issues: UCS explores increasing cost contours. It is complete and optimal, but
     explores in every direction with no information about where the goal is.

**Tutorial1.pdf, Q4 (search concepts and a worked graph).** The graph used in Q4.10:
- arcs S→A 3, S→B 1, S→C 8, A→D 3, A→E 7, A→G 15, B→G 20, C→G 5;
- h: S 8, A 8, B 4, C 3, D ∞, E ∞, G 0;
- for every expanded node, show the node, g(n), h(n), f(n) and h*(n) (the true cost to G).

Model answers to the uninformed parts:
- 4.1: uninformed search uses only the problem definition (g and the goal test);
  informed search also uses a heuristic h(n), an estimate of the cost to the goal.
- 4.4: BFS expands the shallowest unexpanded node (FIFO queue). DFS expands the deepest
  (LIFO stack).
- 4.5:
  - BFS is complete if b is finite. It is optimal when every step costs the same, because
    it finds the shallowest goal first.
  - DFS can follow an infinite or very deep branch forever, so it is not complete. It
    returns the first goal it reaches, not the cheapest, so it is not optimal.
- 4.6: depth-limited search keeps DFS's small memory but cuts off infinite paths at depth
  ℓ. Repeating it with ℓ = 0, 1, 2, … gives iterative deepening (DFID).
- 4.9: problems for bidirectional search, any three of:
  - the goal is implicit or there are many goals (e.g. "any checkmate");
  - predecessors are hard to compute (actions not reversible);
  - the backward branching factor is high;
  - checking whether the frontiers meet needs memory, since one frontier is kept in
    full.

**How to treat class annotations.** They are the user's own handwriting from class. They
usually record the lecturer's spoken answers, so prefer them to model answers that were
only assumed. Correct them where a check below shows an error.

**Tutorial_1a.pdf, Q1.** Search from A to the goal L with repeated states eliminated.
Directed arcs (cost):
- A→B 1, A→E 3, A→F 3;
- B→C 1, C→D 1, D→B 1;
- E→A 1, E→F 2, E→G 4;
- F→H 1;
- G→F 3, G→I 1, G→L 3;
- H→G 2, H→I 2;
- L→E 2, L→I 1.

The tasks: (1) BFS, (2) UCS and (3) DFS, each with elimination of repeated states. The
answers are under Verified facts.

**Class notebook, search pages:**
- BFS and DFS walk-throughs (pp. 92-95) on the A-graph give the same traces as the
  verified ones below. The rule written in class: "whatever you expand, you remove; new
  children go at the end of the list (FIFO)".
- 3-puzzle BFS (p. 96): the class tree labels moves by the **tile** that moves ("left",
  "up"). The verified trace below names the **blank's** move (Right, Down). It is the same
  solution in 2 moves. In class: "no need to expand more since the goal was reached".
- UCS walk-through (p. 109) matches the verified one (S-B-D-G, cost 8).
- **Extra class UCS example (p. 110)**: S→A 1, S→B 5, S→C 15, A→G 10, B→G 5, C→G 5.
  Answer **10 via S-B-G**. S-A-G costs 11 and is beaten even though A is expanded first.
- DFID (p. 106): "do depth 0, then depth 1, … do depth until reach".
- The class trace of Tutorial 1a BFS (pp. 184-185) expands A's children in the order
  B, F, E and keeps duplicate nodes (A2, F2, E2). That is not "elimination of repeated
  states". Use the verified trace.

### Past paper: class test 3 Oct 2025, Q1(b)(i) BFS [5 marks]

The graph is directed, read from the 300-dpi scan. Its arcs are:
A→B 2, A→C 3, A→D 4, B→E 2, B→F 3, C→J 7, D→H 4, F→D 2, H→G 3, J→G 4.
Start A, goal G. E is a dead end.

The question asks for the expansion order, the path and the assumptions. **State the
assumptions**: alphabetical child order, graph search (no repeated states), goal tested
when popped.

- Expanded: A B C D E F J H, then G is popped. Path **A-C-J-G**, cost 14 (3 steps).
- With the goal tested on generation instead, the expansions stop at A B C D E F J; the
  path is the same.
- BFS is optimal in steps, not in cost. A-D-H-G is also 3 steps but costs 11, the true
  optimum (see A* in week 4). Saying so earns the "assumptions/comment" marks.

Verified in `tools/verify_sources.py`, section "CLASS TEST 1, 3 Oct 2025".

## Verified facts (tools/verify_sources.py, section "LECTURE: Search I")

**Tutorial 1a Q1** (section "TUTORIAL 1a Q1"). Alphabetical children, goal tested on
pop, a state skipped if already expanded or on the frontier:
- **BFS**: expands A B E F C G H D I L. Path **A-E-G-L**, cost 10 (the fewest arcs).
- **UCS**: expands A(0) B(1) C(2) D(3) E(3) F(3) H(4) G(6) I(6) L(9). Path
  **A-F-H-G-L**, cost **9** (optimal).
  - G is first reached via E (cost 7) and later replaced by the cheaper route via H
    (cost 6).
- **DFS**: expands A B C D E G I L. Path A-E-G-L, cost 10.
  - It first dives into the B-C-D loop, where D→B is a repeated state, then backtracks.
- Class UCS example: cost 10 via S-B-G (expanded S, A, B, G).

**Tutorial 1 Q4.10** (section "TUTORIAL 1 Q4.10"). Lecturer's convention: alphabetical
children, goal tested on pop.
- h*: S 13, A 15, B 20, C 5, D ∞, E ∞, G 0.
- **DFS**: pops S, A, D, E, G. Path S-A-G, cost **18**.
- **BFS**: pops S, A, B, C, D, E, G. Path S-A-G, cost **18**.
- **UCS**: pops S(0), B(1), A(3), D(6), C(8), E(10), G(13). Path S-C-G, cost **13**
  (optimal).
- BFS and DFS ignore cost, so both return the 18 path. UCS finds the optimum 13 because
  it expands by g.
- With goal-test-on-generation (AIMA's BFS), BFS would stop when A generates G, giving the
  same path.
- f(n) is not defined for DFS, BFS or UCS (UCS uses g as its priority). Still fill in the
  g and h columns as the sheet asks.

All traces use alphabetical child order (left to right) and test for the goal when a node
is popped.

| Problem | Result |
|---|---|
| S-graph, DFS tree search | expands S d b a c a e h p q q r f c a G (16 nodes); path **S-d-e-r-f-G**. This matches the slide's highlighted tree |
| S-graph, BFS tree search | 23 nodes expanded; path **S-e-r-f-G** (the shallowest: 4 edges) |
| A-graph, BFS | A B C E D E F G; path A-C-G |
| A-graph, DFS | A B D E D C F G; path A-C-G |
| 3-puzzle BFS (graph search, blank moves U, D, L, R) | popped: start, [3 1/■ 2], [1 ■/3 2], [3 1/2 ■], goal. Moves: blank Right, then Down (depth 2) |
| DFID | limit 0: A; limit 1: A B C D; limit 2: A B E C F G D H; limit 3: A B E C F G **I** (goal) |
| UCS walk-through | pop order S0, A1, C3, B4, D5 (D was replaced: 7 → 5), G8; path **S-B-D-G, cost 8** |
| UCS exercise | pop order S0, p1, d3, b4, e5, a6, r7, f9, G11; path **START-d-e-r-f-GOAL, cost 11** |

## Errors and inconsistencies in the source

**Tutorial 1:** Q4.10 asks for f(n) at every step for DFS and BFS as well, where it
has no role. Show f only for A* and greedy (week 4), or note "not used".

- The deck title says "Informed Search"; the content is uninformed search.
- "The hard part about DLS is picking a good limit" refers to depth-limited search, which
  is never defined. Define it before DFID.
- The DFID example's edge costs are irrelevant to iterative deepening, which ignores costs.
  Say so; they are a distractor, or reuse the tree for UCS.
- The BFS slide says "Search takes time O(bs)"; read this as O(b^s). The superscripts were
  lost in extraction, so write them as exponents.

## Gaps to fill

1. Depth-limited search as an algorithm, bidirectional search, and a comparison table of
   all the algorithms (complete, optimal, time, space) in terms of b, d, m and C*/ε
   (self-learning: the complexity of graph search).
2. Answers to "when does BFS beat DFS, and vice versa":
   - BFS wins for shallow goals or infinite or very deep trees.
   - DFS wins for memory, or when there are many deep goals.
3. Python implementations (the catalogue mentions Pacman and tic-tac-toe); the lecture
   shows no code.
4. A full BFS tree for the 3-puzzle, with the fringe and visited set at each step, as the
   exercise demands.

## Exam conventions and pitfalls

- State the child-ordering convention (alphabetical, or left to right as drawn) and
  whether this is tree search or graph search. The expansion order depends on both.
- Show the frontier (fringe) and the explored (visited) set at every step.
- In UCS, show the replacement when a cheaper path to a frontier node is found (D: 7 → 5).
- Test for the goal **when a node is popped**, which is what the lecturer's pseudocode
  does. Testing when generated gives different traces.

## Guidance for note generation

Use the lecturer's S-graph for BFS, DFS and UCS so the results can be compared: DFS finds
S-d-e-r-f-G, BFS finds S-e-r-f-G, and UCS finds the cost-11 path. Draw each search tree.
Put the properties into a table. Link back to week 2 for formulation and forward to week 4
for informed search.

Use Tutorial 1 Q4.10 as the comparison exercise across DFS, BFS and UCS, then continue
the same graph with A* and greedy in week 4.

Use Tutorial 1a Q1 as the "same graph, three strategies" exercise. Show that BFS and DFS
return A-E-G-L (cost 10) while UCS returns A-F-H-G-L (cost 9). Add the class UCS example
(answer 10) as a short warm-up.
