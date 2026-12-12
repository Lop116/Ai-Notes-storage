---
week: 4
semester: 1
topic: Informed Search: Heuristic graph search
coverage: missing
sources: []
readings: ["AIMA Ch 3.5 & 3.6"]
last_reviewed: 2026-12-12
---

# Week 4: AI context

## Status

No source material has been received for this week yet. Everything below is a plan: the catalogue requirements, related material already in the repo, and what needs a source.

## Syllabus requirements vs coverage

- [missing] Apply graph search to illustrate a greedy strategy on a single-source shortest-path problem (e.g. TSP).
- [missing] Select and implement an informed search algorithm (A*, Beam) after designing a heuristic (e.g. 2D gridworld, Pacman).
- [missing] Compare searches by solution cost, nodes expanded, etc.
- [missing] Understand admissibility (and consistency) of heuristics.

## Source material received

None yet for this week.

Related material from other weeks:

- The week 6 lecture deck (AI_Dist_measures.pdf) opens with an A* recap: f(n) = g(n) + h(n),
  and reweighting g or h trades a perfect path for a good one.
- The same deck covers the grid heuristics: Manhattan (L1) for 4-direction movement and
  diagonal/Chebyshev (L∞) for 8-direction movement.
- It also states the metric axioms. Reuse its verified distance examples, for instance
  (2, 7) to (6, 4): L1 = 7, L2 = 5, L∞ = 4.

## Verified facts

None yet. Add a section to `tools/verify_sources.py` for every number you write in the notes.

## Errors and inconsistencies in the source

Not applicable yet.

## Gaps to fill

1. Greedy best-first search, A* (f = g + h), beam search, and optionally hill climbing and simulated annealing (self-learning: stochastic search and genetic algorithms).
2. Admissible vs consistent heuristics, and proof sketches of A*'s optimality.
3. Designing heuristics: Manhattan and Euclidean distance, misplaced tiles, relaxed problems, dominance.
4. Dijkstra and uniform-cost search as the greedy single-source shortest-path baseline; a TSP nearest-neighbour heuristic.
5. Worked A* trace with a g/h/f table on the Romania map or a gridworld; a table comparing nodes expanded.
6. Genetic algorithms (self-learning): representation, fitness, selection, crossover, mutation.

## Guidance for note generation

A* traces are classic exam material. Verify every trace with code. This week's material feeds Assignment 1 (due week 10).
When the user sends material for this week, update the front matter (`sources`, `coverage`) and every section of this file before writing notes.
