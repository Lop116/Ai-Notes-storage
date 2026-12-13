---
week: 2
semester: 1
topic: AI Problem formulation and representation
coverage: partial
sources: ["Lecture slides: AI_Search_I.pdf, slides 1-14 (B Durgahee 2026, 'Week 2 & 3: AI Problem Formulation and Informed Search', 36 pp)", "Tutorial: Tutorial1.pdf ('TUTORIAL 1: Search Problem Formulation, SEARCH STRATEGIES', 4 pp), Q1-Q3", "Tutorial: Tutorial_1a.pdf ('AI Search', 1 p; Q2 jugs 12/8/3)", "Class notebook: Artificial_Intelligence__260922_100935.pdf (291 pp: the lecturer's decks for weeks 1-6 with the user's handwritten class annotations, Tutorial 1, Tutorial 1a and a minimax tutorial), pp. 47-83", "Past paper: AI_test1_25.26.pdf (class test, semester 1, 3 Oct 2025, 1 hour, 40 marks), Q1(a)"]
readings: ["AIMA Ch 2", "IAI Ch 1"]
last_reviewed: 2026-12-13
---

# Week 2: AI context

## Status

**Notes generated (2026-12-13):** `Week02_Problem_Formulation_Revision.pdf` (13 pages), built by
`tools/notes/build_week02_pdf.py` with the shared helpers in `tools/notes/notelib.py`. It uses
the class answers (elevator 21, hopscotch 200, jugs 5 L) and flags the slips listed below.
It fills the N-queens gap (incremental vs complete-state, 2,057 states, 92 solutions) and adds
practice problems: Tower of Hanoi, farmer-wolf-goat-cabbage and the vacuum world. It also has
pink "Go deeper" boxes on:
- what the formulation assumes about the environment;
- atomic, factored and structured states;
- abstraction;
- inversion parity (9!/2);
- state-space explosion;
- why the cost function defines "best" (450 vs 418);
- path problems vs final-state problems.

Every number is checked in the "WEEK 2 NOTES" section of `tools/verify_sources.py`.

The first half of the lecturer's "Week 2 & 3" deck covers this week. The second half
(search algorithms) is recorded in week 3. This half has:

- two warm-up state-counting questions, combined with the D-SOAKED classification from
  week 1;
- the agent diagram;
- planning agents vs problem-solving agents;
- the formal search-problem definition;
- three formulation exercises (8-puzzle, Romania, the 3 L/5 L jug problem);
- the graph methodology, and state-space graph vs search tree.

All exercises are unanswered on the slides. Model answers are below and the jug optimum is
verified. N-queens, named in the catalogue, is not in the deck.

## Syllabus requirements vs coverage

- [covered] Understand how to abstract a search problem or puzzle. The jug problem and
  8-puzzle are given as exercises; **N-queens is missing**.
- [covered] Design the state-space representation for a search problem: the five-part
  formulation, the graph methodology, and state-space graph vs search tree.

## Source material received

1. **Warm-up 1: the elevator.**
   - An agent controls a lift in a 10-storey building. On each floor the doors are open or
     closed, and the lift can also be "moving" between floors.
   - Questions: how many states? Then classify it: single or multi-agent, discrete or
     continuous, static or dynamic, deterministic or stochastic, fully or partially
     observable.
2. **Warm-up 2: hopscotch.**
   - The board has squares 1-10 and a start state. Players throw a stone and hop the
     squares in order, skipping the stone's square; two players, the skipper and the
     waiter.
   - Count the states where the players and the stone are in the middle of the game.
     Ignore holding the stone, but include "not started jumping yet". Then classify it
     with the same five questions.
3. **Agents**: an agent perceives through sensors and acts through actuators. The
   percepts, state, environment and action space dictate the technique.
4. **Planning agent**:
   - It decides on the predicted consequences of actions, so it needs a transition model
     and a goal ("how the world WOULD BE").
   - The spectrum runs from a full optimal plan made offline to a greedy plan with
     replanning.
5. **Problem-solving agent**: formulate a goal, formulate a problem (a path to the goal),
   then solve it by search.
6. **The search problem**:
   - a state space;
   - Actions(s);
   - a transition model Result(s, a);
   - a step cost c(s, a, s′);
   - a start state and a goal test.

   A solution is a sequence of actions (a plan) from the start to a goal.
