---
week: 1
semester: 1
topic: AI Introduction: AI applications, problem characteristics
coverage: covered
sources: ["Lecture slides: IntroToAI.pdf (B Durgahee 2025, 'Week 1: Introduction to Artificial Intelligence (AI)', 37 pp)", "Orion: Logic Ch01 (AI history background)"]
readings: ["AIMA Ch 1"]
last_reviewed: 2026-12-12
---

# Week 1: AI context

## Status

Covered by the lecturer's Week 1 deck; the numbering matches the catalogue. The deck covers:

- definitions of AI;
- intelligence vs consciousness;
- symbolic vs non-symbolic AI;
- application areas and their difficulties;
- intelligent systems (perception, cognition, action) and data-driven vs model-driven
  models;
- the lecturer's **"D-SOAKED"** list of features of AI problems, with classified examples;
- LLMs and their limits;
- challenges of intelligent systems;
- charts from the 2025 AI Index.

The "problem characteristics" the catalogue asks for are the D-SOAKED environment
features, not Rich and Knight's list. Missing: the four AIMA definitions (think or act,
humanly or rationally) and the Turing test.

## Syllabus requirements vs coverage

- [covered] Determine the characteristics of a specific problem. This is D-SOAKED, with
  worked classifications of chess/checkers, IBM Watson and Boston Dynamics' BigDog.
- [partial] Differentiate optimal (rational) from human-like reasoning and behaviour.
  - The slides give "making machines behave as if they had human intelligence" and
    McCarthy's definition, and ask "intelligence vs consciousness".
  - Missing: the AIMA 2×2 (thinking or acting × humanly or rationally), the Turing test,
    and the rational agent.
- [covered] Identify problems where AI techniques can be used. The slides cover speech
  recognition, image classification, game playing, NLP, self-driving cars, IBM Watson,
  robots, LLMs, and deepfakes as a harmful application.

## Source material received

**IntroToAI.pdf:**

1. **What is AI?**
   - "Anything we don't know how to make a computer do yet". Corollary: once done, it is
     no longer AI.
   - "The study of making machines behave as if they had human intelligence."
   - McCarthy: "the science and engineering of making intelligent machines, especially
     intelligent computer programs".
2. **Intelligence vs consciousness**: imitating a human means intelligent. Understanding,
   thinking, reasoning, creating, learning and adaptivity are listed. Would a complex
   enough AI be conscious?
3. **Symbolic vs non-symbolic AI**:
   - Symbolic: explicit data, knowledge and rules. It uses logic, constraints, search and
     inference. It is understandable, debuggable and an extension of conventional software,
     but hard when the problem is poorly understood.
   - Non-symbolic: implicit, learned "skills" (neural networks, reinforcement learning). It
     follows "teach, teach, teach, then deploy" and needs no full understanding of the
     domain. It is hard to debug, quality is guaranteed only by testing, and it is risky
     in safety-critical domains.
4. **Application areas, each with its difficulty**:
   - speech recognition: phonemes vary by dialect and speaker; neural networks;
   - image classification: no "dictionary definition" of a dog; supervised neural
     networks; needs lots of training (the Clearview AI caveat);
   - game playing: valuing board configurations is hard; tree search plus a
     neural-network evaluation (AlphaGo, Zen);
   - natural language: no idealised text ("Steph Curry was on fire").
5. **Intelligent systems**:
   - perception (sensors) → cognition (decision-making, reasoning, learning) → action
     (actuators);
   - the agent–environment loop;
   - definition: a computer-based system that can represent, reason about and interpret
     data, learn its structure, extract patterns, and act.
6. **Data-driven vs model-driven**:
   - Data-driven: learns from many examples; neural networks; a large dataset; no rules.
   - Model-driven: explicit representation and rules; it must be simplified.
   - The deck shows a self-driving car architecture (Udacity).
