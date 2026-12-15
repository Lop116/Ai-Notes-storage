---
week: 5
semester: 1
topic: Adversarial Search, Pruning (minimax, alpha-beta)
coverage: covered
sources: ["Orion: Artificial Intelligence Ch03 Minimax", "Lecture slides: AI_Search_III.pdf (B Durgahee 2025, 'Week 4 & 5: AI Search: Adversarial Search', 45 pp)", "Lab: LabMiniMax-TicTacToe.pdf (UoM DICT 'Labsheet 5: Tic Tac Toe - Minimax and Alpha-beta pruning', 5 pp)", "Tutorial: Tutorial1.pdf ('TUTORIAL 1: Search Problem Formulation, SEARCH STRATEGIES', 4 pp), Q4.7-8", "Tutorial: Tutorial3.pdf ('TUTORIAL 3: Expectimax', 2 pp, dice game)", "Tutorial: minimax tutorial (in the class notebook, pp. 186-187; two questions, untitled)", "Class notebook: Artificial_Intelligence__260922_100935.pdf (291 pp: the lecturer's decks for weeks 1-6 with the user's handwritten class annotations, Tutorial 1, Tutorial 1a and a minimax tutorial), pp. 138-182", "Handwritten notes: Ai_261010_213442.pdf (10 pp, the user's own week-1 summary plus one alpha-beta tree), p. 9 alpha-beta tree", "Past paper: AI_test1_25.26.pdf (class test, semester 1, 3 Oct 2025, 1 hour, 40 marks), Q1(c)", "Past paper: AI_25-26.pdf (final exam, 20 May 2026, 3 hours, 100 marks), Q1(b)"]
readings: ["AIMA Ch 5.1-5.3"]
last_reviewed: 2026-12-15
---

# Week 5: AI context

## Status

**Notes generated (2026-12-15):** `Week05_Adversarial_Search_Revision.pdf` (21 pages), built by
`tools/notes/build_week05_pdf.py`. Every tree figure (minimax values, alpha-beta bounds, [α, β]
labels, pruned branches) is drawn from the builder's own game-tree code and asserted against the
verified results below. It fills these gaps:
- a worked cut-off example: tic-tac-toe "open lines" Eval (centre 4, corner 3, edge 2; at 2 plies
  the centre is best with value 1), horizon effect, quiescence, iterative deepening;
- Connect-4 facts (solved 1988, about 4.5 × 10^12 positions, 69 windows of four);
- the best case of alpha-beta (b^⌈d/2⌉ + b^⌊d/2⌋ − 1) with a table, and why it is about b^(d/2);
- why Eval must be a positive linear transformation with chance nodes (√ example flips 5 vs 4);
- [α, β] tables for the lecture tree, tutorial Q1 and the 2026 exam tree;
- the handwritten tree as a "spot the missed prune" exercise;
- 28 revision questions and practice trees with answers.

The new numbers are checked in `tools/verify_sources.py`, section "WEEK 5 NOTES".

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
match.

Labsheet 5 (tic-tac-toe in Python) gives the implementation side. It supplies a full
minimax game and asks the student to add alpha-beta. A corrected, tested reference
solution is in this folder: `lab5_tictactoe_alphabeta.py`. The remaining gaps are writing a
heuristic evaluation function for a cut-off search, and Connect-4.

## Syllabus requirements vs coverage

- [covered] Apply minimax search in a two-player adversarial game (Connect-4, tic-tac-toe).
  Q10 of the source is a real tic-tac-toe position.
- [covered] Apply minimax with alpha-beta pruning to prune the search space.
- [partial] Use heuristic evaluation at a cut-off depth for games with large state spaces.
  The source explains this briefly (depth limit, material-count example, horizon effect,
  quiescence, iterative deepening) but has no worked example.
- [covered] Implementation through code. The catalogue says "evidence of demonstrating
  through implementation of an adversarial game". Labsheet 5 is that exercise (tic-tac-toe,
  minimax, then alpha-beta). See `lab5_tictactoe_alphabeta.py` in this folder; run it with
  `python3 lab5_tictactoe_alphabeta.py test`.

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

**Labsheet 5: Tic Tac Toe, Minimax and Alpha-beta pruning (practical):**
1. **Evaluation function** (whole tree searched down to the leaves): −1 if the player
   seeking the minimum wins, 0 for a tie, +1 if the player seeking the maximum wins.
2. **Roles**: X is the human and the **MIN** player, and **X always plays first**. O is the AI
   and the **MAX** player. So the AI moves second.
