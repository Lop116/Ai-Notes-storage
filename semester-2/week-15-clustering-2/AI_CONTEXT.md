---
week: 15
semester: 2
topic: Unsupervised Learning: Clustering (part 2, practice and interpretation)
coverage: covered
sources: ["Orion: Artificial Intelligence Ch01 K-Means Clustering (practice questions, failure modes)", "Past paper: AI_25-26.pdf (final exam, 20 May 2026, 3 hours, 100 marks), Q3(c) (filed in week 14)"]
readings: []
last_reviewed: 2026-12-12
---

# Week 15: AI context

## Status

This week shares its source with week 14. **All verified numbers, conventions and gaps are
recorded in `../week-14-clustering-1/AI_CONTEXT.md`. Read that file.** This file records
only how the material should be split between the two weeks. The semester 2 class test
comes right after this week, so week 15 notes should double as revision for weeks 11-15.

## Syllabus requirements for this week (catalogue)

- [covered] Formulate real-world problems as unsupervised tasks.
- [covered] Apply clustering algorithms (K-means) to datasets.
- [partial] Interpret and discuss results in terms of patterns, groupings and insights.
  The SSE and elbow method are covered; silhouette and domain interpretation are not.
- [covered] Identify datasets where unsupervised learning is appropriate.

## Suggested split of the material

**Week 14**: the concept, the SSE objective, the algorithm, the 2D lecture example, and
centroid and distance mechanics.

**Week 15**:
- the 1D lecture example run to convergence;
- failure modes: ties (Q6), an empty cluster (Q10), initialisation sensitivity (Q4 vs Q5,
  and Q8 with its bad local minimum), choosing k and the elbow method, k-means++;
- the practice questions;
- other clustering methods (still a gap);
- a revision checklist for the semester 2 class test, covering weeks 11-15.

## Past paper

The 2026 final exam Q3(c) (9 marks) is a k-means trace with Manhattan distance. It is
solved in week 14's file.

## Gaps to fill specific to this week

- A worked elbow example: compute SSE for k = 1, 2, 3 on one small dataset (Q9's data is a
  good choice) and plot it.
- Interpreting clusters in context, for example customer segments, with a short narrative.
- A class-test revision sheet: entropy and gain formulas, the ID3 steps, overfitting
  definitions, and the K-means table layout.

## Guidance for note generation

Do not duplicate week 14. Link to it, and focus on practice, interpretation and revision.
