---
week: 4
semester: 1
topic: Heuristic search (A*, Beam, greedy)
coverage: partial
sources: ["Lecture slides: AI_Search_II.pdf (B Durgahee 2026, 'Week 4: AI Search: Informed Search', 20 pp)", "Lecture slides: AI_Dist_measures.pdf (A* recap and grid heuristics; filed under week 6)", "Tutorial: Tutorial1.pdf ('TUTORIAL 1: Search Problem Formulation, SEARCH STRATEGIES', 4 pp), Q1.2, Q4.1-3, Q4.10 (A*, greedy)", "Class notebook: Artificial_Intelligence__260922_100935.pdf (291 pp: the lecturer's decks for weeks 1-6 with the user's handwritten class annotations, Tutorial 1, Tutorial 1a and a minimax tutorial), pp. 115-137", "Past paper: AI_test1_25.26.pdf (class test, semester 1, 3 Oct 2025, 1 hour, 40 marks), Q1(b)(ii)", "Past paper: AI_25-26.pdf (final exam, 20 May 2026, 3 hours, 100 marks), Q1(a)"]
readings: ["AIMA Ch 3.5-3.6"]
last_reviewed: 2026-12-15
---

# Week 4: AI context

## Status

**Notes generated (2026-12-15):** `Week04_Heuristic_Search_Revision.pdf` (18 pages), built by
`tools/notes/build_week04_pdf.py`. Every trace table (pop, children, frontier and explored set)
comes from the builder's own greedy/A*/UCS code and is asserted against the verified results.
It fills these gaps:
- beam search (k = 1 fails and k = 2 finds A-D-H-G 11 on the class-test graph);
- consistency, with a table of which lecture heuristics are consistent;
- the four-line optimality proof;
- heuristic design by relaxation, dominance, and a nodes-expanded table for the 8-puzzle;
- Dijkstra and the nearest-neighbour TSP greedy (28 vs the optimal 26);
- the full Romania A* trace (418);
- local search (hill climbing on 8-queens solves 15.2%);
- 26 revision questions and a practice graph with answers.

The numbers are checked in `tools/verify_sources.py`, section "WEEK 4 NOTES".

The lecturer's "Week 4" deck covers this week; the numbering matches the catalogue. It
covers:

- uninformed vs informed search;
- heuristics (Manhattan distance on a Pacman maze);
- best-first and greedy search on Romania with the SLD table;
- a greedy class exercise;
- A* (f = g + h), the "UCS + greedy" comparison on the Grenager example, and the A*
  pseudocode;
- an A* exercise on an a–z graph;
- an "Is A* optimal?" counterexample and admissibility;
- applications;
- an 8-puzzle A* exam question with misplaced tiles.

All exercises were solved by code and every heuristic checked for admissibility.

Missing from the deck: **beam search** (named in the catalogue), consistency, a proof of
optimality, heuristic design and dominance, and the greedy single-source shortest-path /
TSP outcome.

## Syllabus requirements vs coverage

- [partial] Apply graph search to illustrate a greedy strategy on a single-source
  shortest-path problem (e.g. TSP). Greedy best-first search is covered; Dijkstra and a
  TSP greedy (nearest neighbour) are not.
- [partial] Select and implement an informed search algorithm (A*, Beam) after designing a
  heuristic. A* is covered in full with pseudocode; **beam search is missing**; heuristic
  design is covered only as examples (Manhattan, SLD, misplaced tiles).
- [partial] Compare searches by solution cost and nodes expanded. The Grenager slide
  contrasts UCS, greedy and A*, and the class exercise shows greedy's non-optimality
  (verified below). There is no nodes-expanded table.
- [covered] Understand admissibility. 0 ≤ h(n) ≤ h*(n), with the S/A/G counterexample.
  [missing] Consistency.

## Source material received

1. **Uninformed vs informed**:
   - Uninformed search can solve any problem but is "too inefficient in practice".
   - Informed search uses problem-specific knowledge.
   - The informed methods are heuristic (best-first) search, comprising greedy and A*.
