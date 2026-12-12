---
week: 14
semester: 2
topic: Unsupervised Learning: Clustering (part 1, concept and K-means)
coverage: covered
sources: ["Orion: Artificial Intelligence Ch01 K-Means Clustering", "Past paper: AI_25-26.pdf (final exam, 20 May 2026, 3 hours, 100 marks), Q3(c)"]
readings: []
last_reviewed: 2026-12-12
---

# Week 14: AI context

## Status

K-means is covered in depth: the concept, the objective (SSE), the algorithm, the lecture's
2D and 1D examples, failure modes, an exam technique section, 10 practice questions and a
24-item self-test. **Every run was recomputed with exact fractions, and all clusters,
centroids, iteration counts and SSE values match.** Other clustering methods are not
covered (hierarchical clustering, DBSCAN, and so on). Neither are scikit-learn code or
cluster-quality metrics beyond SSE.

Week 14 holds the concept and algorithm; week 15 holds practice and interpretation. Both
draw on the same source.

## Syllabus requirements vs coverage

- [covered] Explain unsupervised learning and distinguish it from supervised learning
  (there is a comparison table in the source).
- [partial] Describe common unsupervised techniques. Only K-means is described.
- [covered] Formulate real-world problems as unsupervised tasks. Applications named:
  customer segmentation, image colour reduction, document grouping.
- [covered] Apply K-means to a dataset by hand.
- [partial] Interpret the results: the SSE and elbow method are covered; silhouette is not.
- [covered] Explain the purpose and limitations of clustering: initialisation, the choice
  of k, empty clusters, local minima.

## Source material received (AI Ch01)

**Objective**: SSE = Σⱼ Σ_{p∈Cⱼ} ‖p − μⱼ‖². No square root. The mean minimises squared
distance, which is why the update step uses the mean.

**Algorithm**:
1. Take k and the initial centroids (both are given in exam questions).
2. Assign each point to the nearest centroid by Euclidean distance.
3. Move each centroid to the mean of its points, coordinate by coordinate.
4. Stop when no point changes cluster. One iteration is one assign step plus one update
   step.

**Termination**: SSE never increases, and there are finitely many partitions, so the
algorithm always stops.

**Conventions**:
- Ties go to the lower-numbered cluster, and you must say so.
- An empty cluster keeps its old centroid.
- Compare squared distances to avoid rounding issues.
- Display 2 decimal places but carry exact fractions (for example 11/3) forward.

**Pitfalls**:
- Initialisation decides which local minimum you reach (Q5 vs Q8).
- k is a choice, not a discovery (the elbow method; SSE = 0 when k = n).
- k-means++ spreads out the initial centroids.
- The lecture's 1D slide stops at iteration 3, which is **not** converged.

### Past paper: final exam 20 May 2026, Q3(c) k-means with Manhattan distance [9 marks]

Points: (1,1), (1,2), (2,1), (2,2), (4,4), (5,5), (9,9), (10,9). k = 3. Seeds: (1,1),
(5,5), (9,9).

**Iteration 1.** Manhattan distances to the three seeds:
- (1,1) 0/8/16; (1,2) 1/7/15; (2,1) 1/7/15; (2,2) 2/6/14.
- (4,4) 6/2/10; (5,5) 8/0/8.
- (9,9) 16/8/0; (10,9) 17/9/1.

Clusters: {(1,1), (1,2), (2,1), (2,2)}, {(4,4), (5,5)}, {(9,9), (10,9)}.
New centres: **(1.5,1.5), (4.5,4.5), (9.5,9)**.

**Iteration 2.** No point changes cluster, so the algorithm has converged after 2
iterations.

The median (k-medians) update gives the same centres here. Explain the algorithm in
steps: choose k and the seeds; assign each point to the nearest centre; recompute each
centre as its cluster's mean; repeat until no assignment changes.

Verified in `tools/verify_sources.py`, section "FINAL EXAM, 20 May 2026".

## Verified facts (exact arithmetic, tools/verify_sources.py)

SSE is computed against the centroids used in each iteration's assignment step.

