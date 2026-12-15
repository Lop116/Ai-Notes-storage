---
week: 10
semester: 1
topic: Probabilistic Representation and Reasoning (Conditional Independence, Bayesian Networks)
coverage: covered
sources: ["Orion: Artificial Intelligence Ch04 Bayesian Networks", "Lecture slides: AI_Bayesian_Nets.pdf (B Durgahee 2025, 'Week 10: AI - Probabilistic Models', 33 pp)", "Tutorial: Tutorial7.pdf ('Tutorial 7: Bayesian Network', 1 p, the student network)", "Past paper: AI_25-26.pdf (final exam, 20 May 2026, 3 hours, 100 marks), Q2(c)"]
readings: ["AIMA Ch 13.1-13.5"]
last_reviewed: 2026-12-15
---

# Week 10: AI context

## Status

**Notes generated (2026-12-15):** `Week10_Bayesian_Networks_Revision.pdf` (14 pages), built by `tools/notes/build_week10_pdf.py`. Every probability is computed by exact enumeration and asserted; every independence verdict is decided by a d-separation checker (moralised ancestral graph) and confirmed numerically. Follows the lecture order (review, Bayes, alarm, chain/fork/collider, d-separation, chain rule, icy road, enumeration) and answers the slides' open items: P(b | j, ¬m) = 0.00513, the LA sprinkler exercise, and the fully connected network for P(D)P(C|D)P(B|CD)P(A|BCD). Worked Tutorial 7 (student network, with independence questions) and final exam 2026 Q2(c). Gaps filled: Bayes' rule with base rates (screening test 15.4%, natural-frequency tree), explaining away in numbers (P(b|a) 0.3736 vs P(b|a,e) 0.0033), certainty factor theory (MB, MD, combination, chaining, Heckerman's criticism), expected utility and value of information (umbrella: 77 vs 70, forecast worth 8.4), variable elimination and sampling. Source errors flagged: .765 rounding, the enumeration-slide numerator, the garbled common-effect and causal-chain lines, "Homes", the 0.00062 rounding, and the Orion "why" column corrections. 28 revision questions, 7 practice problems. Checks: `tools/verify_sources.py` section "WEEK 10 NOTES".

Covered thoroughly. The source works the lecture's burglar-alarm network, a full past-paper
question (the student network) and 15 practice questions. **Every probability was
recomputed by exact enumeration and matches.** The independence ("d-separation") tables
contain explanation errors: the verdicts are right, but the shape label and the "why" text
are sometimes wrong (details below).

The lecturer's slides (AI_Bayesian_Nets.pdf, "Week 10", matching the catalogue week) add:

- a probability review;
- the same alarm network, posed with the evidence "John calls, Mary doesn't";
- causal chain, common cause and common effect, then d-separation;
- the chain-rule derivation;
- the icy-road example (Holmes and Watson) with Bayes' rule;
- inference by enumeration;
- two unanswered exercises.

All the slide numbers were re-checked. One slide's 0.765 is a rounding artefact, and there
are two typos. Still missing: certainty factor theory, and decisions using utility.

## Syllabus requirements vs coverage

- [covered] Make a probabilistic inference with Bayes' theorem to find the probability of a
  hypothesis given evidence.
- [covered] Compute the probability of a hypothesis given evidence in a Bayesian network.
- [covered] Represent a natural-language problem as a graphical model. In the source the
  network is always given; the exam also always gives it.
- [partial] Explain decisions under uncertainty using Bayes' theorem and **utility**.
  Utility is not covered.
- [missing] Discuss and apply **certainty factor theory**. It is named in the assessment
  criteria.

## Source material received

**Lecture AI_Bayesian_Nets.pdf (the lecturer's framing; use it as the spine):**
- A Bayes net is an efficient encoding of a probabilistic model. It is ideal for reasoning
  from an observed event to its likely cause. It is a DAG encoding conditional-independence
  assumptions, with one node per variable and one CPT P(node | parents) per node.
- **Probability review**:
  - Joint P(S, R): s0r0 .20, s0r1 .08, s1r0 .70, s1r1 .02.
  - Conditional P(S | R = 1) = .8 / .2.
  - Marginal P(S) = .28 / .72.
- **Inference-task vocabulary**: X = (S, R, T, A), with evidence T = 1, A = 1. The query
  is P(R | T = 1, A = 1), and S is marginalised out.
- **Challenges**:
  - modelling: a compact joint, i.e. Bayes nets or factor graphs;
  - algorithms: the chain rule and marginalisation, variable elimination, Gibbs sampling.
- **Example link**: the liver-disorder network (BayesFusion demo).
- **Alarm example**:
  - Story: "John calls but Mary doesn't call … is there a burglar?", i.e. P(b | j, ¬m).
    The slides do not answer it.
  - CPTs (each given in full, with +/− rows): P(B) = .001, P(E) = .002;
    P(A|B,E) = .95/.94/.29/.001; P(J|A) = .9/.05; P(M|A) = .7/.01. These are identical to
    the Orion values.
- **Local structures**:
  - Causal chain (forward and backward): evidence passes unless B is instantiated.
  - Common cause: evidence passes unless B is known.
  - Common effect: evidence passes only if B or one of its descendants is instantiated
    ("explaining away"; the figure has a descendant D).
- **D-separation definition**: on every path there is a V such that either the connection
  is serial or diverging and V is known, or it is converging and neither V nor any
  descendant is instantiated. The example is a diamond A→B, A→D, B→C, D→C:
  - A-B-C is serial;
  - A-D-C is serial;
  - B-A-D is diverging;
  - B-C-D is converging.
- **Conditional independence**: P(A|B, C) = P(A|C), equivalently P(A, B|C) = P(A|C)P(B|C).
  Theorem: d-separated given e implies P(A|e) = P(A|B, e).
- **Chain-rule derivation on the A, B → C → D network**: P(ABCD) = P(D|ABC)P(ABC) =
  P(D|C)P(C|AB)P(AB) = P(D|C)P(C|AB)P(A)P(B). The slide justifies each step by a
  d-separation statement.
- **Bayes' rule**: P(A|B) = P(A, B)/P(B) = P(B|A)P(A)/P(B).
- **Icy road** (I → W, I → H; P(I) = .7, P(W|I) = .8/.1, P(H|I) = .8/.1):
  - P(W) = .59;
  - P(I|W) = .95;
  - P(H|W) = .765, said to be "raised from .59". Strictly, the prior for H is also .59 by
    symmetry;
  - P(H|W, ¬I) = P(H|¬I) = .1, since H and W are d-separated given I.
- **Inference by enumeration**: the steps are conditional probability, then the chain rule,
  then marginalisation, then the joint as a product of CPTs. Worked: P(I = 1 | W = 1, H = 0)
  = .112 / (.112 + .027) = .806.
- **Exercises** (no answers given):
  - Draw the network for P(ABCD) = P(D)P(C|D)P(B|CD)P(A|BCD).
  - The LA sprinkler problem:
    - P(S) = .1, P(R) = .2;
    - P(H|R,S) = 1, P(H|R,¬S) = 1, P(H|¬R,S) = .9, P(H|¬R,¬S) = .1;
    - P(W|R) = 1, P(W|¬R) = .2.

    Find P(SRHW), P(H), P(R|H), P(S|H), P(W|H), P(R|WH) and P(S|WH).

**Orion page (practice bank):**

- **History**: Bayes (1763, published by Price), Laplace (1774), Pearl (1985 paper; 1988
  book; Turing Award 2011).
- **Representation**: a DAG plus one conditional probability table (CPT) per node. A node
  with k Boolean parents needs 2^k rows, and each table lists only the "true" row.
- **Chain rule**: P(x1..xn) = Π P(xi | parents(xi)).
- **Three kinds of question**:
  - everything fixed: multiply the table entries;
  - hidden variables, no evidence: sum over the hidden variables;
  - evidence: compute both unnormalised values, then normalise with α = 1/P(e).
- **Independence**: a chain or a fork is blocked by observing the middle node. A collider
  is blocked UNTIL the collider or one of its descendants is observed. This produces
  "explaining away".
- **Size**: the alarm network needs 10 numbers against 31 for the full joint distribution.
- **Applications**: diagnosis, fault-finding, naive Bayes spam filters.
- The exam format: a scenario paragraph, the network given complete with a legend, then
  parts i) to v).

