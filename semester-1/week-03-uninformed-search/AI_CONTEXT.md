---
week: 3
semester: 1
topic: Search problem formulation, Uninformed Search
coverage: covered
sources: ["Lecture slides: AI_Search_I.pdf, slides 15-36 (B Durgahee 2026, 'Week 2 & 3')"]
readings: ["AIMA Ch 3.1-3.3", "IAI Ch 1"]
last_reviewed: 2026-12-12
---

# Week 3: AI context

## Status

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

## Verified facts (tools/verify_sources.py, section "LECTURE: Search I")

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
