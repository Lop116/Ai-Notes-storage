---
type: ai-context-index
module: ICT 2210Y(3) Artificial Intelligence: Principles and Techniques
institution: University of Mauritius
academic_year: 2026-2027
last_reviewed: 2026-12-15
per_week_file: AI_CONTEXT.md
verification_script: tools/verify_sources.py
---

# AI context index

This file and the `AI_CONTEXT.md` file in each week folder are written for an AI assistant,
not for reading as study notes. They record what source material has been received, what
was independently checked, what is wrong or missing in it, and how to generate notes later.
Read this file first, then the week file for the week you are working on.

## How to use these files when generating notes

1. Read the week's `README.md` for the syllabus: lecture title, readings, learning outcomes.
2. Read the week's `AI_CONTEXT.md` for the coverage status, verified numbers, known source
   errors and gaps.
3. Read any new material the user sends. Update the week's `AI_CONTEXT.md` (sources list,
   coverage, findings) before or while writing notes.
4. Never copy a number from a source into notes without checking it. Extend
   `tools/verify_sources.py` and run it with `python3 -I tools/verify_sources.py`.
5. Do not copy the known errors listed in the week files.
6. Write notes into the week's `README.md` sections. The `## Lecture notes` heading is the
   main body.

## Printable notes and the Semester 1 book

Each covered week has a `WeekNN_..._Revision.pdf` built by `tools/notes/build_weekNN_pdf.py` (shared styles in
`tools/notes/notelib.py`). `tools/notes/build_semester1_book.py` merges weeks 1-10 into
`semester-1/Semester1_Weeks01-10_Revision_Book.pdf` for duplex A4 printing: cover and contents on pages 1-2, every week
starting on an odd page (blank filler after odd-length weeks), outer-corner book page numbers, outer-edge week tabs 5.5 mm
from the paper edge, and bookmarks. After changing any week builder, rebuild that week, then rerun the book builder and
`tools/notes/build_print_sides.py` (writes `semester-1/print/`: fronts, backs, and backs in reverse order, for manual duplex; page n of each file = sheet n).
Print checks used before each release: no content outside the 16 mm side margins, all text in embedded fonts
(bullets use `bulletFontName="Body"`), low ink coverage (about 7% per page).

## Week file schema

Each week's `AI_CONTEXT.md` has YAML front matter with these fields:
`week`, `semester`, `topic`, `coverage` (`covered` | `partial` | `missing`), `sources`
(a list of the received sources that map to the week) and `last_reviewed`.
The body has these sections, in this order:

- **Status**: one paragraph.
- **Syllabus requirements vs coverage**: the catalogue learning outcomes, each marked
  `[covered]`, `[partial]` or `[missing]`.
- **Source material received**: what the source contains for this week.
- **Verified facts**: numbers recomputed independently. These are safe to reuse.
- **Errors and inconsistencies in the source**: things not to copy.
- **Gaps to fill**: what still needs a source or needs writing from scratch.
- **Exam conventions and pitfalls**: rules the source teaches that markers expect.
- **Guidance for note generation**: week-specific instructions.

## Sources received so far

The Orion sources were pasted by the user on 2026-12-12. They come from a study site whose
page header reads "Vault / Socials / Articles / Orion". There are two series. The pages say their
figures were computed by solvers. Every headline number below was recomputed
independently, and all of them matched. The lecturer's decks were uploaded the same day;
see "Lecturer's slide decks" below the table.