### Past paper: final exam 20 May 2026, Q2(c) influenza network [17 marks]

The network is I → C, I → F, and (C, F) → A. The tables are:
- P(I) = .75.
- P(C|I) = .2; P(C|¬I) = .5.
- P(F|I) = .7; P(F|¬I) = .25.
- P(A|C,F) = .3; P(A|C,¬F) = .25; P(A|¬C,F) = .1; P(A|¬C,¬F) = .35.

The paper asks for 3 decimal places.

- (i) [2 marks] P(C) = .75·.2 + .25·.5 = .15 + .125 = **0.275** (11/40).
- (ii) [3 marks] P(I|C) = .15/.275 = **0.545** (6/11).
- (iii) [5 marks] P(F|C) = Σ_i P(i|C)·P(F|i), because F ⊥ C | I.
  That is (.15·.7 + .125·.25)/.275 = .13625/.275 = **0.495** (109/220 = 0.49545…).
- (iv) [7 marks] By enumeration:
  - P(¬I, C) = Σ_f Σ_a P(¬I)·P(C|¬I)·P(f|¬I)·P(a|C,f) = .25·.5·1·1 = .125.
    A and F sum out to 1, since A is a barren node.
  - P(I, C) = .15.
  - Normalising with α = 1/.275 gives P(I=0|C=1) = **0.455** (5/11). It equals
    1 − (ii).