3. **Code** (`import time`; `class Game`):
   - `initialize_game` makes a 3×3 board of '.';
   - `draw_board`;
   - `is_valid(px, py)` checks the bounds and that the square is empty;
   - `is_end()` returns 'X' or 'O' for a win (columns, rows, both diagonals), '.' for a tie
     (full board), and None if the game is still running;
   - `max()` starts at maxv = −2 and `min()` at minv = 2 ("worse than the worst case").
     Each returns a tuple (value, x, y): it tries every empty square in row-major order,
     recurses into the other function, keeps a strictly better value, then resets the
     square to '.';
   - `play()` loops: it draws the board and checks is_end. On X's turn it times
     `self.min()` and prints "Evaluation time" and "Recommended move: X = …, Y = …", then
     reads the human's coordinates. On O's turn it plays the move from `self.max()`.
4. **Tasks**:
   - run the game a number of times: "What do you notice?";
   - look at the evaluation times;
   - modify min() and max() for alpha-beta (alpha = the best option already explored for
     Max, beta = the best for Min), then modify play() to use them;
   - "Do we have any changes in terms of time taken for finding optimal solutions?"

**Tutorial3.pdf, "TUTORIAL 3: Expectimax"** (the Berkeley CS188 dice problem):
- Roll 3 four-sided dice (1-4). The player may reroll one die or none.
- Scores: two-of-a-kind 10, three-of-a-kind 15, a series (1-2-3 or 2-3-4) 7. Otherwise,
  or if the sum is higher than the special reward, the score is the sum. So the score is
  max(special reward, sum).
- The drawn tree: a MAX root (blue triangle) with four children. Three are chance nodes
  (green), each with 4 leaves; the fourth child is a terminal leaf.
- (a)(i) The MAX node is the player's **decision after the first roll**: which die to
  reroll, or none.
- (a)(ii) The chance nodes are the **random reroll** of the chosen die: 4 equally likely
  outcomes, each with probability 1/4.
- (b) The initial roll is (1, 2, 4). The tree's values are given under Verified facts.

**Tutorial1.pdf Q4.7-4.8** (short answers):
- Minimax: MAX and MIN alternate. Leaves carry utilities; MAX nodes take the maximum of
  their children and MIN nodes the minimum. Values are backed up to the root, and MAX
  plays the move with the best backed-up value, assuming an optimal opponent.
- Alpha-beta prunes branches that cannot affect the root decision. It returns the same
  value with fewer nodes: about b^(d/2) with perfect ordering, against b^d.

**Minimax tutorial (class notebook pp. 186-187)**:
- **Q1**: (a) minimax value at every node; (b) alpha-beta, left to right, showing the final
  α and β at the root, at each explored internal node and at the top of each pruned
  branch, plus the pruned branches.
  - Tree: MAX root → three MIN nodes.
  - MIN1 has children MAX(4, 13), MAX(2, 10) and a leaf 16.
  - MIN2 has children MAX(1, 9, 6) and a leaf 12.
  - MIN3 has children MAX(10, 8, 2) and MAX(7, 4).
- **Q2**: (a) label every node with its minimax value and give the optimal path; (b) hand
  execute alpha-beta and mark the nodes that are not evaluated.
  - Tree: MAX → 3 MIN → 3 MAX each → 3 leaves each.
  - Leaves: [0 8 6][7 11 5][1 4 6] | [4 1 3][3 1 7][5 1 3] | [3 2 0][4 9 9][5 9 10].

**Class notebook, adversarial pages:**
- On the 3/12/8 tree (p. 158) the class notes prune 4 and 6 in the middle MIN node "since
  [we] already got the minimum, no need to explore". This matches the verified result.
- The slide's "Beta … v ≥ β" is copied unchanged in the notes (p. 157). It is the known
  slide typo; write v ≤ β.

**The user's handwritten alpha-beta tree (Ai_261010 p. 9)**: MAX root over three MIN
nodes, each over two MAX nodes, leaves [4 6][7 9] | [1 2][0 1] | [8 1][9 2].
- The user's answers: MIN values 6, 2 and 8; root 8; pruned the 9 and the whole MAX(0, 1)
  subtree.

### Past paper: class test 3 Oct 2025, Q1(c) expectiminimax [6 marks]

Eight cards are laid in 4 stacks of 2. MAX picks the left or right pair of stacks, then
MIN picks a stack within that pair, then the top card is revealed: a chance node with
equal probabilities. The leaf pairs, left to right, are (1, 3), (2, 6), (4, 8), (7, 5).

- Chance nodes: 2, 4, 6, 6.
- MIN nodes: min(2, 4) = 2 and min(6, 6) = 6.
- Root MAX: **6, choose R**.

### Past paper: final exam 20 May 2026, Q1(b) alpha-beta [10 marks]

The tree has mixed depths: root MAX, three MIN children, leaves at several levels. As a
nested list:
[[[4,13],[[5,10],11],16],[[[1,8],9,[6,12]],12],[[10,8,[2,5,7]],[7,4]]]

This is a variant of the minimax tutorial's Q1. The paper asks for the final α and β at
the root and at every explored node, plus a mark at each pruned branch.

