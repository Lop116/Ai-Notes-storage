---
week: 12
semester: 2
topic: KNN, Random Forest & Support Vector Machines
coverage: missing
sources: []
readings: []
last_reviewed: 2026-12-12
---

# Week 12: AI context

## Status

No source material has been received for this week yet. Everything below is a plan: the catalogue requirements, related material already in the repo, and what needs a source.

## Syllabus requirements vs coverage

- [missing] Identify and describe common supervised learning algorithms.
- [missing] Select and apply suitable algorithms to classification and regression tasks.
- [missing] Implement supervised models in Python with scikit-learn.

## Source material received

None yet.

Related material from other weeks:

- The week 11 decision-tree material (verified) is the base learner for random forests.

## Verified facts

None yet. Add a section to `tools/verify_sources.py` for every number you write in the notes.

## Errors and inconsistencies in the source

Not applicable yet.

## Gaps to fill

1. KNN: distance metrics, choosing k, feature scaling, majority vote/averaging, a worked hand example, cost of lazy learning.
2. Random forest: bagging, bootstrap samples, random feature subsets, out-of-bag error, feature importance.
3. SVM: maximum margin, support vectors, soft margin and C, the kernel trick (linear, RBF), an intuitive 2D example.
4. When to use which, and scikit-learn code for each (KNeighborsClassifier, RandomForestClassifier, SVC).

## Guidance for note generation

No catalogue readings are given. Use Géron Ch 5 (SVM), Ch 7 (ensembles) and AIMA 19.7-19.8. Verify KNN hand examples with code.
When the user sends material for this week, update the front matter (`sources`, `coverage`) and every section of this file before writing notes.