2. **Heuristic**: a function estimating how close a state is to a goal, designed for a
   particular problem.
   - Examples: Manhattan and Euclidean distance on the Pacman maze (10 + 5 vs 11.2).
3. **Best-first search** uses an evaluation function to pick the most desirable node.
   - Romania map with the h_SLD table to Bucharest: Arad 366, Bucharest 0, Craiova 160,
     Drobeta 242, Eforie 161, Fagaras 176, Giurgiu 77, Hirsova 151, Iasi 226, Lugoj 244,
     Mehadia 241, Neamt 234, Oradea 380, Pitesti 100, Rimnicu Vilcea 193, Sibiu 253,
     Timisoara 329, Urziceni 80, Vaslui 199, Zerind 374.
4. **Greedy search** expands the node that appears closest to the goal (lowest h).
   - Problem 1: it follows long, winding roads.
   - Problem 2: it takes a bad h literally.
5. **Class exercise (greedy)**:
   - Undirected graph: a–b 100, a–f 120, b–c 80, b–d 90, b–e 70, c–i 145, d–h 80,
     e–h 80, f–g 50, g–i 250, h–i 60.
   - Heuristic v: a 300, b 195, c 120, d 123, e 125, f 260, g 235, h 55, i 0.
   - Task: start a, goal i; build the greedy tree with costs.
6. **A***: f(n) = g(n) + h(n), with admissible h (h ≤ h*, h ≥ 0, h(goal) = 0). h_SLD never
   overestimates.
   - "UCS orders by backward cost g; greedy by forward cost h; A* by their sum."
   - Grenager example: S→a 1, a→b 1, b→c 1, a→d 3, a→e 8, e→d 1, d→G 2, with h(S) 6,
     a 5, b 6, c 7, d 2, e 1, G 0.
7. **A* pseudocode**: GRAPH_SEARCH with a priority queue on f, the start pushed with
   f = 0 + h(S), and "replace the frontier node if the child has lower f".
8. **A* exercise**:
   - Undirected graph: a–b 9, a–c 4, a–d 7, b–e 11, c–e 17, c–f 12, d–f 14, e–z 5, f–z 9.
   - h: a 21, b 14, c 18, d 18, e 5, f 8, z 0.
   - Task: the shortest path from a to z.
9. **Is A* optimal?** With S→A 1, A→G 3, S→G 5 and h(S) = 7, h(A) = 6, h(G) = 0, A*
   returns the cost-5 path. "Actual bad goal cost < estimated good goal cost."
10. **Admissible heuristic**: 0 ≤ h(n) ≤ h*(n). "Coming up with admissible heuristics is
    most of what's involved in using A* in practice." Example: h(A) = 4 against a true
    cost of 1 + 3.
11. **Applications**: path planning, resource planning, robot motion planning, language
    analysis, games, machine translation, speech recognition.
12. **Exam-style 8-puzzle**:
    - Start 2 8 3 / 1 6 4 / 7 ■ 5; goal 1 2 3 / 8 ■ 4 / 7 6 5.
    - g = depth, h = the number of misplaced tiles.
    - Task: complete the A* tree, labelling states alphabetically from left to right.

**Tutorial1.pdf, heuristic-search parts.**
- 4.2: a heuristic h(n) estimates the cost of the cheapest path from n to a goal.
- 4.3: h is admissible when h(n) ≤ h*(n) for every n: it never overestimates.
- Q1.2 (two friends): D(i, j)/2 is admissible; D(i, j) and 2·D(i, j) are not (worked
  in week 2).
- Q4.10: run A* and greedy on the week-3 graph (S→A 3, S→B 1, S→C 8, A→D 3, A→E 7,
  A→G 15, B→G 20, C→G 5; h: S 8, A 8, B 4, C 3, D ∞, E ∞, G 0).

**Class notebook (pp. 115-137)**:
- Greedy search on Romania from Arad (p. 125), "always take the shortest h": Arad (366) →
  Sibiu (253) → Fagaras (176) → Bucharest (0), as in AIMA.