7. **Exercises**:
   1. 8-puzzle: give the state space, actions, transition model, cost, start and goal.
   2. Romania, from Arad to Bucharest. This is the AIMA map, with the example
      Result(A, Go(B)) = B.
   3. The jug problem: 3 L and 5 L jugs, both starting empty. Get exactly 2 L in one jug
      with the other empty, **drawing the least water from the source**. Allowed moves:
      fill a jug from the source, empty a jug, or pour from one jug into the other until
      the first is empty or the second is full. Formulate the state space, the initial and
      goal states, the actions, and the path cost.
8. **Methodology**: nodes are states (initial and goal states are distinguished); arcs are
   operators with costs; search finds a path.
9. **State-space graph vs search tree**: S→a, S→b, a↔b, a→G, b→G gives an infinite search
   tree. "Lots of repeated structure."

**Tutorial1.pdf, Q1-Q3 (problem formulation).** The sheet opens with a summary:
- goal formulation, then problem formulation with five components: initial state,
  actions, transition model, goal test, path cost;
- state space = everything reachable from the initial state; a solution = an action
  sequence to a goal; the optimal solution has the lowest path cost.

**Q1. Two friends on the Romania map** (AIMA Ex 3.10). Each turn both friends move to a
neighbouring city at the same time; the turn lasts as long as the slower move; they want
to meet as soon as possible.
- Model answer, formulation:
  - state: the pair of cities (i, j);
  - initial state: (home1, home2);
  - actions: move to (i', j') with i' adjacent to i and j' adjacent to j;
  - transition: (i, j) → (i', j');
  - goal test: i = j;
  - step cost: max(d(i, i'), d(j, j')).
- Q1.2, which heuristics are admissible (D = straight-line distance):
  - D(i, j)/2: **admissible**. In one turn of cost c each friend travels at most c, so
    their straight-line gap shrinks by at most 2c.
  - D(i, j) and 2·D(i, j): **not admissible**. Example: three cities X-M-Y on a
    straight line, each road d/2 long, friends at X and Y. Both move to M in one turn of
    cost d/2, but D(X, Y) = d and 2D = 2d, which overestimate.
- Q1.3, can a completely connected map have no solution? **Yes.** Two cities joined by
  one road, one friend in each: every turn they swap cities and never meet. Checked by
  code.
- Q1.4, must some solution make a friend revisit a city? **Yes.** Smallest example (found
  by exhaustive search; none exists with 5 or fewer cities): a triangle A-B-C with a tail
  A-D-E-F, friends at A and F.
  - Their distance is odd, and each turn changes the gap's parity only via the triangle's
    odd cycle.
  - The fastest meeting takes 3 turns: A→B→C→A while F→E→D→A. The first friend is back at
    A, a repeated city.
  - No solution exists without a repeated city.

**Q2. Missionaries and cannibals** (3 M, 3 C, boat holds 1-2 people). Model answer:
- state: (M_left, C_left, boat side);
- initial state: (3, 3, L); goal: (0, 0, R);
- actions: carry {M}, {C}, {M,M}, {C,C} or {M,C} across;
- a state is legal if, on each bank, missionaries are 0 or not outnumbered;
- cost 1 per crossing.

**Q3. Robot in a maze** (starts in the centre facing north; it can turn N/E/S/W and move
forward until it stops before a wall). Model answers:
1. State = (x, y, heading). With n reachable positions the space has 4n states.
2. Turning only matters at junctions, so the state becomes (junction, heading), with
   heading kept only where it matters: about 4k states for k junctions (plus the start).
3. With the action "go in direction d until the next turning point", orientation is no
   longer needed. State = the turning point: k states.
4. Simplifications already made, any three of:
   - the robot's position is discretised;
   - turning is instantaneous and only to 4 headings;
   - moves never fail and sensing is perfect;
   - battery, time and speed are ignored;
   - there are no other agents or moving obstacles.

**How to treat class annotations.** They are the user's own handwriting from class. They
usually record the lecturer's spoken answers, so prefer them to model answers that were
only assumed. Correct them where a check below shows an error.

**Class answers to the warm-ups and exercises (notebook pp. 49-71)**:
- **Elevator: 21 states.**
  - Model: 10 floors × 2 door states (open, closed) + 1 "moving" state, since the doors are
    necessarily closed while moving. S = {(F1,O), (F1,C), …, (F10,C), (M,C)}, |S| = 21.
  - Classification: single agent (the controller); discrete (a finite set of states);
    static (the exercise treats the environment as not changing while the agent
    decides); deterministic ("known rule": the next state follows from the state and
    action); fully observable (the controller knows floor, movement status and door
    status).
