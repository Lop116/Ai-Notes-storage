---
week: 17
semester: 2
topic: Model Evaluation and Validation: Performance Metrics
coverage: missing
sources: []
readings: []
last_reviewed: 2026-12-12
---

# Week 17: AI context

## Status

No source material has been received for this week yet. Everything below is a plan: the catalogue requirements, related material already in the repo, and what needs a source.

## Syllabus requirements vs coverage

- [missing] Explain the importance of evaluation and validation in ML workflows.
- [missing] Identify and describe key metrics for classification (and regression).
- [missing] Apply train/test split and k-fold cross-validation.
- [missing] Evaluate performance with appropriate metrics, interpret the results, and reflect on the limits of single metrics such as accuracy alone.

## Source material received

None yet.

Related material from other weeks:

- Week 14's SSE and elbow method are clustering evaluation. Week 13 covers overfitting.
- Week 10's chest-clinic x-ray example (P(l|x) = 0.36277) is a good base-rate illustration of why precision differs from sensitivity.

## Verified facts

None yet. Add a section to `tools/verify_sources.py` for every number you write in the notes.

## Errors and inconsistencies in the source

Not applicable yet.

## Gaps to fill

1. Confusion matrix; accuracy, precision, recall, specificity, F1; ROC curve and AUC; worked numbers from a confusion matrix.
2. Regression metrics: MAE, MSE, RMSE, R².
3. Hold-out vs k-fold vs stratified cross-validation; train/validation/test roles; data leakage.
4. Imbalanced data: why accuracy misleads (99% accuracy on a 1% class).
5. scikit-learn: cross_val_score, classification_report, confusion_matrix.

## Guidance for note generation

Expect computation questions on confusion matrices. Verify every metric with code.
When the user sends material for this week, update the front matter (`sources`, `coverage`) and every section of this file before writing notes.