- The class exercise greedy tree (p. 128) is unfinished and marked "check later". Use the
  verified answer below (a-b-c-i, cost 325).
- "Is A* optimal?" (p. 134) is the standard S-A-G vs S-G (5) example; h(A) = 6 is not
  admissible.

### Past paper: class test 3 Oct 2025, Q1(b)(ii) A* [8 marks]

The graph is the same as in week 3's BFS question. The heuristics are:
h: A 7, B 5, C 9, D 6, E 3, F 5, G 0, H 3, J 4.

Trace (f = g + h):
1. Expand A(7). Add B 2+5=7, C 3+9=12, D 4+6=10.
2. Expand B(7). Add E 4+3=7, F 5+5=10.
3. Expand E(7). It has no successors.
4. D(10) and F(10) tie. Take D (alphabetical). Add H 8+3=11.
5. Expand F(10). Its successor D now has g=7, worse than the stored 4, so it is discarded.
6. Expand H(11). Add G 11+0=11.
7. Pop G(11), since 11 < C(12). Stop.

**Path A-D-H-G, cost 11.** UCS gives the same result.

h is admissible and consistent. The true costs to G are A 11, B 12, C 11, D 7, F 9, H 3,
J 4; E cannot reach G. E's h = 3 lures A* into one wasted expansion.

### Past paper: final exam 20 May 2026, Q1(a) A* 8-puzzle [10 marks]

The start state is 283/164/7_5 and the goal is 123/8_4/765. This is the same pair as the
Search II lecture example. g = depth and h = misplaced tiles. The paper gives the tree to
depth 1:
- B (blank moved left): f = 1+5 = 6.
- C (blank up): f = 1+3 = 4.
- D (blank right): f = 1+5 = 6.