- **Hopscotch: 200 states**: 2 players × 10 states per player (9 jumping states + 1
  starting state) × 10 stone positions. Classification: multi-agent (two players),
  discrete, static, stochastic (the outcome is not completely predictable).
- **8-puzzle**: state space 9!, 4 actions (up, down, left, right); transition R(s, a) = s';
  cost = the number of moves. Note: only 9!/2 = 181,440 of the 9! arrangements are
  reachable.
- **Romania**: state = the current city; action Go(city); Result(Arad, Go(Sibiu)) =
  Sibiu; c(Arad, Go(Sibiu), Sibiu) = 140. The class path Arad → Sibiu → Fagaras →
  Bucharest costs **450**. It is a valid solution but **not the cheapest**: the optimum is
  Arad-Sibiu-Rimnicu Vilcea-Pitesti-Bucharest = **418**.
- **Jug (3 L and 5 L)**: the class solution is (0,0) → (0,5) → (3,2) → (0,2), the same as
  the verified optimum.
- **Planning agent, marked "exam question"**: "Why does a planning agent require a
  transition model?" Answer: because it must predict how its current state will change
  after performing an action. A planning agent needs a goal, a model of the world, a
  transition model and the possible actions.
  - Complete planning: plan everything optimally first, then execute.
  - Greedy planning: execute a simple plan and replan when something goes wrong.
