---
week: 11
semester: 2
topic: Supervised Learning: Regression & Decision Trees
coverage: partial
sources: ["Orion: Artificial Intelligence Ch02 Decision Trees (ID3 + C4.5)"]
readings: []
last_reviewed: 2026-12-12
---

# Week 11: AI context

## Status

Decision trees are covered in depth: entropy, information gain, ID3 with 10 questions, and
C4.5 (gain ratio, the average-gain filter, numeric thresholds) with 15 questions. Every
gain, split-information value and gain ratio was recomputed and matches. **Regression is
not covered at all.** The scikit-learn and Python side is also missing, and the catalogue
expects code.

## Syllabus requirements vs coverage

- [partial] Explain supervised learning and differentiate it from other paradigms. The
  source contrasts it with unsupervised learning in the K-means chapter, but not formally,
  and not as classification vs regression.
- [partial] Identify and describe common supervised algorithms. Decision trees are covered;
  regression is missing (KNN, SVM and random forest are in week 12).
- [covered] Formulate a supervised problem: features, labels, dataset. PlayTennis and the
  other tables show this.
- [missing] Data preparation: train/test split, normalisation, missing values.
- [covered] Apply a suitable algorithm to a classification problem (decision trees).
- [missing] Regression problems (linear regression, least squares, MSE, regression trees).
- [missing] Implement with Python and scikit-learn (DecisionTreeClassifier with
  criterion="entropy", LinearRegression).

## Source material received (AI Ch02)

**Decision tree structure**: decision nodes, branches and leaves. Every root-to-leaf path is
an if-then rule.

**Entropy**: H(S) = −Σ pᵢ log₂ pᵢ.
- 0 when the set is pure; 1 for an even 2-class split.
- The maximum is log₂(number of classes).
- Treat 0·log 0 as 0.

**Gain**: Gain(S, A) = H(S) − Σ (|Sᵥ|/|S|)·H(Sᵥ).
- The weights are subset size divided by parent size.
- Gain is never negative and never more than H(S).

**ID3**:
- Stop if the node is pure (or take the majority if no attributes are left).
- Otherwise score every remaining attribute and split on the one with the highest gain.
- Recurse, removing the used attribute.
- Gains are recomputed at every node.

**ID3 limitations**:
- greedy, with no backtracking;
- overfits;
- biased toward attributes with many values (e.g. a Day column);
- handles discrete attributes only;
- cannot fit contradictory rows.

**C4.5 (Quinlan 1993)**:
- SplitInfo = −Σ (|Sᵥ|/|S|) log₂(|Sᵥ|/|S|); the class labels are not involved.
- GainRatio = Gain ÷ SplitInfo.
- Average-gain filter: only attributes with gain ≥ the average gain are ranked by ratio.
- Numeric attributes: sort the distinct values, try the midpoints between neighbours, and
  choose the threshold by **gain**, not by ratio. A numeric attribute can be reused deeper
  in the tree.
- Also mentions: missing values (fractional rows), pessimistic post-pruning, rule
  post-pruning.

## Verified facts (tools/verify_sources.py)

**PlayTennis** (14 days, 9 yes and 5 no), H(S) = 0.9403:

| Attribute | Gain | SplitInfo | GainRatio |
|---|---|---|---|
| Outlook | 0.2467 | 1.5774 | 0.1564 |
| Humidity | 0.1518 | 1.0 | 0.1518 |
| Wind | 0.0481 | 0.9852 | 0.0488 |
| Temp | 0.0292 | 1.5567 | 0.0188 |
| Day (identifier) | 0.9403 | 3.8074 | 0.2470 (still wins) |

- Average gain over the 4 real attributes is 0.1190, so only Outlook and Humidity pass the
  filter. Outlook is the root.
- **Sunny subset** gains: Humidity 0.971, Temp 0.571, Wind 0.020, so Humidity is chosen.
- **Rain subset** gains: Wind 0.971, Temp 0.020, Humidity 0.020, so Wind is chosen.
- **Final tree**: Outlook = Overcast → Yes; Sunny → Humidity (High → No, Normal → Yes);
  Rain → Wind (Weak → Yes, Strong → No). 3 decision nodes, 5 leaves, depth 2.
- **Lecture rounding**: the lecture gives 0.2464 for Outlook's gain. The exact value is
  0.2467. The difference is rounding, and either earns the mark.

**Loan table** (10 rows), as (gain, ratio):

| Attribute | Gain | GainRatio |
|---|---|---|
| Purpose | 0.4200 | 0.2216 |
| History | 0.2813 | 0.3192 |
| Employed | 0.1245 | 0.1245 |
| Region | 0.0100 | 0.0067 |

ID3 picks Purpose at the root; C4.5 picks History.

**Support tickets** (11 rows), as (gain, ratio):

| Attribute | Gain | GainRatio |
|---|---|---|
| Channel | 0.4002 | 0.2545 |
| Product | 0.2630 | 0.1327 |
| Contract | 0.1445 | 0.3288 |
| Severity | 0.0328 | 0.0346 |

Contract has the best ratio but is excluded, because its gain is below the average of
0.2101. Channel is the root.

**Numeric thresholds**:
- **Flu, Temp**: the best gain is at 37.5 (gain 0.2781, ratio 0.2781). The best ratio
  would be 36.9 or 38.35 (ratio 0.3275). C4.5 uses 37.5.
- **Delivery, Distance**: the best gain is at 24 (gain 0.6549). The best ratio would be
  16.5 (ratio 0.6724). C4.5 uses 24.

## Errors and inconsistencies in the source

- **Rule tables for numeric trees**: some rows print as "Temp = <= 37.5 and Temp = <= 36.9".
  Write them as "Temp ≤ 37.5 ∧ Temp ≤ 36.9".
- **C4.5 Q3 and later figure headings**: some print "undefined: gain, split information,
  gain ratio" (a missing title).
- **Thresholds in real C4.5**: real C4.5 sets a threshold at the largest data value at or
  below the cut point rather than at a midpoint. Midpoints are the standard taught version,
  so keep them, but a footnote is fine.
- **Chapter numbering**: the K-means chapter is "Ch01" and decision trees "Ch02" in the
  source, but the module teaches decision trees first (week 11) and clustering later
  (weeks 14-15).

## Gaps to fill

1. **Linear regression**: hypothesis h(x) = w₀ + w₁x, least squares/MSE, the normal equation
   or gradient descent intro, interpreting coefficients, and a tiny worked example. Also
   multiple regression, logistic regression for classification, and the R² metric
   (week 17 links to this).
2. **Classification vs regression** definitions and examples.
3. **Data preparation**: train/test split, normalisation and standardisation, missing
   values, encoding categoricals.
4. **scikit-learn code**: DecisionTreeClassifier(criterion="entropy"), plot_tree,
   LinearRegression, train_test_split.
5. Gini impurity (CART) as an alternative to entropy. Common in scikit-learn; brief.

## Exam conventions and pitfalls

- Write class counts as [9+, 5-].
- Show the entropy terms, list every subset with its counts and entropy, and write the
  weights as fractions.
- State the winner explicitly.
- Recompute the gains at every node.
- Mark counts on the tree nodes.
- When classifying a new example, name the path.
- For C4.5, show SplitInfo separately, write the ratio as a fraction, and state the
  average gain and which attributes survive the filter.
- Tie rule: take the attribute that appears first in the table, and say so.

## Guidance for note generation

Use PlayTennis exactly as verified. Put C4.5 under a subsection, and cross-reference week 13
for pruning. Write the regression half from Géron's *Hands-On ML* Ch 4 or AIMA 19.6. Add a
short scikit-learn lab section.
