---
week: 5
semester: 1
topic: Adversarial Search, Pruning (minimax, alpha-beta)
coverage: covered
sources: ["Orion: Artificial Intelligence Ch03 Minimax", "Lecture slides: AI_Search_III.pdf (B Durgahee 2025, 'Week 4 & 5: AI Search: Adversarial Search', 45 pp)"]
readings: ["AIMA Ch 5.1-5.3"]
last_reviewed: 2026-12-12
---

# Week 5: AI context

## Status

Covered well. Orion AI Ch03 has 10 practice questions and a 20-question self-test. The
lecturer's deck (AI_Search_III, "Week 4 & 5") adds:

- the state of the art in game playing;
- types of games;
- the standard game formulation;
- minimax with pseudocode, on the 3/12/8 tree;
- generalised minimax with utility tuples;
- properties;
- alpha-beta with pseudocode and two pruning exercises;
- cut-off with an evaluation function;
- a large 4-level minimax and alpha-beta exercise with a solution;
- expectimax and expectiminimax with probability basics.

All minimax, alpha-beta and expectimax values from both sources were recomputed and
match. The gaps are the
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

## Source material received

**Lecture AI_Search_III.pdf (the primary source):**
1. **Game playing**: multi-agent environments are cooperative or competitive; competitive
   means adversarial search. Game theory treats any multi-agent environment as a game.
2. **State of the art**:
   - Checkers: 1950 first program; 1959 Samuel's self-taught program; 1994 Chinook beats
     Tinsley using an 8-piece endgame database; 2007 solved, with a 39-trillion-state
     database.
   - Chess: 1997 Deep Blue beats Kasparov; PC programs rate above 3200, against 2870 for
     Carlsen.
   - Go: 1968 Zobrist (b > 300); 2005-14 Monte Carlo tree search; "2015" AlphaGo beats
     Lee Sedol.
3. **Types of games**:

   |  | Deterministic | Chance |
   |---|---|---|
   | Perfect information | chess, checkers, Go, Othello | backgammon, Monopoly |
   | Imperfect information | Battleships, blind tic-tac-toe | bridge, poker, Scrabble, "nuclear war" |

   The goal is a contingent plan (a strategy or policy).
4. **Deterministic zero-sum games**: opposite utilities; one player maximises and the other
   minimises.
5. **Standard formulation**: s0, Player(s), Actions(s), Result(s, a), Terminal-Test(s),
   Utility(s, p).
6. **Minimax**:
   - Max moves first; Min minimises Max's reward. In the Pacman framing, Pacman maximises
     and the ghost minimises.
   - The minimax value is recursive and gives a depth-first traversal.
   - Lecture tree, MIN nodes over leaves (3, 12, 8), (2, 4, 6), (14, 5, 2): MIN values
     3, 2, 2, root **3**.
   - Pseudocode: minimax(position, depth, maximizingPlayer), with a static evaluation at
     depth 0. Initial call minimax(current, 3, true).
7. **Minimax exercise** (Max, Min, Max, then leaves): Max nodes over (4, 3), (6, 2) |
   (2, 1), (9, 5), (3, 1) | (5, 4), (7, 5). Unanswered.
8. **Generalised minimax (backward induction)**: for non-zero-sum or multi-player games,
   utilities are tuples and each player maximises its own component.
   - Example (red ghost, blue ghost, Pacman): root (8, 8, 1).
   - Three-person chess clip.
9. **Properties**:
   - Complete if the tree is finite.
   - Optimal against an optimal opponent; it does not exploit a weak opponent.
   - Time O(b^m) (chess: about 35 moves, 50+ moves deep); space O(bm).
   - Remedies: (1) alpha-beta pruning; (2) early cutoff with an evaluation function.
10. **Alpha-beta**:
    - α is a lower bound for a MAX node, "the best option so far from any MAX node on this
      path"; β is an upper bound for a MIN node.
    - On the 3/12/8 tree, the second MIN node is cut after reading 2 (α = 3).
    - "Order of generation matters: more pruning if good moves come first."
    - Pseudocode: break when β ≤ α. Initial call minimax(current, 3, −∞, +∞, true).
11. **Exercise 1**: the left MIN node has leaves b 10, c 8; the right has e 4, f 50.
    Which branches are pruned?
12. **Exercise 2**: MAX root; a → MIN [b → MAX (c 10, d 6), e → MAX (f 100, g 8)];
    h → MIN [i → MAX (j 1, k 2), l → MAX (m 20, n 4)]. The options are A) e, l;
    B) g, l; C) g, k, l; D) g, n. The answer slide shows root 10 with g and l cut
    (option **B**).
13. **Size reductions**: worst ordering examines every node; best case is "then what?"
    (unanswered; the answer is about b^(m/2)).
14. **Minimax value estimates**: cut off before the terminal states and use an evaluation
    function. The example tree has Max 5 and Mins 4, 2, 5.