A's table is a distractor for every part. Show the full double sum anyway, because the
question awards marks for the chain rule and marginalisation.

Verified in `tools/verify_sources.py`, section "FINAL EXAM, 20 May 2026".

**Naive Bayes** is examined in the 2026 exam, Q3(a) (10 marks). It is filed under week
12, because the question sits in the machine-learning section. The notes should link it
here as conditional independence applied to classification.

## Verified facts (exact enumeration, tools/verify_sources.py)

**Alarm network** (P(B) = .001, P(E) = .002, P(A|B,E) = .95/.94/.29/.001,
P(J|A) = .9/.05, P(M|A) = .7/.01):

| Quantity | Value |
|---|---|
| P(¬b, ¬e, a, j, m) | 0.00062811 (the lecture writes this as 0.00062) |
| P(a) | 0.00251644 |
| P(j) | 0.05213898 (lecture: 0.0521) |
| P(b \| j, m) | 0.28417 |
| Numbers stored by the network vs full joint | 10 vs 31 |

**Past paper, student network** (I .7, H .6; G|I .8/.5; U|I,H .9/.3/.5/.1;
E|G,U .9/.5/.7/.3). **Tutorial 7 is this exact question**: the same network, the same
CPTs, and the same five parts in the same order. Its framing is "an instructor wants to
determine whether a student has understood the material, based on exam score". So the
values below are also the Tutorial 7 answers:

| Part | Quantity | Value |
|---|---|---|
| i | P(i, h, g, u, e) | 0.27216 |
| ii | P(g) | 0.71 |
| iii | P(u) | 0.564 |
| iv | P(i \| g) | 0.78873 |
| v | P(e) | 0.6676 |

In part v, P(G, U) = 0.4206 but P(G)·P(U) = 0.40044. The shortcut P(e) from P(g) and P(u)
happens to give the right answer here only because the E table has no interaction term
(0.9 − 0.5 = 0.7 − 0.3). The source states this correctly.

**Practice questions:**

| Q | Results |
|---|---|
| Q3 sprinkler | P(w) = 0.4848; P(s\|w) = 0.75743; P(s\|w,r) = 0.42308 (explaining away) |
| Q5 cloudy | P(r\|w) = 0.70793 |
| Q6 chest | P(l) = 0.1123; P(l\|x) = 0.36277 (base-rate effect); P(s\|x,d) = 0.75014 |
| Q7 car | P(b\|¬s,¬l) = 0.94686; P(b\|¬s) = 0.26665; P(b\|¬l) = 0.72059 |
| Q8 service | P(d) = 0.2019536; P(d\|g) = 0.75318; P(m\|d) = 0.62485; 15 numbers vs 63 |
| Q11 fire | P(a) = 0.08231; P(f\|v) = 0.18563 |
| Q15 harvest | P(y) = 0.6106; P(y\|r) = 0.67905; P(y\|¬r) = 0.5546; P(r\|¬y) = 0.3709 |

**Lecture checks** (section "LECTURE: Bayesian networks"):

| Item | Value |
|---|---|
| Review: P(S\|R=1), P(S) | .8 / .2 and .28 / .72, as on the slide |
| Alarm story P(b \| j, ¬m) (unanswered on the slide) | 0.00513 |
| Icy P(W) | 0.59 |
| Icy P(I\|W) | 0.94915 (slide .95) |
| Icy P(H\|W) | **0.76441**. The slide's .765 comes from using the rounded .95/.05; exactly, (0.8·0.56 + 0.1·0.03)/0.59 = 0.451/0.59 |
| Icy P(H\|W,¬I) | 0.1 |
| Icy P(I=1 \| W=1, H=0) | 0.80576 (= .112/.139; slide .806) |
| LA exercise P(s,r,h,w) | 0.02 |
| LA exercise P(H) | 0.344 |
| LA exercise P(R\|H) | 0.5814 |
| LA exercise P(S\|H) | 0.26744 |
| LA exercise P(W\|H) | 0.66512 |
| LA exercise P(R\|W,H) | 0.87413 |
| LA exercise P(S\|W,H) | 0.15035 (explaining away: it falls from 0.267 once W is seen) |
| Chain-rule exercise | P(D)P(C\|D)P(B\|CD)P(A\|BCD) is the fully connected DAG D→C, D→B, C→B, D→A, C→A, B→A, with no independences |

