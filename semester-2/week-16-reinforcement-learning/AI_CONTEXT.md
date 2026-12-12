---
week: 16
semester: 2
topic: Markov Decision Process & Value and Policy Iteration
coverage: partial
sources: ["Past paper: AI_25-26.pdf (final exam, 20 May 2026, 3 hours, 100 marks), Q4(a)"]
readings: []
last_reviewed: 2026-12-12
---

# Week 16: AI context

## Status

No lecture material has been received yet. The 2026 final exam's Q4(a) (6 marks) shows the examined depth: RL components, exploration vs exploitation, and ε-greedy. MDPs, value iteration and policy iteration were not asked in that paper, but they are on the syllabus.

## Syllabus requirements vs coverage

- [partial] Define RL and its components (agent, environment, states, actions, rewards, policies). The 2026 exam answer covers agent, actions, reward and ε-greedy.
- [missing] Explain the structure and role of MDPs; formulate real sequential decision problems as MDPs.
- [missing] Differentiate value-based, policy-based and model-based RL.

## Source material received

### Past paper: final exam 20 May 2026, Q4(a) [3 + 2 + 1 marks]

A hospital drone delivers medical supplies across a campus. It must avoid obstacles,
manage its battery and reach a landing pad.

(i) The three components:
- **Agent**: the drone, meaning its controller or policy.
- **Actions**: move forward/back/left/right, ascend, descend, hover, land, and perhaps
  return to recharge.
- **Reward**:
  - a large positive reward for landing on the correct pad with the supplies;
  - negative rewards for collisions and for running out of battery;
  - a small negative reward per time step or per unit of energy, which favours short,
    efficient routes.

(ii) **Exploration** means trying routes or manoeuvres whose value is still uncertain, to
discover better paths. **Exploitation** means flying the route currently believed best,
the action with the highest estimated value.

(iii) **ε-greedy**: with probability ε the agent explores by picking an action uniformly
at random among all actions. Otherwise, with probability 1 − ε, it takes the greedy action
argmax_a Q(s, a).

Related material from other weeks:

- Week 6 (dynamic programming) is the computational basis of value and policy iteration.

## Verified facts

None yet. Add a section to `tools/verify_sources.py` for every number you write in the notes.

## Errors and inconsistencies in the source

Not applicable yet.

## Gaps to fill

1. MDP definition (S, A, T/P, R, γ), the Markov property, policies, return and discounting.
2. Bellman equations for V and Q.
3. Value iteration and policy iteration (evaluation and improvement), worked by hand on a small gridworld for 2 or 3 iterations.
4. Model-free RL: Q-learning and SARSA in brief; exploration vs exploitation (ε-greedy).
5. Value-based vs policy-based vs model-based taxonomy.
6. Markov chains (self-learning list).

## Guidance for note generation

Hand-iterated value-iteration tables are likely exam material. Verify every number with code, using the AIMA 4x3 gridworld or a smaller one.
When the user sends material for this week, update the front matter (`sources`, `coverage`) and every section of this file before writing notes.
