---
week: 3
semester: 1
topic: Search problem formulation, Uninformed Search
coverage: missing
sources: []
readings: ["AIMA Ch 3.1-3.3", "IAI Ch 1"]
last_reviewed: 2026-12-12
---

# Week 3: AI context

## Status

No source material has been received for this week yet. Everything below is a plan: the catalogue requirements, related material already in the repo, and what needs a source.

## Syllabus requirements vs coverage

- [missing] Select and implement an appropriate uninformed search algorithm (e.g. tic-tac-toe, Pacman).

## Source material received

None yet.

## Verified facts

None yet. Add a section to `tools/verify_sources.py` for every number you write in the notes.

## Errors and inconsistencies in the source

Not applicable yet.

## Gaps to fill

1. Tree search vs graph search (the explored set).
2. BFS, DFS, uniform-cost search, depth-limited search, iterative deepening, bidirectional search.
3. Completeness, optimality, and time/space complexity in terms of b, d, m and C* (self-learning lists 'space and time complexity of graph search algorithms').
4. Hand-traced examples: the order nodes are expanded and the frontier contents at each step, for each algorithm on one small graph.
5. Python implementations (the Pacman projects from Berkeley CS188 match the IAI textbook).

## Guidance for note generation

Use one graph for every algorithm so expansion orders can be compared. Verify traces with code before writing them, as was done for the other weeks.
When the user sends material for this week, update the front matter (`sources`, `coverage`) and every section of this file before writing notes.