Candidates complete it with alphabetical labels. Verified trace (children left to right
in the paper's order: blank L, U, R, D; no move back to the parent):
1. Expand A(4). Its children are B(6), C(4), D(6).
2. Expand C(4) (283/1_4/765). Its children are:
   - E: 283/_14/765, f = 2+3 = 5.
   - F: 2_3/184/765, f = 2+3 = 5.
   - G: 283/14_/765, f = 2+4 = 6.
3. E and F tie at 5; E has the earlier label. Expanding E gives _83/214/765 (6) and
   283/714/_65 (7). That expansion is wasted.
4. Expand F(5). Children: J: _23/184/765 (5) and K: 23_/184/765 (7).
5. Expand J(5). Child L: 123/_84/765 (5).
6. Expand L(5). Child M: 123/8_4/765 (5), the goal. N: 123/784/_65 (7).
7. Pop M. Goal reached.

**Solution: blank Up, Up, Left, Down, Right; 5 moves; cost 5.** Every node on the
solution path has f = 5. Taking F before E is also correct and saves one expansion.
Exact letters depend on the labelling, so show the states and the f values.

Verified in `tools/verify_sources.py`, section "FINAL EXAM, 20 May 2026".

## Verified facts (tools/verify_sources.py, section "LECTURE: Search II")

**Tutorial 1 Q4.10** (section "TUTORIAL 1 Q4.10"):
- h* = S 13, A 15, B 20, C 5, D ∞, E ∞, G 0. The heuristic is **admissible**.
- **A***: pops S(f 8), B(5), A(11), C(11), G(13).
  - A and C tie at 11; A goes first in alphabetical order.
  - A generates G with f = 18; C generates G with f = 13, which replaces it.
  - Path S-C-G, cost **13**: optimal, as admissibility guarantees.
- **Greedy**: pops S(h 8), C(3), G(0). Path S-C-G, cost 13. Here greedy happens to be
  optimal, with only 3 pops.
- D and E have h = ∞ (dead ends), so A* never pops them.

| Problem | Result |
|---|---|
| Class exercise, greedy | expands a(300), b(195), c(120), i(0). Path **a-b-c-i, cost 325**. Greedy is not optimal here |
| Class exercise, A* | path **a-b-e-h-i, cost 310** (the optimum). Expansion: a(300), b(295), e(295), c(300), h(305), i(310) |
| Class exercise, v admissible? | yes. True costs to i: a 310, b 210, c 145, d 140, e 140, f 300, g 250, h 60 |
| A* exercise a→z | optimal cost **25**, with **two optimal paths**: a-c-f-z and a-b-e-z. Pops: a(21), c(22), b(23), f(24), then a three-way tie at 25 (d, e, z). The path returned depends on tie-breaking |
| A* exercise, h admissible? | yes. True costs: a 25, b 16, c 21, d 23, e 5, f 9 |
| Grenager example | A* and UCS both find **S-a-d-G, cost 6** |
| Grenager example, greedy | prefers e (h = 1) over d (h = 2). Whether it then returns S-a-d-G (6) or S-a-e-d-G (**12**) depends on tie-breaking between the two frontier copies of d (both h = 2). The slide's tree shows the cost-12 branch; that is the intended lesson |
| "Is A* optimal?" | A* returns S-G, cost 5; the optimum is S-A-G, cost 4. h(A) = 6 > h*(A) = 3, so h is inadmissible |
| 8-puzzle | h(start) = 4 (tiles 2, 8, 1 and 6 are misplaced). A* solves it at **depth 5**, moving the blank Up, Up, Left, Down, Right, after expanding 6 nodes |

## Errors and inconsistencies in the source

- **2026 exam Q1(a)** defines h(x) as counting "how many states are displaced from the
  current state". It means the number of tiles out of place relative to the **goal**, with
  the blank not counted; the paper's own h values (A 4, B 5, C 3, D 5) confirm this.

- **Manhattan formula typo**: "|x1 − x2|) + |y1 − y2|" has a stray ")".
- The two Romania slides are titled "Euclidean distance" and "Straight-line distance"; they
  are the same table.
- The **A* exercise has two equally short paths (25)**, which the slide does not mention.
  State the tie-breaking rule in an answer.
- The 8-puzzle question says "count how many **states** are displaced"; it means
  **tiles**. Do not count the blank.

## Gaps to fill

1. **Beam search** (catalogue): keep the k best nodes per level; it is incomplete and not
   optimal.
2. **Consistency**: h(n) ≤ c(n, a, n′) + h(n′). Consistency implies admissibility. Graph
   search needs consistency for optimality.
3. Heuristic design: relaxed problems, dominance (Manhattan dominates misplaced tiles for
   the 8-puzzle), and effective branching factor.
4. Greedy algorithms for single-source shortest path and the TSP (Dijkstra; nearest
   neighbour). These are named in the catalogue outcome.
5. A* on Romania from Arad to Bucharest, as a g/h/f table. The SLD table is given, so it
   can be verified with code before writing.
6. Hill climbing, simulated annealing and genetic algorithms (self-learning: stochastic
   search).

## Exam conventions and pitfalls

- **Past papers**: A* appears in both the 2025 class test (graph, 8 marks) and the 2026
  exam (8-puzzle, 10 marks). Markers want each expansion with g, h and f. Ties need a
  stated rule. The final answer is the path and its cost.

- For A*, tabulate each node with g, h and f, and the frontier after each expansion.
- Show replacements (a cheaper path to a frontier node).
- Stop when the goal is **popped**, not when it is generated.
- Greedy uses h only; say explicitly that greedy is not optimal and give the cost
  difference (325 vs 310 in the class exercise).
- State the tie-breaking rule. The A* exercise has a three-way tie at f = 25.
- For the 8-puzzle, label states A, B, C… left to right, write g + h = f under each, and
  do not count the blank as a misplaced tile.

## Guidance for note generation

Follow the deck. Present the class-exercise graph solved twice, greedy then A*, to show the
difference. Include the A* exercise with the tie noted, and the full 8-puzzle A* tree
(depth 5). Add sections on beam search and consistency, since the catalogue names them.
Distance heuristics are covered in more depth in week 6 (AI_Dist_measures).

Use Tutorial 1 Q4.10 for an A* table (node, g, h, f, h*) and a greedy table on the same
graph. Contrast them with week 3's DFS, BFS and UCS results.