7. **D-SOAKED, the features of AI problems**:

   | Feature | Example(s) on the slides |
   |---|---|
   | Deterministic vs stochastic | chess vs self-driving car |
   | Static vs dynamic | empty house vs roller coaster |
   | Observable: fully vs partially | chess vs driving |
   | Agents: single vs multiple | maze vs football |
   | Knowledge: known vs unknown | chess vs poker |
   | Episodic vs sequential | mail sorting vs chess |
   | Discrete vs continuous | chess vs driving |

8. **Classified examples**:
   - **Chess/checkers**: "fully observable, multi-agent, deterministic, episodic, static,
     discrete, known". Checkers was solved in 2007 (Chinook, Schaeffer et al., Science);
     Deep Blue won in 1997.
   - **IBM Watson** (Jeopardy, DeepQA): "fully observable, single agent, stochastic,
     episodic, static, discrete, unknown".
   - **BigDog**: "partially observable, single agent, stochastic, sequential, dynamic,
     continuous, unknown".
9. **LLMs**:
   - A self-published author produced 97 books in 9 months with ChatGPT, Claude and
     Midjourney.
   - Uses: summarisation and chatbots.
   - Downsides: limited reasoning (adversarial strategy, logic), a proliferation of content,
     privacy and copyright, bias.
10. **Challenges of intelligent systems**:
    - uncertainty (sensor noise, execution limits);
    - a dynamic world;
    - time-consuming computation (the plan may be obsolete by the time it is found).
11. **2025 AI Index charts**:
    - benchmarks keep improving;
    - the US leads in top models but China is closing the gap;
    - China leads in publications and patents;
    - responsible-AI (RAI) benchmarks;
    - public acceptance (China 83%, Indonesia 80%, Thailand 77% see AI as more beneficial
      than harmful);
    - training compute doubles about every 5 months, datasets every 8 months, and power
      use grows annually;
    - LLMs still fail at provably solvable planning and logic tasks.

## Verified facts

There are no computations. The external facts on the slides were checked against general
knowledge: Deep Blue in 1997, checkers solved in 2007 by Schaeffer et al. in Science, and
McCarthy's definition. The AI Index figures are quoted as given; they were not
re-checked.

## Errors and inconsistencies in the source (do NOT copy)

- **Chess is classified as "episodic"** on the checkers/chess slide, but the lecturer's own
  D-SOAKED table gives chess as the example of a non-episodic (sequential) environment.
  Chess is **sequential**.
- **IBM Watson as "single agent, fully observable"** is debatable: Jeopardy has two rival
  contestants (multi-agent, competitive), and the hidden clues make it partially
  observable. If an exam asks, give the lecturer's classification but justify each
  property. Better still, state both readings.
- **Checkers "full endgame database for max. 8 pieces"**: Chinook's 1994 database covered 8
  pieces. The 2007 proof used databases of up to 10 pieces (about 39 trillion positions).
  The Search III deck states this correctly.
- **The football example** says "10 players in each team". A team has 11 players (10
  outfield plus a goalkeeper). This is trivial, but do not copy it.
- **Chess example wording**: "only few possible moves for a coin" should say "for a
  piece".

## Gaps to fill

1. The AIMA four approaches (thinking or acting × humanly or rationally), the Turing test
   and the rational-agent view, needed for the "optimal vs human-like" outcome.
2. A short history of AI: Dartmouth 1956, the AI winters, expert systems, the ML/DL era,
   LLMs. Orion Logic Ch01 has the logic-side history.
3. PEAS descriptions (performance, environment, actuators, sensors), which pair naturally
   with D-SOAKED. They are also used in week 2's warm-ups.

## Exam conventions and pitfalls

- "Determine the characteristics" means going through the D-SOAKED features one at a time,
  each with a one-line justification tied to the scenario. Use the lecturer's acronym.
- Do not label a game "episodic" just because each game is separate: what matters is
  whether one move affects later moves.

## Guidance for note generation

Follow the deck order. Build the D-SOAKED section as a table, then classify 5-6 scenarios:
the deck's three, plus the week 2 warm-ups (elevator, hopscotch), plus taxi driving and
medical diagnosis. Keep the AI Index material to a short "state of AI in 2025" box.
