---
week: 6
semester: 1
topic: Distance measures and heuristics, Edit Distance in NLP
coverage: partial
sources: ["Lecture slides: AI_Dist_measures.pdf (B Durgahee 2025, titled 'Week 5: Distance Measures', 40 pp)"]
readings: ["AIMA Ch 22.1, 22.2", "SLP Ch 2.5"]
last_reviewed: 2026-12-12
---

# Week 6: AI context

## Status

The lecturer's own slides cover this week. They are titled "Week 5", because the
lecturer's numbering runs one week behind the catalogue for weeks 6-9 (see the root
`AI_CONTEXT.md`). The deck covers:

- distance metrics (L1, L2, L∞, Jaccard, cosine);
- edit distance by insert/delete and its link to the LCS;
- the minimum-edit-distance dynamic programming table for intention → execution, with
  substitution cost 2 (the slides call this "Levenshtein");
- the backtrace and alignment.

All worked numbers were recomputed and the full intention/execution table matches cell for
cell. There are two errors: ded(cart, score) is wrong, and the cosine-distance slides mix
two definitions. Dynamic programming in reinforcement learning and in path finding is only
mentioned, and N-grams are not covered.

## Syllabus requirements vs coverage

- [partial] Apply dynamic programming in AI (RL, path finding, NLP). The slides give the
  principle ("avoid solving a subproblem several times; exponential → polynomial") and
  mention MDPs. Only the NLP application is worked through.
- [covered] Implement dynamic programming for the edit-distance measure in NLP:
  initialisation, recurrence, termination, the filled table, the backtrace, and complexity.
- [covered] Distance measures as heuristics. The recap ties them to A*: Manhattan distance
  on 4-direction grids, diagonal (L∞) distance on 8-direction grids.

## Source material received

**AI_Dist_measures.pdf, in slide order:**

1. **Recap of A***: f(n) = g(n) + h(n). You may prefer a "good" path to a perfect one by
   reweighting g or h. On a grid, use Manhattan distance (L1) for 4 directions of movement
   and diagonal/Chebyshev distance (L∞) for 8 directions.
2. **Metric axioms**:
   - M1: d(a, b) ≥ 0 (non-negativity);
   - M2: d(a, b) = 0 iff a = b (identity);
   - M3: d(a, b) = d(b, a) (symmetry);
   - M4: d(a, b) ≤ d(a, c) + d(c, b) (triangle inequality).
3. **Distances on vectors**:
   - L1 = Σ|ai − bi| ("you must stay on the streets").
   - L2 = √Σ(ai − bi)².
   - L∞ = max |ai − bi| ("chessboard distance").
   - Examples: (2, 7) vs (6, 4) gives L2 = 5, L1 = 7, L∞ = 4. A second figure, a(5, 5)
     vs b(9, 8), gives the same three values.
4. **Jaccard**: dJ(A, B) = 1 − |A∩B| / |A∪B|. The slides argue that it satisfies M1-M3,
   and say M4 "requires more effort".
5. **Cosine**:
   - dcos(a, b) = 1 − a·b / (‖a‖‖b‖). It ignores magnitude and compares direction only.
   - Example: x = [1, 2, −1] and y = [2, 1, 1] give dot product 3, both norms √6,
     similarity 1/2, 1 − s = 1/2, and θ = 60°.
   - Exercise: the vectors (3, −1, 2) and (−2, 3, 1).
   - A document example uses word counts for "Dhoni, Cricket, Sachin":
     - Ds (Sachin article) = (10, 50, 200);
     - DD (Dhoni article) = (200, 50, 10);
     - Dd (a subset of DD) = (20, 5, 1).

     A "common words" count (the sum of minimum counts) gives Ds-DD = 70, Ds-Dd = 16 and
     DD-Dd = 26. It wrongly suggests that Ds and DD are the most similar pair. The 3-D
     projection shows that cosine fixes this.
6. **Summary tables of measures**: Euclidean, Manhattan, cosine, Minkowski and Chebyshev,
   then Hamming, Levenshtein (O(n²), "slow"), Jaccard and Sørensen-Dice. For each the
   tables give the application, features and disadvantages.
7. **Edit distance by insertions and deletions only**:
   - mines → smiles = 3 (insert s, delete n, insert l).
   - ded = |a| + |b| − 2·|LCS|. Worked examples: abcde vs acfdeg (LCS acde) gives
     5 + 6 − 8 = 3; aba vs bab (two LCSs, ab and ba) gives 2.
   - Pros and cons: too slow for large documents, and good for short strings such as
     spelling correction. "ded > 3 is pretty large".
   - Exercise: abcdef vs bdaefc.