15. **Large exercise** (Max, Min, Max, Min, then 27 leaves
    4 3 5 2 1 4 2 3 5 4 7 3 2 1 4 0 5 3 0 2 7 4 3 6 5 3 1).
    - The minimax solution slide gives root **2**: left MIN 2 (Max nodes 3, 2, 7); right
      MIN 0 (Max nodes 0, 3, 3).
    - The alpha-beta solution slide gives root 2: Max nodes 3, 2, then a cut at 4; right
      MIN 1; the last two Max subtrees cut.
16. **Opponent modelling**: a random opponent turns a 2-player game into a 1-player
    stochastic one (backgammon dice, solitaire, minesweeper, random ghosts).
    - Chance trees: minimax for tic-tac-toe and chess; expectimax for Tetris and investing;
      expectiminimax for backgammon and Monopoly.
17. **Probability basics**:
    - Traffic: P(none) = .25, P(light) = .5, P(heavy) = .25, and P(heavy | 8am) = .6.
    - Expected airport time: 20/30/60 minutes with probabilities .25/.5/.25 gives 35 min.
    - Notation: a max node has V(s) = max_a V(s′); a chance node has
      V(s) = Σ P(s′)V(s′).
18. **Expectimax tree**:
    - Left: 1/4·12 + 1/4·8 + 1/2·4 = 7.
    - Center: 1/2·8 + 1/2·6 = 7.
    - Right: 1/3·12 + 2/3·6 = 8.
    - The root is 8, playing **Right**.
19. **Expectiminimax**: MAX, MIN and chance nodes (the backgammon dice tree, with 1/36 for
    doubles and 1/18 otherwise).

**Orion AI Ch03 (practice bank):**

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

**Lecture checks** (section "LECTURE: Search III"):

| Item | Result |
|---|---|
| 3/12/8 tree | root 3; alpha-beta reads 7 of the 9 leaves (4 and 6 are cut) |
| Minimax exercise (3-level) | Max nodes 4, 6, 2, 9, 3, 5, 7; MIN nodes 4, 2, 5; **root 5** (play the right branch). Alpha-beta reads 8 of 14 leaves |
| Exercise 1 | root 8; reads b, c, e; **f is pruned** |
| Exercise 2 | root 10; reads c, d, f, j, k; **g and l are pruned (option B)**, as on the slide |
| Large exercise | **root 2**; every intermediate value matches the solution slide. Alpha-beta reads 10 of 27 leaves, and the cuts match the solution slide (the leaf 1 under the second Min, the third Max's last two subtrees, the 4 and 0 under the first right Min, and the right MIN node's last two Max subtrees) |
| Generalised minimax | root (8, 8, 1), as on the slide |
| Expected airport time | 35 min |
| Expectimax | Left 7, Center 7, Right 8; root **8, Right** |

**Orion checks:**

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

**Lecture slides (do NOT copy):**
- **β bound sign**: the slide writes "Beta: an upper bound … v ≥ β". It should be
  **v ≤ β**.
- **AlphaGo beat Lee Sedol in March 2016**, not 2015. In October 2015 it beat Fan Hui.
- **Expectiminimax "return the average"** should be the **probability-weighted** average:
  the dice outcomes have probability 1/36 or 1/18, not equal weights.
- Spelling: "Orthello" should be Othello; "Gary Kasparov" should be Garry. "2870 for Magnus
  Carlsen" is approximate (his peak rating was 2882). Do not quote ratings as exact.
- **Minimax pseudocode** names both the minimax and the alpha-beta function "minimax".
  Call the second one alphabeta in notes to avoid confusion.

**Orion page:** none found. A naming note: the source letters nodes A to G. The worked example's node E
ends with the bound "≥ 9", and its true value is 9 in the lecture tree and 20 in Q8.

## Gaps to fill

- A worked depth-limited example with an evaluation function, for example a Connect-4 or
  tic-tac-toe heuristic (count of open lines).
- Python implementation: minimax and alpha-beta for tic-tac-toe, and ideally Connect-4. The
  catalogue expects implementation, and assignment 1 (due week 10) is likely to involve
  something like it.
- The "best case" of alpha-beta (about b^(m/2), i.e. doubling the searchable depth) is
  asked on the slide but not answered.
- A worked expectiminimax example with min nodes. The slides give only the backgammon
  schematic and a pure expectimax tree.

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

Lead with the lecturer's deck. Use the 3/12/8 tree for minimax and alpha-beta, then the
three exercises (3-level, Exercise 1 and 2, and the large 27-leaf exercise with full
α and β annotations), generalised minimax, then expectimax. Use the Orion questions as the
practice bank. Use the lecture tree's numbers exactly. Add a code section (Python minimax
and alpha-beta), since that is the gap the catalogue cares about. Cite AIMA 5.1-5.3.