**Left MIN node** (searched with α = −∞, β = +∞):
- MAX(4, 13) = 13, so β = 13.
- Next MAX node: its MIN child MIN(5, 10) = 5. Then leaf 11, so this MAX = 11 and β = 11.
- Leaf 16 does not lower it. **Left MIN = 11**, and the root's α = 11.

**Middle MIN node** (α = 11):
- Its MAX child: MIN(1, ·) gets 1 ≤ 11, so leaf 8 is cut. Leaf 9 gives v = 9.
  MIN(6, ·) gets 6 ≤ 11, so leaf 12 is cut. This MAX = 9.
- The MIN node now has v = 9 ≤ α = 11, so its leaf 12 is cut. **Middle MIN ≤ 9.**

**Right MIN node** (α = 11):
- Its MAX child: leaves 10 and 8, then MIN(2, ·) gets 2 ≤ 11, so 5 and 7 are cut.
  This MAX = 10.
- The MIN node has v = 10 ≤ 11, so the whole MAX(7, 4) subtree is cut. Its true value is
  7, but alpha-beta only proves ≤ 10.

**Root = 11 (α = 11, β = +∞), move: left.** 12 of 19 leaves are read and 6 cuts are
made.

Verified in `tools/verify_sources.py`, section "FINAL EXAM, 20 May 2026".

## Verified facts (recomputed by tools/verify_sources.py)

**Minimax tutorial** (section "MINIMAX TUTORIAL"):
- **Q1**:
  - MAX nodes: 13, 10 (with the leaf 16); 9 (with the leaf 12); 10, 7.
  - MIN nodes: **10, 9, 7**. **Root 10**; the optimal path is root → MIN1 → MAX(2, 10) → 10.
  - Alpha-beta reads 11 of 14 leaves. **Pruned: the leaf 12 under MIN2** (MAX(1,9,6) = 9 ≤
    α = 10) and **the whole MAX(7, 4) under MIN3** (MAX(10,8,2) = 10 ≤ α = 10, pruning on
    equality).
  - The leaf 16 under MIN1 is read, because MIN1 has no α to cut against yet.
  - Final (value, α, β): MIN1 10 (−∞, 10); MIN2 9 (10, ∞); MIN3 10 (10, ∞); root 10 (10, ∞).
  - With a strict "<" convention, MAX(7, 4) would be explored too. Say which convention
    you use.
- **Q2**:
  - MAX nodes: 8, 11, 6 | 4, 7, 5 | 3, 9, 10.
  - MIN nodes: **6, 4, 3**. **Root 6**; path root → MIN1 → third MAX → the leaf 6.
  - Alpha-beta reads 14 of 27 leaves. **Not evaluated**:
    - the leaf 5 in MAX(7, 11, 5), because 11 ≥ β = 8;
    - the 2nd and 3rd MAX subtrees of MIN2 (MIN2 ≤ 4 ≤ α = 6);
    - the 2nd and 3rd MAX subtrees of MIN3 (≤ 3 ≤ 6).
- **Handwritten tree**:
  - Root 8 (MIN values 6, 1, 8; the true value of MIN2 is 1, though alpha-beta only needs
    the bound ≤ 2).
  - The user's prunes (9, and MAX(0, 1)) are correct.
  - **Missed prune**: the leaf 2 under MAX(9, 2). Once 9 ≥ β = 8 at that MAX node, the 2 is
    never evaluated. Alpha-beta reads 8 of 12 leaves.

**Tutorial 3** (section "TUTORIAL 3"), initial roll (1, 2, 4):

| Root child | Leaves (rerolled die = 1, 2, 3, 4) | Value |
|---|---|---|
| reroll die 1 (the 1) | (1,2,4) 7, (2,2,4) 10, (3,2,4) 9, (4,2,4) 10 | **9** |
| reroll die 2 (the 2) | (1,1,4) 10, (1,2,4) 7, (1,3,4) 8, (1,4,4) 10 | **8.75** |
| reroll die 3 (the 4) | (1,2,1) 10, (1,2,2) 10, (1,2,3) 7, (1,2,4) 7 | **8.5** |
| no reroll (terminal) | (1,2,4): no special, sum 7 | **7** |

- (b)(i) The terminal node at depth 2 holds **7**.
- (b)(ii) The chance nodes hold **9, 8.75 and 8.5**, assuming the drawing's left-to-right
  order is die 1, 2, 3.
- (b)(iii) The root value is 9: **reroll the die showing 1**.
- Two subtleties:
  - (3,2,4) is a series (7), but its sum 9 is higher, so it scores 9.
  - (4,2,4) is a pair (10) with sum 10: either way it scores 10.

**Labsheet 5** (`lab5_tictactoe_alphabeta.py test`, also called from the "LAB 5" section of
verify_sources.py). A node is one call to max()/min():