## Errors and inconsistencies in the source (do NOT copy)

**Lecture slides:**
- **Enumeration slide, line 2**: it writes P(I=1|W=1, H=0) / P(W=1, H=0). The numerator
  must be the joint, P(I=1, W=1, H=0). The final .806 is correct.
- **Icy road P(H|W) = .765**: this is a rounding artefact; the exact value is 0.7644.
  Carry exact values (0.56/0.59) forward.
- **Common-effect slide**: "Without knowing B, finding A does not tell us anything about B"
  should end "about C".
- **Causal-chain slides**: "Transmit evidence from A to C through, unless …" is garbled. It
  means evidence flows through B unless B is instantiated.
- **Variable name typo**: "H: Homes had an accident" should be "Holmes".
- The CPTs are written with +/− rows in full on some slides and as "compact" true-only rows
  on others; both are the same model.

**Orion page:**

The independence tables give the correct verdict in every row. The "Shape" and "Why"
columns are auto-generated and sometimes describe the wrong trail, or contradict the
verdict. Corrected reasoning:

- **Q5, S and R knowing nothing**: the source says "collider", but they are dependent
  because of the FORK S ← C → R. The collider at W is blocked. (Confirmed numerically:
  dependent, and independent given C.)
- **Q9, L and M knowing nothing**: the source says "collider", but they are dependent
  through the fork L ← S → M.
- **Q13, C and B knowing nothing**: the source says "collider", but they are dependent
  through the fork C ← X → B.
- **Q15, G and P knowing nothing**: the source says "collider", but they are dependent
  through the fork G ← R → P.
- **Q15, F and P given Y**: the source says "chain" and "blocked", but they are dependent
  because Y is an observed collider on F → G → Y ← P (with P ← R also in play). Confirmed
  numerically: independent knowing nothing, dependent given Y.
- **Q7, L and G knowing nothing**: the source text says "open", but the only trail is
  L ← B → S ← F → G, and the collider S is unobserved, so the trail is blocked. Independent
  (confirmed).
- **Q14, M and A given D**: the verdict "dependent" is right. The text says "blocked"
  because the chain through D is blocked, but the trail M → D ← T → A is opened by
  observing D.
- **Generic "why" text**: many collider rows repeat "blocked until W is observed" even
  where the verdict is "dependent" for another reason. Always name the specific open trail.
- **Display glitch**: P(¬k|f) is shown as 0.19999999999999996 and P(¬h) as
  0.30000000000000004. Write 0.2 and 0.3.

## Gaps to fill

1. **Certainty factor theory** (MYCIN): CF = MB − MD; the range [−1, 1]; combining rules
   (both positive: CF1 + CF2(1 − CF1); and so on); chaining CFs through rules; the
   criticism compared with probability.
2. **Decisions under uncertainty**: expected utility, MEU, a simple worked decision with a
   utility table (AIMA 13 and 16, intro level).
3. Bayes' rule as a stand-alone tool with base-rate examples (a medical test), apart from
   networks.
4. Optional, but listed for self-learning: Markov chains, sampling methods (approximate
   inference), conditional independence formal definitions.

## Exam conventions and pitfalls

- Write the graph as a list of variables and their parents first.
- Classify the question: fixed, hidden, or evidence.
- Write the factorisation before any numbers.
- For a false value use 1 − the table entry, and write it out.
- Name the hidden variables you are summing over.
- Normalise at the end, showing both unnormalised numbers.
- Check that the posterior and its complement add to 1.
- For independence questions, name the shape, the observed nodes and the specific trail.
  Do not compute anything.

## Guidance for note generation

Use the lecture order as the spine:

1. probability review;
2. Bayes-net definition;
3. the alarm network;
4. chain, fork and collider;
5. d-separation;
6. the chain rule;
7. Bayes' rule;
8. icy road;
9. enumeration;
10. exercises.

Work both lecture exercises in full, since the slides leave them unanswered. Answer the
alarm story's query P(b|j,¬m) = 0.00513.

Use the Orion student network (it is also the lecturer's Tutorial 7) as the exam template, and its 15 questions as practice. Rewrite
the independence explanations correctly, naming the actual open or blocked trail. Add CF
theory and utility sections, since both are named in the catalogue.