| Source | Maps to week(s) | Status |
|---|---|---|
| Module catalogue PDF (ICT2210Y 2026-2027) | all | read; summarised in `README.md` and the week READMEs |
| Orion "Artificial Intelligence Ch01: K-Means Clustering" | 14, 15 | read, verified |
| Orion "Artificial Intelligence Ch02: Decision Trees" (ID3 + C4.5) | 11, 13 | read, verified |
| Orion "Artificial Intelligence Ch03: Minimax" (+ alpha-beta) | 5 | read, verified |
| Orion "Artificial Intelligence Ch04: Bayesian Networks" | 10 | read, verified; independence explanations are faulty |
| Orion "Logic Ch01: What Formal Logic Is" | 7 (also 1, background) | read |
| Orion "Logic Ch02: English to Formal" | 7 | read, verified |
| Orion "Logic Ch03: Inference Rules" | 8 | read, verified |
| Orion "Logic Ch04: Truth Trees" | 8 | read, verified |
| Lecture AI_Dist_measures.pdf ("Week 5: Distance Measures") | 6 (also 4) | read, verified; ded(cart, score) is wrong; cosine definitions mixed |
| Lecture AI_logic.pdf ("Week 6: Propositional Logic and Logic Agents") | 7 (representation), 8 (inference) | read, verified |
| Lecture AI_logic_II_m.pdf ("Week 7: First Order Logic") | 7 (FOL syntax), 8 (unification, FOL resolution) | read, verified; step 15 unifier mislabelled |
| Lecture AI_knowledge_represntation.pdf ("Week 8: Knowledge Representation & AI Approaches") | 9 (slides 1-26), 17 (slides 27-37) | read; no numbers to verify |
| Lecture IntroToAI.pdf ("Week 1: Introduction to AI") | 1 | read; no numbers; the chess "episodic" label contradicts its own table |
| Lecture AI_Search_I.pdf ("Week 2 & 3: AI Problem Formulation and Informed Search"; the content is uninformed search) | 2 (slides 1-14), 3 (slides 15-36) | read; all graphs solved and verified |
| Lecture AI_Search_II.pdf ("Week 4: Informed Search") | 4 | read, verified; the A* exercise has two optimal paths |
| Lecture AI_Search_III.pdf ("Week 4 & 5: Adversarial Search") | 5 | read, verified; β sign typo; AlphaGo date |
| Handout Essential_Translation_FOL.pdf | 7 | read, verified by finite models |
| Lecture AI_Bayesian_Nets.pdf ("Week 10: AI - Probabilistic Models") | 10 | read, verified; P(H\|W) .765 should be .7644 |
| Lab LabMiniMax-TicTacToe.pdf ("Labsheet 5: Tic Tac Toe - Minimax and Alpha-beta pruning") | 5 | read; reference solution `semester-1/week-05-adversarial-search/lab5_tictactoe_alphabeta.py`, tested; the PDF code's indentation is broken |
| Tutorial1.pdf ("Search Problem Formulation, Search Strategies") | 2 (Q1-Q3), 3 and 4 (Q4), 5 (Q4.7-8) | read; every question answered; graph searches and missionaries/cannibals verified |
| Tutorial2.pdf ("Distance Measures and Dynamic Programming") | 6 | read, verified; the 2-gram "union" list is wrong; no DP question despite the title |
| Tutorial3.pdf ("Expectimax", dice) | 5 | read, verified: chance nodes 9 / 8.75 / 8.5, terminal 7, reroll the 1 |
| Tutorial4.pdf ("Propositional Logic") | 7 (Q1-Q4), 8 (Q3.2, Q5-Q10) | read, verified; all proofs written |
| Tutorial5.pdf ("First Order Logic") | 7 (translations), 8 (resolution) | read, verified; Q2 needs an extra axiom; Q3 ambiguous; two "Question 4"s |
| Tutorial_1a.pdf ("AI Search": graph BFS/UCS/DFS; 12/8/3 jugs) | 3 (Q1), 2 (Q2) | read, verified: BFS/DFS A-E-G-L 10, UCS A-F-H-G-L 9; jugs in 3 actions |
| Minimax tutorial (two questions; only inside the class notebook, pp. 186-187) | 5 | read, verified: Q1 root 10, Q2 root 6, pruned branches listed |
| Lab2_DP.pdf ("Lab2: Distances and Dynamic Programming"; 2018 header) | 6 | read, verified: ed(Shakespeare, shake spear) = 3; NLTK plagiarism table; zeros() typo |
| Lab6_propLogic.pdf ("Lab6 - Propositional Logic"; harry.py, Clue) | 8 (also 7) | read, verified: rain and ¬hagrid; Clue gives Scarlet, knife, library |
| Ai_261010_213442.pdf (the user's handwritten notes, 10 pp) | 1 (pp. 1-6), 5 (p. 9 alpha-beta tree) | read; a clean week-1 summary; the tree misses one prune |
| Artificial_Intelligence__260922_100935.pdf (class notebook, 291 pp: decks for weeks 1-6 with the user's handwritten class annotations, Tutorials 1 and 1a, the minimax tutorial) | 1-6 (8: logic deck, almost unannotated) | read; the class answers are recorded per week (elevator 21, hopscotch 200, Romania 450 vs optimal 418, two friends 237, UCS example 10, …) |
| Tutorial6.pdf ("Tutorial: Knowledge Representation") | 9 | read; model answers written; "isa" there means subclass, unlike the lecture |
| Tutorial7.pdf ("Tutorial 7: Bayesian Network") | 10 | read; identical to the Orion student network, so its answers are already verified |
| Image: rules of inference table (Calcworkshop) | 8 | transcribed, verified; Modus Tollens tautology misprinted (⇒¬q should be ⇒¬p) |
| Image: AIMA Figure 7.11 standard logical equivalences | 7 (also 8, CNF) | transcribed; all 12 verified |
| Past paper AI_test1_25.26.pdf (class test, semester 1, 3 Oct 2025, 1 hour, 40 marks, 2 pp) | 2 (Q1a), 3 (Q1b-i BFS), 4 (Q1b-ii A*), 5 (Q1c expectiminimax), 7 (Q2-i FOL), 8 (Q2-ii proof) | read, every question solved and verified: BFS A-C-J-G, A* A-D-H-G 11, root 6 (R), resolution in 3 steps |
| Past paper AI_25-26.pdf (final exam, 20 May 2026, 3 hours, 100 marks, 7 pp) | 4 (Q1a), 5 (Q1b), 9 (Q2a), 8 (Q2b), 10 (Q2c), 12 (Q3a-b), 14 (Q3c), 16 (Q4a), 17 (Q4b-c), 13 (Q4d), 19 (Q4e-f) | read, every question solved and verified: 8-puzzle 5 moves, alpha-beta root 11, KB ⊨ ¬b, P(C) .275, naive Bayes yes/yes, k-means converges in 2 iterations, precision .5 recall .75 |

### Class annotations (the user's notebook)

The 291-page notebook is the lecturer's decks for weeks 1-6 with the user's handwriting.
The handwriting includes the lecturer's in-class answers to the warm-ups and exercises.
When notes are generated:
- **prefer a class answer to an answer this repo only assumed** (e.g. elevator 21, not 29);
- **correct a class answer when a verified check disagrees** (e.g. the class Romania route
  of 450 is valid but not optimal: 418).

Each week file marks these as "class notes".

### Lecturer's slide decks

The user uploaded nine lecture decks and one handout on 2026-12-12. All the decks are by
B Durgahee and are for semester 1. Search I and II are dated 2026; the others are dated
2025. They are the primary source for their weeks, and the Orion pages become a
practice bank.

**Week numbering differs.** The lecturer's labels are:

| Lecturer's label | Deck | Catalogue week |
|---|---|---|
| Week 1 | Intro | 1 |
| Week 2 & 3 | Search I | 2-3 |
| Week 4 | Search II | 4 |
| Week 4 & 5 | Search III | 5 |
| Week 5 | Distance measures | 6 |
| Week 6 | Propositional logic | 7-8 |
| Week 7 | FOL | 7-8 |
| Week 8 | KR | 9 |
| Week 10 | Bayes nets | 10 |

Weeks 1-5 match. Because adversarial search shares a slot with week 4, every topic from
distance measures to KR is labelled **one week earlier** than in the catalogue. Bayes nets
line up again at week 10, and there is no Week 9 deck yet. This repo files everything by
the **catalogue** week. When the user mentions "the week 6 lecture", check
which numbering they mean.

**Slide style:**
- Exercises are often left unanswered; work them in the notes.
- Running examples: Harry Potter (Hogwarts houses), Holmes and Watson, Wumpus world,
  Romania, the Berkeley CS188 S-graph and Pacman.
- Search traces: alphabetical or left-to-right child order, with the goal tested when a
  node is popped (the lecturer's pseudocode).
- The lecturer's acronym for environment properties is **D-SOAKED**: Deterministic,
  Static, Observable, Agents, Knowledge, Episodic, Discrete.
- Resolution proofs are written as "n. clause — Res i & j {θ}".
- Edit distance uses substitution cost 2, which the slides call "Levenshtein".

The Orion pages say they also host interactive tools: a "proof tool" for forward
natural-deduction search and a "truth tree tool". They also mention six-colour figure
conventions and a step-through control ("‹ ⏸ › transport"). None of that carries over to
static notes, so ignore it.

## Coverage matrix

| Wk | Topic | Coverage | Source |
|---|---|---|---|
| 1 | AI intro, problem characteristics | **covered** (no AIMA four-definitions or Turing test) | Lecture Intro; Logic Ch01; handwritten notes; class notebook |
| 2 | Problem formulation and representation | **partial** (no N-queens, PEAS or agent types) | Lecture Search I; Tutorial 1, 1a; class notebook; test 2025 |
| 3 | Uninformed search | **covered** (no DLS or bidirectional detail) | Lecture Search I; Tutorial 1, 1a; class notebook; test 2025 |
| 4 | Heuristic search (A*, Beam, greedy) | **partial** (no beam search, consistency or TSP/Dijkstra) | Lecture Search II; Tutorial 1; class notebook; test 2025; exam 2026 |
| 5 | Adversarial search, pruning | **covered** (incl. implementation via Labsheet 5; no Connect-4 or evaluation-function example) | AI Ch03; Lecture Search III; Labsheet 5; Tutorial 3; minimax tutorial; class notebook; test 2025; exam 2026 |
| 6 | Dynamic programming, edit distance | **partial** (NLP edit distance and distance measures; DP in RL and path finding only mentioned) | Lecture Dist_measures; Tutorial 2; Lab 2 |
| 7 | Propositional and predicate logic | **covered** | Logic Ch01, Ch02; Lectures logic, logic II; FOL handout; AIMA Fig 7.11; Tutorials 4, 5; test 2025 |
| 8 | Resolution, theorem proving, rule-based expert systems | **partial** (CNF, resolution, forward chaining and unification covered; expert systems and backward chaining thin) | Logic Ch03, Ch04; Lectures logic, logic II; inference-rule table; Tutorials 4, 5; Lab 6; test 2025; exam 2026 |
| 9 | Knowledge representation, semantic networks | **partial** (no production-rule detail, CBR cycle or comparison table) | Lecture KR; Tutorial 6; exam 2026 |
| 10 | Conditional independence, Bayesian networks | **covered** (no certainty factors or utility) | AI Ch04; Lecture Bayes; Tutorial 7; exam 2026 |
| 11 | Regression and decision trees | **partial** (decision trees only) | AI Ch02 |
| 12 | KNN, random forest, SVM | **partial** (only the 2026 exam's naive Bayes and 1-NN questions, solved) | exam 2026 |
| 13 | Overfitting and pruning | **partial** (pruning only mentioned) | AI Ch02; exam 2026 |
| 14 | Clustering | **covered** (K-means only) | AI Ch01; exam 2026 |
| 15 | Clustering | **covered** (shares Ch01 with week 14) | AI Ch01 |
| 16 | RL: MDPs, value and policy iteration | **partial** (only the 2026 exam's RL-components and ε-greedy question, answered) | exam 2026 |
| 17 | Model evaluation, performance metrics | **partial** (classification metric definitions only) | Lecture KR, slides 27-37; exam 2026 |
| 18 | Multilayer perceptrons | missing | – |
| 19 | CNN and RNN | **partial** (only the 2026 exam's CNN-layer and CNN-vs-RNN questions, answered) | exam 2026 |
| 20 | Societal impacts of AI | missing | – |

## Conventions used throughout the sources (keep them consistent in notes)

- **Ties**: K-means gives a tied point to the lower-numbered cluster. Minimax takes the
  leftmost best child. ID3 and C4.5 take the attribute that appears first in the table.
  Always state the tie rule in an answer.
- **Rounding**: show 2 to 4 decimal places but carry exact values forward. The lecture's
  Gain(S, Outlook) = 0.2464 comes from early rounding; the exact value is 0.2467.
- **Answers are marked on working**, not on the final number. Every source stresses showing
  the intermediate tables or values and naming the rule at each step.
- **Notation**: ¬ ∧ ∨ → ↔ with capital-letter atoms. Probabilities are written P(A|B, ¬E),
  with each condition written out in full.

## Catalogue issues already found (repeat them where relevant)

- The exam is listed as "May/June 2026" but the module runs in 2026-27, so it is probably
  2027. The user should confirm this.
- The catalogue lists AIMA as the 4th edition but labels it "AIMA3E". Chapter numbers in the
  module map may follow the 3rd edition. Check before citing chapters.
- No readings are given for weeks 11-20.
- The "Future of Life" website link duplicates the Google ML Crash Course URL.

## Past papers (the previous cohort, 2025-26)

Both papers are solved, verified and filed per week (see the sources table). They show
what the lecturer examines:

- **Class test, semester 1** (3 Oct 2025, 1 hour, 40 marks). It was set around week 6-7
  of teaching, earlier than the catalogue's "after week 8".
  - Q1 [25 marks]: search formulation (6), BFS (5), A* (8), expectiminimax (6).
  - Q2 [15 marks]: FOL translation (5) and a proof that KB ⊨ α (10).
- **Final exam** (Wednesday 20 May 2026, 3 hours, 100 marks, 4 compulsory questions).
  It has **three** sections, not the two the catalogue states.
  - Section A, semester 1 (50 marks):
    - Q1: 8-puzzle A* (10) and alpha-beta (10).
    - Q2: semantic net with ako/is_a (7), propositional resolution (6), Bayes-net
      inference by enumeration (17).
  - Section B (25 marks), Q3: naive Bayes (10), 1-NN (6) and k-means with Manhattan
    distance (9), all on small hand datasets.
  - Section C (25 marks), Q4: short answers on RL components and ε-greedy (6), confusion
    matrix, precision and recall (8), precision vs recall (3), overfitting (3), CNN layers
    (2), CNN vs RNN (3).
- Style: every numeric question says "show all steps/workings". Trees and graphs reuse
  the tutorial and lecture examples: the 8-puzzle start state from Search II, and the
  minimax tutorial's Q1 tree shape. Notes should therefore drill the tutorial items in
  the exam format.

## Assessment (from the catalogue)

| Component | Weight | When |
|---|---|---|
| Written exam: 3 hrs, 2 sections, 4 compulsory questions, no MCQ, pass mark 40 | 60% | May/June |
| Assignment 1: solve an AI problem | 10% | due week 10 |
| Class test, semester 1 | 10% | after week 8 (covers weeks 1-8) |
| Class test, semester 2 | 10% | after week 15 (covers weeks 11-15) |
| Assignment 2: AI tools on a real-life problem | 10% | due week 20 |