| Position | Minimax nodes | Alpha-beta nodes | Value and move |
|---|---|---|---|
| Empty board, X (MIN) to move: the first "Recommended move" | **549,946** | **18,297** (about 30× fewer) | **0 (draw)**; recommends (0, 0), the first of the tied moves |
| AI's reply after X opens in a corner, e.g. (0, 0) | 59,705 | 2,338 | 0; O plays the centre (1, 1) |
| AI's reply after X opens in the centre (1, 1) | 55,505 | 2,316 | 0; O plays a corner (0, 0) |
| AI's reply after X opens on an edge, e.g. (0, 1) | 63,905 | 2,869 | 0; O plays (0, 0) |

- 549,946 is the size of the complete tic-tac-toe game tree, counting the root. It is a
  well-known figure.
- On that machine, minimax took about 0.9 s and alpha-beta about 0.03-0.04 s from the
  empty board. Times vary by machine; the node counts do not.
- Alpha-beta returned **the same value and the same move as minimax on all 4,520 reachable
  non-terminal positions**. Pruning never changes the decision.
- Every possible X strategy was played against the AI: the results were only ties and O
  wins. **The AI never loses.** Perfect play from both sides is a draw.
- **Expected answers to the lab questions:**
  - "What do you notice?": you can never beat the AI. At best it is a tie, and any slip by
    the human is punished. The first evaluation, on the empty board, is noticeably slow,
    then later moves are fast because the remaining tree shrinks.
  - "Any change in time?": alpha-beta finds the same optimal move with far fewer nodes:
    about 30× fewer from the empty board and 13-26× fewer for the AI’s first reply. The
    gain is largest early in the game.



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

**Labsheet 5 code (do NOT paste as printed):**
- **Broken indentation.** From the page break inside `is_valid` onwards, the method bodies
  and the definitions `is_end`, `max`, `min` and `play` are printed at module level (e.g.
  `def is_end(self):` in column 0, with inconsistent 3- and 4-space indents). Pasted as
  printed, Python raises an IndentationError or AttributeError: Game has no is_end.
  Everything from `is_valid`'s body down to the end of `play` must be indented one level
  inside `class Game`. `g = Game(); g.play()` stays at module level.
- **Leftover line.** In play(), `(qx, qy) = (px, py)` after the input does nothing. It is
  harmless.
- **Comments.** The comments in min() say "−1 win, 1 loss" from X's point of view, while
  max() says "−1 loss, 1 win" from O's. Both are right, but say clearly in notes that the
  numbers are always from MAX's (O's) point of view.

**Orion page:** none found. A naming note: the source letters nodes A to G. The worked example's node E
ends with the bound "≥ 9", and its true value is 9 in the lecture tree and 20 in Q8.

## Gaps to fill

- A worked depth-limited example with an evaluation function, for example a Connect-4 or
  tic-tac-toe heuristic (count of open lines).
- Tic-tac-toe implementation: now filled by Labsheet 5 and the reference solution. Still
  missing: Connect-4, which is too big to search to the end, so it needs a depth limit and an
  evaluation function. The catalogue names Connect-4, and assignment 1 (due week 10) may
  involve something like it.
- The "best case" of alpha-beta (about b^(m/2), i.e. doubling the searchable depth) is
  asked on the slide but not answered.
- A worked expectiminimax example with min nodes. The slides give only the backgammon
  schematic and a pure expectimax tree. Tutorial 3 adds a second pure expectimax example
  (dice), still without MIN nodes.

## Exam conventions and pitfalls

- **Past papers**: both the 2025 class test (expectiminimax, 6 marks) and the 2026 exam
  (alpha-beta, 10 marks) examine this week. The exam tree reuses the tutorial Q1 shape, so
  the tutorial trees are good drills. Write α/β at every explored node and mark each cut
  at the top of the pruned branch.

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
practice bank. Use the lecture tree's numbers exactly. Add a code section built from Labsheet 5:
- show the lab's max()/min() in correct indentation;
- show the alpha-beta versions from `lab5_tictactoe_alphabeta.py`: the `maxv >= beta` and
  `minv <= alpha` cut tests, and undoing the move before returning early;
- give the node-count table (549,946 vs 18,297) as the answer to the lab's "what do you
  notice" questions.

Keep the lab's conventions: X = MIN = human, moves first; O = MAX = AI. Cite AIMA 5.1-5.3.

Use Tutorial 3 as the main expectimax worked example: draw the tree with all 13 leaf
values filled in, then the chance averages 9 / 8.75 / 8.5, the terminal 7, and the
decision.

Use the minimax tutorial's Q1 and Q2 as the main alpha-beta practice, with the verified
node values and pruned branches. Add the user's handwritten tree as a "spot the missed
prune" exercise.