**2D lecture example**: A1(2,10), A2(2,5), A3(8,4), B1(5,8), B2(7,5), B3(6,4), C1(1,2),
C2(4,9); k = 3; initial centroids A1, B1, C1.
- **Final clusters**: {A1, B1, C2}, {A3, B2, B3}, {A2, C1}.
- **Final centroids**: (11/3, 9) ≈ (3.67, 9), (7, 13/3) ≈ (7, 4.33), (1.5, 3.5).
- **Steps**: 4 assignment steps.
- **SSE per iteration**: 67 → 29 → 19.69 → 14.33.
- **Changes**: C2 moves to cluster 1 at iteration 2; B1 moves at iteration 3.
- A worked distance: A1 to (5, 8) is √13 ≈ 3.61.

**1D lecture example**: {2, 4, 10, 12, 3, 20, 30, 11, 25}; k = 2; initial centroids 2 and 4.
- **Final clusters**: {2, 3, 4, 10, 11, 12} and {20, 25, 30}.
- **Final centroids**: 7 and 25, after 5 steps.
- **SSE per iteration**: 1523 → 372.75 → 333 → 267.86 → 150.
- **Tie**: the point 3 is tied at iteration 1 and goes to C1.
- **The lecture slide** shows the iteration-3 state, {2, 4, 10, 3} / {12, 20, 30, 11, 25}
  with centroids 3 and 18. That is not final.

**Practice questions:**

| Q | Data / start | Final clusters | Centroids | Steps | SSE sequence |
|---|---|---|---|---|---|
| Q3 | {1,2,3,10,11,12}, start 1, 12 | {1,2,3}, {10,11,12} | 2, 11 | 2 | 10 → 4 |
| Q4 | P1-P6, start P1, P4 | {P1,P2,P3}, {P4,P5,P6} | (4/3, 4/3), (25/3, 25/3) | 2 | 4 → 2.67 |
| Q5 | same points, start P1, P2 | same as Q4 | same as Q4 | 3 | 284 → 20.69 → 2.67 |
| Q6 | {1,3,5,7,9}, start 1, 9 (5 is tied, goes to C1) | {1,3,5}, {7,9} | 3, 8 | 2 | 24 → 10 |
| Q7 | Q1-Q7, start Q1, Q2 | {Q1,Q2,Q3}, {Q4..Q7} | (4/3, 4/3), (5.5, 4.25) | 3 | 100 → 13.15 → 9.08 |
| Q8 | {1,2,3,50,51,52,100,101}, k = 3, start 1, 2, 3 | {1}, {2,3}, {50,51,52,100,101} | 1, 2.5, 70.8 | 3 | 25927 → 3582.25 → 2943.3 (a bad local minimum) |
| Q9 | R1-R7, start R1, R4 | {R1,R2,R3}, {R4..R7} | (7/3, 7/3), (7.5, 7.5) | 2 | 6 → 3.33 |
| Q10 | {1,2,3,4}, k = 3, start 1, 2, 100 | {1,2}, {3,4}, {} (C3 stays empty at 100) | 1.5, 3.5, 100 | 3 | 5 → 2 → 1 (2 is tied at iteration 2) |

## Errors and inconsistencies in the source

- No numerical errors.
- The Euclidean-distance row of the summary table is cut off in the pasted text
  ("and $"). The 1D form is |x₂ − x₁|.

## Gaps to fill

1. Other clustering methods (the self-learning list includes "Clustering techniques"):
   - hierarchical/agglomerative clustering with single, complete and average linkage, and
     dendrograms;
   - DBSCAN, in brief;
   - K-medoids, as a contrast.
2. Cluster evaluation: silhouette coefficient, and the elbow plot drawn out. The source only
   describes the elbow method.
3. Feature scaling before K-means. Distance is scale-sensitive.
4. scikit-learn: KMeans(n_clusters, init="k-means++", n_init), the inertia_ attribute
   (which is the SSE), and fit_predict.

## Exam conventions and pitfalls

- Write down k, the distance function and the initial centroids first.
- One table per iteration: a row per point, a column per centroid, and a cluster column.
- Show one distance calculation in full, and mark the minimum in each row.
- Compute each new centroid with its sums shown, e.g. (2 + 5 + 4)/3.
- The final unchanged table is required.
- State the final clusters and centroids on their own line.
- Announce ties and empty clusters.
- If the question asks for N iterations, stop at N and say so.

## Guidance for note generation

Use the 2D lecture example as the main worked example, with full tables. Its numbers are
verified above. Use the 1D example to show the "slide is not converged" point. Add
hierarchical clustering and silhouette from Géron Ch 9 or another reliable source.
