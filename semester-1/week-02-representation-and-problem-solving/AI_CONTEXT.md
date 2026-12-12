---
week: 2
semester: 1
topic: AI Problem formulation and representation
coverage: partial
sources: ["Lecture slides: AI_Search_I.pdf, slides 1-14 (B Durgahee 2026, 'Week 2 & 3: AI Problem Formulation and Informed Search', 36 pp)"]
readings: ["AIMA Ch 2", "IAI Ch 1"]
last_reviewed: 2026-12-12
---

# Week 2: AI context

## Status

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

## Verified facts (tools/verify_sources.py, section "LECTURE: Search I")

- **Jug problem**: the least water drawn is **5 L**: fill5 gives (0, 5), pour 5→3 gives
  (3, 2), empty3 gives (0, 2).
  - The state is (x, y), with x ∈ {0..3} in the 3 L jug and y ∈ {0..5} in the 5 L jug:
    24 states.
  - Start (0, 0); goal (2, 0) or (0, 2).
  - There are 6 actions: fill3, fill5, empty3, empty5, pour3→5 and pour5→3.
  - The path cost is the litres drawn: filling costs (capacity − content), every other
    action costs 0.

The warm-up counts are not in the slides, and their answers depend on assumptions. Model
answers (stated as reasoning, not verified source facts):

- **Elevator**: 10 floors × {open, closed} = 20 states, plus 9 "moving between adjacent
  floors" states (doors closed), giving **29**. If the direction of movement counts, it is
  20 + 18 = 38. Classification: single agent, discrete (as modelled), dynamic, stochastic
  if passenger calls arrive at random (otherwise deterministic), fully observable.
- **Hopscotch**: the stone can be on squares 1-10 (10 options). The skipper can be at the
  start or on any square except the stone's (10 options). The waiter is fixed while
  watching. That gives 10 × 10 = **100** states. Classification: multi-agent, discrete,
  static while the skipper decides, stochastic (where the stone lands), fully observable.

## Errors and inconsistencies in the source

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
4. Missionaries and cannibals, as an extra worked formulation.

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