8. **Dynamic programming and minimum edit distance**:
   - The operations are replace, delete and insert.
   - It is formulated as a search problem: the initial state, the operators, the goal state,
     and the path cost to minimise (the number of edits).
   - D(i, j) is the distance between the prefixes Str1[1..i] and Str2[1..j]. It is
     computed bottom-up.
   - Initialisation: D(i, 0) = i and D(0, j) = j.
   - Recurrence: the minimum of D(i−1, j) + 1 (deletion), D(i, j−1) + 1 (insertion) and
     D(i−1, j−1) + (2 if the characters differ, else 0) (substitution).
   - Termination: D(n, m).
   - With cost 1 for every operation, D(intention, execution) = 5. "If substitutions cost
     2 (Levenshtein)", D = 8.
   - The alignment is I N T E * N T I O N over * E X E C U T I O N, with operations
     d s s _ i s.
   - The full 10 × 10 table is given with backtrace arrows.
   - Performance: O(nm) time, O(nm) space, O(n + m) for the backtrace.
   - Applications: MT and ASR evaluation (word-level S/I/D), named-entity coreference, and
     sequence alignment in computational biology.
   - Exercise: "Compute Levenshtein D(STALL, TABLE) and give the backtrace", with an empty
     grid.

## Verified facts (tools/verify_sources.py, section "LECTURE: Distance measures")

| Item | Value |
|---|---|
| (2,7)-(6,4) and (5,5)-(9,8) | L1 = 7, L2 = 5, L∞ = 4 (both pairs) |
| cos([1,2,−1], [2,1,1]) | 0.5; 1 − cos = 0.5; angle 60° |
| Exercise cos((3,−1,2), (−2,3,1)) | dot product −7, norms √14 each, so cos = −0.5 (angle 120°; 1 − cos = 1.5) |
| Documents: cos(Ds, DD) | 0.1526 |
| Documents: cos(Ds, Dd) | 0.1526 |
| Documents: cos(DD, Dd) | 1.0 (Dd is exactly DD/10) |
| Documents: common-words sums | 70, 16 and 26, as on the slide |
| Insert/delete distance: mines/smiles | 3 |
| Insert/delete distance: abcde/acfdeg | 3 |
| Insert/delete distance: aba/bab | 2 |
| Exercise abcdef/bdaefc | insert/delete distance 4 (LCS length 4, e.g. bdef); Levenshtein with substitution cost 1 is also 4 |
| intention → execution | 5 with substitution cost 1; 8 with substitution cost 2. Every cell of the slide's table matches the computed table for cost 2 |
| Exercise STALL → TABLE, substitution cost 2 | 4. Alignment: delete S; T = T, A = A; insert B; L = L; then the last L → E costs 2 (or delete L and insert E) |
| STALL → TABLE, substitution cost 1 | 3 |

The final row of the STALL → TABLE table with substitution cost 2 is L: 5 4 3 4 3 4. The
code prints the whole table, so it can be used to check a hand-filled grid.

## Errors and inconsistencies in the source (do NOT copy)

- **ded(cart, score) = 4 is wrong.** With insertions and deletions only, the LCS is "cr"
  (length 2), so ded = 4 + 5 − 2·2 = 5. With Levenshtein cost-1 substitutions it is 3.
  No convention gives 4.
- **The cosine slides mix two definitions.** The formula slide defines dcos = 1 − cos θ,
  but then says "d(A, B) ∈ [0, π]", which only holds for the angle definition. The second
  slide writes θ = arccos(1 − p1·p2 / (‖p1‖‖p2‖)), which is wrong: θ = arccos(p1·p2 /
  (‖p1‖‖p2‖)). The worked example ends "θ is 60 degrees, so that is the cosine distance"
  after computing 1 − s = 1/2. In notes, define the cosine similarity s = cos θ, then state
  both distance conventions (1 − s ∈ [0, 2], or the angle θ ∈ [0, π]) and say which one is
  being used.
- **The word "Levenshtein"** is used on the slides for the cost-2 substitution variant
  (following Jurafsky and Martin). In most other texts "Levenshtein" means every cost is 1.
  Always state the substitution cost.
- The edit-distance definition slide says "an operation can delete a letter or insert a
  letter". The later DP slides add replace. Name which operation set a question uses.
- Typo: the title "Longest Common Sequence" should be "Subsequence".
- The bound "compute D(i, j) for all i (0 < i < n)" should read 0 ≤ i ≤ n.

## Gaps to fill

1. Dynamic programming outside NLP: value iteration (week 16) and shortest paths
   (Bellman-Ford or Floyd-Warshall as path finding). Cross-link to week 16.
2. N-grams and corpus-based methods (AIMA 22.1, self-learning) are not in the slides.
3. Hamming distance and Sørensen-Dice appear only in the summary table. Add a one-line
   formula and an example for each.
4. A Python implementation of edit distance with backtrace. The function `edit()` in
   `tools/verify_sources.py` can be adapted.

## Exam conventions and pitfalls

- State the cost convention (substitution 1 or 2; insert/delete only).
- Draw the grid with # (the empty string) in row 0 and column 0, filled with 0..n.
- Fill row by row.
- Mark the backtrace path, and read the alignment from the bottom-right cell back to the
  top-left.
- Write the alignment as two rows with d, i and s markers underneath.
- For a distance question, show each coordinate difference before summing or taking the
  maximum.

## Guidance for note generation

Follow the lecture order: A* recap, metric axioms, L-norms, Jaccard, cosine, edit distance,
DP. Use the lecture's examples, with the corrected values above. Work both exercises
(abcdef/bdaefc and STALL/TABLE) in full, with the table and the backtrace, because the
slides leave them blank. Mention that week 4 (heuristics) relies on Manhattan and
Chebyshev distance.
