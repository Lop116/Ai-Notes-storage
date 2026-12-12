---
week: 10
semester: 1
topic: Probabilistic Representation and Reasoning (Conditional Independence, Bayesian Networks)
coverage: covered
sources: ["Orion: Artificial Intelligence Ch04 Bayesian Networks"]
readings: ["AIMA Ch 13.1-13.5"]
last_reviewed: 2026-12-12
---

# Week 10: AI context

## Status

Covered thoroughly. The source works the lecture's burglar-alarm network, a full past-paper
question (the student network) and 15 practice questions. **Every probability was
recomputed by exact enumeration and matches.** The independence ("d-separation") tables
contain explanation errors: the verdicts are right, but the shape label and the "why" text
are sometimes wrong (details below). Missing: certainty factor theory, and decisions using
utility.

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
E|G,U .9/.5/.7/.3):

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

## Errors and inconsistencies in the source (do NOT copy)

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

Use the alarm network as the spine and the student network as the exam template. Rewrite
the independence explanations correctly, naming the actual open or blocked trail. Add CF
theory and utility sections, since both are named in the catalogue.
