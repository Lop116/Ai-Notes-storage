---
week: 2
semester: 1
topic: AI Problem formulation and representation
coverage: missing
sources: []
readings: ["AIMA Ch 2", "IAI Ch 1"]
last_reviewed: 2026-12-12
---

# Week 2: AI context

## Status

No source material has been received for this week yet. Everything below is a plan: the catalogue requirements, related material already in the repo, and what needs a source.

## Syllabus requirements vs coverage

- [missing] Understand how to abstract a search problem or puzzle (e.g. N-queens, the 3-jug problem).
- [missing] Design the state-space representation for a search problem.

## Source material received

None yet.

Related material from other weeks:

- Orion AI Ch03 (minimax) frames a game as a tree of states, moves and payoffs. That is a related but different formulation; link to week 5.

## Verified facts

None yet. Add a section to `tools/verify_sources.py` for every number you write in the notes.

## Errors and inconsistencies in the source

Not applicable yet.

## Gaps to fill

1. Agents and environments (AIMA Ch 2): PEAS; environment properties (fully/partially observable, deterministic/stochastic, episodic/sequential, static/dynamic, discrete/continuous, single/multi-agent); agent types (simple reflex, model-based, goal-based, utility-based, learning).
2. Problem formulation: initial state, actions, transition model, goal test, path cost; state space vs search tree.
3. Worked formulations: N-queens (incremental vs complete-state), the water jug problem (state (x, y), fill/empty/pour operators), the 8-puzzle, missionaries and cannibals, route finding.
4. State-space size estimates.

## Guidance for note generation

The water jug and N-queens are named in the catalogue, so fully worked formulations of both are required.
When the user sends material for this week, update the front matter (`sources`, `coverage`) and every section of this file before writing notes.
