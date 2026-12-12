---
week: 5
semester: 1
topic: Adversarial Search, Pruning (minimax, alpha-beta)
coverage: covered
sources: ["Orion: Artificial Intelligence Ch03 Minimax"]
readings: ["AIMA Ch 5.1-5.3"]
last_reviewed: 2026-12-12
---

# Week 5: AI context

## Status

Covered well by Orion AI Ch03, which has 10 practice questions and a 20-question self-test.
All minimax and alpha-beta values were recomputed and match. The gaps are the
implementation and practical side: Python code for Connect-4 or tic-tac-toe, and writing a
heuristic evaluation function.

## Syllabus requirements vs coverage

- [covered] Apply minimax search in a two-player adversarial game (Connect-4, tic-tac-toe).
  Q10 of the source is a real tic-tac-toe position.
- [covered] Apply minimax with alpha-beta pruning to prune the search space.
- [partial] Use heuristic evaluation at a cut-off depth for games with large state spaces.
  The source explains this briefly (depth limit, material-count example, horizon effect,
  quiescence, iterative deepening) but has no worked example.
- [missing] Implementation through code. The catalogue says "evidence of demonstrating
  through implementation of an adversarial game".

## Source material received (Orion AI Ch03)

- **Assumptions**: two players, zero-sum, perfect information, deterministic. Payoffs are
  always from MAX's point of view.
- **Terms**: ply means one move by one player. A "3-ply" tree is MAX, MIN, MAX, then the
  payoffs.
- **Algorithm**: values are backed up from the leaves. MAX takes the largest child, MIN the
  smallest. MAX starts at −∞ and MIN at +∞ (starting at 0 is a bug when every payoff is
  negative). The principal variation is the line actually played. Cost is b^d leaves.
- **Alpha-beta**: α is the best MAX can already guarantee further up; it only increases.
  β is the best MIN can guarantee; it only decreases. A MAX node cuts when v ≥ β; a MIN
  node cuts when v ≤ α. The cut test comes before updating α or β. The root value never
  changes. Nodes that were cut return bounds (≥ or ≤), not values.
- **Move ordering**: the best order reads about b^⌈d/2⌉ + b^⌊d/2⌋ − 1 leaves; the worst
  reads b^d.
- **Applications**: chess engines and Deep Blue (1997), GANs, adversarial robustness, and
  von Neumann's minimax theorem (1928).

## Verified facts (recomputed by tools/verify_sources.py)

Lecture tree, MAX to move, 3-ply, leaves 4, 8, 9, 3, 2, −2, 9, −1:

| Node | Type | Value |
|---|---|---|
| D | MAX over (4, 8) | 8 |
| E | MAX over (9, 3) | 9 |
| F | MAX over (2, −2) | 2 |
| G | MAX over (9, −1) | 9 |
| B | MIN over (D, E) | 8 |
| C | MIN over (F, G) | 2 |
| A | root, MAX | **8**, by taking B; principal variation A → B → D → 8 |

Alpha-beta on the lecture tree reads **5 of 8** leaves.
- Cut at E: 9 ≥ β = 8, so the leaf 3 is skipped.
- Cut at C: F = 2 ≤ α = 8, so the whole of G is skipped.

With the worst ordering it reads 8 of 8.

Practice question results:

| Q | Tree | Root value | Leaves read by α-β |
|---|---|---|---|
| Q1 | 2-ply: 3, 12, 8, 2 | 3 | 4 |
| Q2 | 2-ply, b = 3: 3, 12, 8 / 2, 4, 6 / 14, 5, 2 | 3 | 7 |
| Q3 | 3-ply: 5, 3, 6, 9, 1, 2, 0, 7 | 5 | 5 |
| Q4 | lecture leaves with **MIN** at the root | −1 | 8 |
| Q5 | uneven-depth tree | 7 | 6 |
| Q6 | 4-ply, 16 leaves | 3 | 15 as written; 7 best-first; 16 worst-first |
| Q7 | negative payoffs, tie between branches 1 and 2 | −3 | 4 |
| Q8 | 4, 8, 9, 20, 2, −2, −5, −7 | 8 | 5 (E ends as ≥ 9, really 20; C ends as ≤ 2, really −5) |
| Q9 | Q8 with MAX's two moves swapped | 8 | 7 |
| Q10 | tic-tac-toe X\|O\|X / O\|O\|X / _ _ _ | +1, play square 9 | – |

The best-case formula for Q6 (b = 2, d = 4) gives 2² + 2² − 1 = 7, which matches.

## Errors and inconsistencies in the source

None found. A naming note: the source letters nodes A to G. The worked example's node E
ends with the bound "≥ 9", and its true value is 9 in the lecture tree and 20 in Q8.

## Gaps to fill

- A worked depth-limited example with an evaluation function, for example a Connect-4 or
  tic-tac-toe heuristic (count of open lines).
- Python implementation: minimax and alpha-beta for tic-tac-toe, and ideally Connect-4. The
  catalogue expects implementation, and assignment 1 (due week 10) is likely to involve
  something like it.
- Expectiminimax and chance nodes are mentioned only in passing. They are optional and not
  in the catalogue.

## Exam conventions and pitfalls

- Write the alternation (MAX, MIN, MAX) down the margin first, and check who moves at the
  root (see Q4).
- Never pick the largest leaf. The two-ply example 7, 2, 5, 6 has the answer 5, not 7.
- Give a value for every internal node, not just the root. The intermediate values carry
  most of the marks.
- Name the move (the branch), not only the root value.
- For alpha-beta, write α and β at each node, write out the comparison that triggered each
  cut, list the leaves never read, and write bounds as bounds.
- Two sentences are worth a mark each: "alpha-beta returns the same root value" and
  "pruning depends on move ordering".

## Guidance for note generation

Lead with the lecture tree and use its numbers exactly. Add a code section (Python minimax
and alpha-beta), since that is the gap the catalogue cares about. Cite AIMA 5.1-5.3.
