---
week: 13
semester: 2
topic: Supervised Learning: Overfitting and Pruning
coverage: partial
sources: ["Orion: Artificial Intelligence Ch02 Decision Trees (sections 'What ID3 does not do' and 'What else C4.5 adds')", "Past paper: AI_25-26.pdf (final exam, 20 May 2026, 3 hours, 100 marks), Q4(d)"]
readings: []
last_reviewed: 2026-12-12
---

# Week 13: AI context

## Status

Only touched on. The decision-trees source mentions that ID3 overfits, and names pre-pruning
(a gain threshold), C4.5 pessimistic post-pruning and rule post-pruning. It has no worked
example, no definitions of underfitting or bias-variance, and nothing on cross-validation.
Most of this week has to be written fresh.

## Syllabus requirements vs coverage

- [missing] Define overfitting and distinguish it from underfitting.
- [partial] Explain the causes and consequences of overfitting. The source covers only
  trees grown to purity and leaves that hold noise.
- [missing] Identify signs of overfitting from training vs testing performance (a learning
  curve, or tree depth plotted against accuracy).
- [partial] Apply mitigation strategies. Pruning is named; cross-validation is not covered
  here (week 17 has it).

## Source material received (excerpts in AI Ch02)

- "A tree that fits the training data perfectly is not evidence of anything."
- **Remedies named**: pruning (cutting branches that do not hold up on unseen data) and
  early stopping (when a split's gain is below a threshold).
- **C4.5 post-pruning**: grow the tree to purity, then replace a subtree with a leaf if the
  leaf's estimated error is no worse. The estimate is deliberately pessimistic, because it
  comes from the training data.
- **Rule post-pruning**: one rule per path, drop conditions independently, order the
  surviving rules.
- **Related limitation**: ID3's bias toward many-valued attributes. The Day column gets the
  maximum gain while learning nothing, which is itself an overfitting example.
- **ID3 vs C4.5 trees for the loan table**: both have 3 decision nodes and 7 leaves, and
  both fit all 10 rows. Accuracy on the training data cannot separate them.

### Past paper: final exam 20 May 2026, Q4(d) [1 + 2 marks]

"99% training accuracy but only 60% validation accuracy."

(i) The phenomenon is **overfitting**: high variance.

(ii) The model has memorised the training data, noise included, so it does not
generalise. Deployed on new data, it will perform near the validation figure or worse,
not 99%. Remedies: more data, regularisation, pruning, early stopping, a simpler model,
cross-validation.

## Verified facts

The Day-column example (gain 0.9403, ratio 0.2470, a 14-leaf tree) was verified. See the
week 11 AI_CONTEXT.md for all the decision-tree numbers.

## Errors and inconsistencies in the source

None. The coverage is just thin.

## Gaps to fill

1. Definitions: overfitting (high variance) vs underfitting (high bias), and the
   bias-variance trade-off.
2. Diagnosis: the gap between training and test accuracy, and learning or validation curves.
3. **Reduced-error pruning**, worked on a small tree with a validation set. Also
   cost-complexity pruning (scikit-learn ccp_alpha) and pre-pruning parameters (max_depth,
   min_samples_leaf).
4. Cross-validation as a mitigation; link to week 17.
5. Regularisation (L1 and L2) in brief, plus more data and simpler models.
6. Real-world implications, which are an assessment criterion. Examples: medical models,
   credit scoring.
7. Optional: a scikit-learn experiment comparing max_depth values.

## Exam conventions and pitfalls

The assessment criteria ask the student to "appropriately apply at least two mitigation
techniques". Answers should name and apply two techniques concretely, for example pruning
plus k-fold cross-validation.

## Guidance for note generation

Reuse the week 11 trees as the running example, for instance pruning the PlayTennis tree or
the Day-column tree. Write the theory from Géron Ch 4 and 6 or AIMA 19.4.
