---
week: 16
semester: 2
topic: Markov Decision Process & Value and Policy Iteration
coverage: missing
sources: []
readings: []
last_reviewed: 2026-12-12
---

# Week 16: AI context

## Status

No source material has been received for this week yet. Everything below is a plan: the catalogue requirements, related material already in the repo, and what needs a source.

## Syllabus requirements vs coverage

- [missing] Define RL and its components (agent, environment, states, actions, rewards, policies).
- [missing] Explain the structure and role of MDPs; formulate real sequential decision problems as MDPs.
- [missing] Differentiate value-based, policy-based and model-based RL.

## Source material received

None yet.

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
