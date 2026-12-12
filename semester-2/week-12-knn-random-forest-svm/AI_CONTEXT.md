---
week: 12
semester: 2
topic: KNN, Random Forest & Support Vector Machines
coverage: partial
sources: ["Past paper: AI_25-26.pdf (final exam, 20 May 2026, 3 hours, 100 marks), Q3(a)-(b)"]
readings: []
last_reviewed: 2026-12-12
---

# Week 12: AI context

## Status

No lecture material has been received yet. The only source is the 2026 final exam's Q3(a)-(b): naive Bayes and 1-NN on a categorical cars dataset (16 marks). Both questions are solved and verified below. Random forest and SVM are still missing.

## Syllabus requirements vs coverage

- [missing] Identify and describe common supervised learning algorithms.
- [missing] Select and apply suitable algorithms to classification and regression tasks.
- [missing] Implement supervised models in Python with scikit-learn.

## Source material received

### Past paper: final exam 20 May 2026, Q3 [Section B]

**Dataset.** Ten cars. Columns: Price, Maintenance cost, Size of boot, Safety score →
Acceptability.

| # | Price | Maintenance cost | Size of boot | Safety score | Acceptable |
|---|---|---|---|---|---|
| 1 | very high | high | medium | high | no |
| 2 | very high | medium | small | high | yes |
| 3 | high | very high | big | high | no |
| 4 | high | medium | medium | medium | yes |
| 5 | medium | very high | small | low | no |
| 6 | medium | very high | big | medium | yes |
| 7 | medium | high | medium | medium | no |
| 8 | medium | high | medium | high | yes |
| 9 | low | very high | big | low | no |
| 10 | low | very high | big | medium | yes |

There are 5 yes and 5 no. The test cars are:
- x1 = (very high, very high, big, medium);
- x2 = (low, medium, small, high).

**Q3(a) naive Bayes** [marked "5 × 2"]:
- x1:
  - yes: .5 · 1/5 · 2/5 · 2/5 · 3/5 = 0.0096.
  - no: .5 · 1/5 · 3/5 · 2/5 · 1/5 = 0.0048.
  - Result: **yes** (P = 2/3).
- x2:
  - yes: .5 · 1/5 · 2/5 · 1/5 · 2/5 = 0.0032.
  - no: P(maintenance = medium | no) = 0/5, so the score is 0.
  - Result: **yes**.
  - Point out the zero-frequency problem. With Laplace smoothing (+1, k = number of
    values per attribute), x2 is still yes (0.0039 vs 0.0013) and x1 is still yes
    (0.0078 vs 0.0052).

**Q3(b) 1-NN** [marked "3 × 2"]. The paper names no distance. For categorical data use
**Hamming (overlap) distance**: the count of attributes that differ.
- x1: the distances to rows 1-10 are 3,3,2,3,3,1,3,4,2,1. Rows 6 and 10 tie at 1 and both
  are yes, so **yes**.
- x2: the distances are 3,1,3,3,3,4,4,3,3,3. Row 2 is nearest, so **yes**.

Caution: with an ordinal encoding (low=1 … very high=4; small=1, medium=2, big=3) and
Euclidean distance, x1's nearest neighbour becomes row 3 (√2), so the answer is **no**.
x2 stays yes (row 8). State the metric in the answer.

Verified in `tools/verify_sources.py`, section "FINAL EXAM, 20 May 2026".

Related material from other weeks:

- The week 11 decision-tree material (verified) is the base learner for random forests.

## Verified facts

See the past-paper section above: every number there is reproduced by `tools/verify_sources.py`. Add a section for any new number you write in the notes.

## Errors and inconsistencies in the source

- 2026 exam Q3(a) is marked "[5 x 2 marks]" for two predictions, and Q3(b) "[3 x 2 marks]".
  Read these as 5 and 3 marks per prediction (10 and 6 in total).
- Q3(b) names no distance measure for categorical attributes, and the x1 answer depends on
  it (Hamming: yes; ordinal Euclidean: no). Say which measure you use.
- Q3(a) x2 has a zero count (maintenance = medium never occurs with "no"). The unsmoothed
  answer is still correct, but mention Laplace smoothing.

## Gaps to fill

1. KNN (partly answered by the past paper; still needs lecture material): distance metrics, choosing k, feature scaling, majority vote/averaging, a worked hand example, cost of lazy learning.
2. Random forest: bagging, bootstrap samples, random feature subsets, out-of-bag error, feature importance.
3. SVM: maximum margin, support vectors, soft margin and C, the kernel trick (linear, RBF), an intuitive 2D example.
4. When to use which, and scikit-learn code for each (KNeighborsClassifier, RandomForestClassifier, SVC).

## Guidance for note generation

No catalogue readings are given. Use Géron Ch 5 (SVM), Ch 7 (ensembles) and AIMA 19.7-19.8. Verify KNN hand examples with code.
When the user sends material for this week, update the front matter (`sources`, `coverage`) and every section of this file before writing notes.