- Vocabulary noted in class:
  - state = a complete description of the situation relevant to the agent at a
    particular moment;
  - transition model R(s, a) = s';
  - cost function c(s, a, s');
  - path = a sequence of states connected by actions;
  - path cost = the total cost accumulated along the path.

**Class answers to Tutorial 1 (pp. 73-82)**: the formulations match the model answers
above.
- Two friends: state (i, j), actions (i→i', j→j'), goal i = j, cost max(d(i,i'), d(j,j')).
  Admissible heuristic D(i,j)/2.
- The class example: Arad and Bucharest. Turn 1: Arad→Sibiu 140 and Bucharest→Pitesti 101,
  max 140. Turn 2: both to Rimnicu Vilcea (80 and 97), max 97. Total **237**. Search
  confirms 237 is the optimum for this pair.
- Missionaries: state (M, C, B) with B ∈ {L, R}, actions M, C, MM, CC, MC, one cost per
  crossing.
- Maze: state ((x, y), d); actions turn N/E/S/W, move in direction d.

**Tutorial_1a.pdf, Q2: three jugs of 12 L, 8 L and 3 L with a tap; measure exactly 1 L.**
- Model answer, formulation:
  - state (a, b, c), the litres in the 12/8/3 jugs; initial (0, 0, 0);
  - goal: any jug holds 1;
  - actions: fill X, empty X, pour X→Y (until X is empty or Y is full); cost 1 per action.
- Depth-limited search, limit 3, with repeated states eliminated:
  - depth 1 adds 3 new states, depth 2 adds 9, depth 3 adds 18;
  - the goal **(1, 8, 3)** is reached at depth 3: **fill12, pour12→8 (4 left), pour12→3
    (1 left)**, which is the shortest solution.

### Past paper: class test 3 Oct 2025, Q1(a) [6 marks]

A robot in a lab of offices with **one-way doors** (each door opens only in the direction
drawn) must get from A to G. The locations are A, B, C, D, E, F, G, H and J. The paper
asks for six items: state space, actions, transition model Result(s, a), cost c(s, a, s'),
initial state and goal state.

Model answer:
- **States**: the robot's location, one of {A, B, C, D, E, F, G, H, J}, so 9 states.
- **Actions**: Go(y) for each location y reachable from the current location through a
  door pushed in its allowed direction.
- **Transition model**: Result(x, Go(y)) = y when a one-way link x→y exists. Otherwise the
  action is not applicable.
- **Cost**: c(x, Go(y), y) is 1 per move. Part (b) of the paper gives the step costs on
  the arcs instead.
- **Initial state**: At(A).
- **Goal test**: At(G).

The graph in Q1(b) is the abstraction of this map; week 3 lists its arcs. Mark the
answer the way the lecture's Romania formulation is written (the slide's five items plus
the state space).

## Verified facts (tools/verify_sources.py, section "LECTURE: Search I")

**This batch** (sections "CLASS NOTEBOOK" and "TUTORIAL 1a Q2"):
- Elevator 10×2+1 = 21; hopscotch 2×10×10 = 200 (arithmetic of the class models).
- Romania class path 450 vs optimum 418.
- Two friends Arad/Bucharest: optimal meeting time 237, meeting in Rimnicu Vilcea.
- 12/8/3 jugs: 3-action solution; DLS(3) new-state counts 3 / 9 / 18.

**Tutorial 1** (section "TUTORIAL 1 Q2" and "Q1" of verify_sources.py):
- Missionaries and cannibals: optimal solution **11 crossings**. 20 legal (M_left,
  C_left, boat) states exist; 16 are reachable from the start. One optimal path (M_left,
  C_left, boat: 1 = left bank): (3,3,1) (3,1,0) (3,2,1) (3,0,0) (3,1,1) (1,1,0) (2,2,1) (0,2,0)
  (0,3,1) (0,1,0) (1,1,1) (0,0,0).
- Two friends: the two-city map has no solution; the triangle-with-tail map needs 3 turns
  and forces a repeated city.

- **Jug problem**: the least water drawn is **5 L**: fill5 gives (0, 5), pour 5→3 gives
  (3, 2), empty3 gives (0, 2).
  - The state is (x, y), with x ∈ {0..3} in the 3 L jug and y ∈ {0..5} in the 5 L jug:
    24 states.
  - Start (0, 0); goal (2, 0) or (0, 2).
  - There are 6 actions: fill3, fill5, empty3, empty5, pour3→5 and pour5→3.
  - The path cost is the litres drawn: filling costs (capacity − content), every other
    action costs 0.

The warm-up counts are not in the slides, and their answers depend on assumptions. Earlier model
answers, written before the class notes arrived. **The class answers above (21 and 200)
replace them**; these stay only as an alternative model:

- **Elevator**: 10 floors × {open, closed} = 20 states, plus 9 "moving between adjacent
  floors" states (doors closed), giving **29**. If the direction of movement counts, it is
  20 + 18 = 38. Classification: single agent, discrete (as modelled), dynamic, stochastic
  if passenger calls arrive at random (otherwise deterministic), fully observable.
- **Hopscotch**: the stone can be on squares 1-10 (10 options). The skipper can be at the
  start or on any square except the stone's (10 options). The waiter is fixed while
  watching. That gives 10 × 10 = **100** states. Classification: multi-agent, discrete,
  static while the skipper decides, stochastic (where the stone lands), fully observable.

## Errors and inconsistencies in the source

**Class notes (check before copying):**
- The class Romania route (450) is not optimal; say so, and give 418.
- "8-puzzle state space: 9!" counts all arrangements; only half are reachable (9!/2). One
  page says "4! actions", meaning 4 actions.
- The hopscotch count of 200 treats each player's position separately (2 × 10 × 10). A
  joint model of both players' positions would be larger. Use the class answer, but state
  its assumptions.

**Tutorial 1 (do NOT copy):**
- "Path cost … assigns a numeric cost to each path that follows the goal" should read
  "each path that leads to the goal".
- "The formulation the goal is based on AI agents" is garbled; leave it out.

- The deck title says "Informed Search", but the deck covers formulation and
  **uninformed** search. Informed search is the "Week 4" deck.
- The deck is dated 2026; the other decks say 2025.

## Gaps to fill

1. **N-queens** formulation (named in the catalogue): incremental vs complete-state, and
   the state-space sizes.
2. PEAS and the agent types (simple reflex, model-based, goal-based, utility-based,
   learning; AIMA Ch 2).
3. Model answers to the 8-puzzle and Romania formulations:
   - 8-puzzle: the state is a tile permutation (9!/2 = 181,440 reachable states); the
     actions move the blank up, down, left or right; the cost is 1 per move.
   - Romania: the state is the current city; the actions are Go(adjacent city); the cost is
     the road distance.
4. Missionaries and cannibals: now filled by Tutorial 1 Q2 (11 crossings, verified).

## Exam conventions and pitfalls

- Use the lecturer's six headings for any formulation: state space, actions, transition
  model, cost, start, goal. A solution is a sequence of actions.
- The jug problem's path cost is the **water drawn**, not the number of steps. With a step
  cost of 1, the shortest plan is different.
- State-space counting questions reward stating assumptions explicitly.

## Guidance for note generation

Work all three exercises and both warm-ups in full, with stated assumptions. Add an
N-queens section. Link to week 1 for the D-SOAKED classification and to week 3 for
solving these problems by search.

Use Tutorial 1 Q1-Q3 as the worked formulation exercises, each with the five
components laid out the way the sheet's introduction lists them.

For the warm-ups, give the class answers (elevator 21, hopscotch 200) and their
classifications, with the state model written out. Use the 12/8/3 jug question
(Tutorial 1a) as a second jug exercise.
