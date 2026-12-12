---
week: 17
semester: 2
topic: Model Evaluation and Validation: Performance Metrics
coverage: partial
sources: ["Lecture slides: AI_knowledge_represntation.pdf, slides 27-37 (B Durgahee 2025; the ML overview and evaluation part of the semester-1 KR deck)", "Past paper: AI_25-26.pdf (final exam, 20 May 2026, 3 hours, 100 marks), Q4(b)-(c)"]
readings: []
last_reviewed: 2026-12-12
---

# Week 17: AI context

## Status

Partly covered by the closing slides of the semester-1 knowledge-representation deck
(week 9's source). They cover:

- the supervised-learning pipeline and the 5-step approach;
- error rate and accuracy;
- the confusion matrix with TPR, TNR, FNR and FPR;
- precision, recall and the F-measure;
- four qualitative "good or bad test or classifier" pictures.

There are no numeric examples, and no material on cross-validation, regression metrics or
ROC. A dedicated week 17 lecture is still expected.

## Syllabus requirements vs coverage

- [partial] Explain the importance of evaluation and validation in ML workflows. Only the
  pipeline diagram (preprocessing, learning, evaluation, prediction) and "how predictive is
  the model?" are given.
- [partial] Identify and describe key metrics for classification (and regression).
  Classification metrics are covered; regression metrics are missing.
- [missing] Apply train/test split and k-fold cross-validation.
- [partial] Evaluate performance with appropriate metrics, interpret the results, and
  reflect on the limits of single metrics such as accuracy alone. The "bad medical test" and
  "bad document classifier" slides make the accuracy-misleads point qualitatively, with no
  numbers.

## Source material received

**AI_knowledge_represntation.pdf, slides 27-37:**
- **Pipeline**:
  - preprocessing: feature extraction and scaling, selection, dimensionality reduction,
    sampling, and the train/test split;
  - learning: model selection, cross-validation, performance metrics, hyperparameter
    optimisation;
  - evaluation, then prediction.
- **Five steps**:
  1. define the problem;
  2. collect labelled data;
  3. choose an algorithm class;
  4. choose an optimisation metric;
  5. choose an evaluation metric.
- **Error rate** = errors / instances on the test set; accuracy = 1 − error rate.
- **Confusion matrix** (rows are actual, columns are predicted; a = TP, b = FN, c = FP,
  d = TN):
  - TPR (sensitivity) = TP/(TP+FN);
  - TNR (specificity) = TN/(TN+FP);
  - FNR = FN/(TP+FN) = 1 − TPR;
  - FPR = FP/(TN+FP) = 1 − TNR;
  - accuracy = (TP+TN)/(TP+TN+FP+FN).
- **F-measure**:
  - precision p = TP/(TP+FP);
  - recall r = TP/(TP+FN) = TPR;
  - F = 2rp/(r+p), which "tends to be closer to the smaller of precision and recall".
- **Qualitative cases**:
  - A good medical test has high accuracy, TPR and TNR.
  - A bad medical test has very high accuracy, TPR 100% and TNR 0%.
  - A bad document classifier has high accuracy, TPR 100% and high TNR, but about half of
    its positive predictions are false, so precision is ≤ 50%.
  - The F-measure pictures contrast recall 100% with precision ≤ 50%, and precision 100%
    with very high recall.

Related material from other weeks:

- Week 14's SSE and elbow method are clustering evaluation. Week 13 covers overfitting.
- Week 10's chest-clinic x-ray example (P(l|x) = 0.36277) is a good base-rate illustration of why precision differs from sensitivity.

### Past paper: final exam 20 May 2026, Q4(b)-(c) [8 + 3 marks]

A classifier was run on 500 logins: 60 actually suspicious (the positive class) and 440
normal. It flagged 90, of which 45 were truly suspicious. It predicted 410 normal, of
which 395 were truly normal.

(i) **TP = 45, FP = 45, TN = 395, FN = 15.** Checks: TP + FN = 60 and TN + FP = 440.

(ii) Precision = 45/90 = **0.5**.

(iii) Recall = 45/60 = **0.75**.

Not asked, but useful: accuracy 0.88, F1 0.6, specificity 0.898.

(c) For screening for a life-threatening disease, **recall** matters more. A false
negative (a missed sick patient) costs far more than a false positive, which is resolved
by a follow-up test.

Verified in `tools/verify_sources.py`, section "FINAL EXAM, 20 May 2026".

## Verified facts

None yet. Add a section to `tools/verify_sources.py` for every number you write in the notes.

## Errors and inconsistencies in the source

- **"A bad medical test" slide**: TNR = 0% means every negative is misclassified, but the
  caption says it "classifies incorrectly half of the − records". With TNR 0% and TPR 100%,
  the test predicts + for everything. Accuracy then equals the positive prevalence, so it is
  "very high" only when positives dominate. Explain this rather than copying the caption.

## Gaps to fill

1. Confusion matrix; accuracy, precision, recall, specificity, F1; ROC curve and AUC; worked numbers from a confusion matrix.
2. Regression metrics: MAE, MSE, RMSE, R².
3. Hold-out vs k-fold vs stratified cross-validation; train/validation/test roles; data leakage.
4. Imbalanced data: why accuracy misleads (99% accuracy on a 1% class).
5. scikit-learn: cross_val_score, classification_report, confusion_matrix.

## Guidance for note generation

Expect computation questions on confusion matrices. Verify every metric with code.
When the user sends material for this week, update the front matter (`sources`, `coverage`) and every section of this file before writing notes.
