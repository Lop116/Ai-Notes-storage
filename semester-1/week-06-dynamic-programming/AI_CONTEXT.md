---
week: 6
semester: 1
topic: Distance measures and heuristics, Edit Distance in NLP
coverage: partial
sources: ["Lecture slides: AI_Dist_measures.pdf (B Durgahee 2025, titled 'Week 5: Distance Measures', 40 pp)", "Tutorial: Tutorial2.pdf ('TUTORIAL 2: Distance Measures and Dynamic Programming', 2 pp)", "Lab: Lab2_DP.pdf ('Lab2: Distances and Dynamic Programming', 3 pp; header 'CSE3090Y Semester II, Feb 11, 2018, B. Durgahee')", "Class notebook: Artificial_Intelligence__260922_100935.pdf (291 pp: the lecturer's decks for weeks 1-6 with the user's handwritten class annotations, Tutorial 1, Tutorial 1a and a minimax tutorial), pp. 188-228"]
readings: ["AIMA Ch 22.1, 22.2", "SLP Ch 2.5"]
last_reviewed: 2026-12-15
---

# Week 6: AI context

## Status

**Notes generated (2026-12-15):** `Week06_Distances_and_DP_Revision.pdf` (16 pages), built by
`tools/notes/build_week06_pdf.py`. Every number, DP table, backtrace and alignment is computed by
the builder and asserted against the verified results below; the three Lab 2 code listings are
executed during the build. It fills these gaps:
- Hamming and Sørensen-Dice with examples, and a Hamming walk-through of 2026 exam Q3(b);
- which measures are metrics, with a proof that 1 − cos θ breaks the triangle inequality;
- the DP idea (optimal substructure, overlapping subproblems), with call counts for the lab's
  plain recursion (67,570,078 for 11 × 11 letters vs 144 table cells);
- both blank lecture exercises worked in full (abcdef/bdaefc = 4; STALL → TABLE = 4 with
  substitution cost 2, 3 with cost 1, with tables and backtraces);
- DP outside NLP: grid path finding and Bellman-Ford sweeps as a preview of value iteration;
- 26 revision questions and practice problems with answers.

The new numbers are checked in `tools/verify_sources.py`, section "WEEK 6 NOTES".

The lecturer's own slides cover this week. They are titled "Week 5", because the
lecturer labels the topics of catalogue weeks 6-9 one week earlier (see the root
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

**Tutorial2.pdf, "TUTORIAL 2: Distance Measures and Dynamic Programming".** Despite the
title, every question is about distance measures; there is no DP or edit-distance
question. The text follows Phillips, *Mathematical Foundations for Data Analysis*
(documents to sets).
- Q1(a): the Jaccard similarity of A = {0,1,2,5,6} and B = {0,2,3,5,7,9}.
- Background: bag of words vs k-grams (k-shingles), word level and character level.
  - Documents: D1 "I am Sam.", D2 "Sam I am.", D3 "I do not like green eggs and ham.",
    D4 "I do not like them, Sam I am."
  - The sheet lists the 2-grams and the character 3-grams of D1∪D2.
- Q1(b): JS for every pair of D1-D4, using each document's own 2-grams.
- The CBOW idea: for each occurrence of a word, count every other word within distance
  r. Corpus: "I am Sam Sam I am I do not like green eggs and ham I do not like them Sam I
  am", r = 2, coordinates (I, am, Sam, do, not, like, green, eggs, and, ham, them).
  - v1(like) = (0,0,0,1,1,0,1,1,0,0,0): do, not, green, eggs.
  - v2(like) = (0,0,1,1,1,0,0,0,0,0,1): do, not, them, Sam.
- Q1(c): the cosine distance between v1 and v2.

**Lab2_DP.pdf, "Lab2: Distances and Dynamic Programming"** (Python with NumPy and NLTK):
- **Problem 1**:
  - (a) Run the given recursive edit distance `edDistRecursive(x, y)` (unit costs:
    insert, delete, substitute 1) on 'Shakespeare' and 'shake spear'.
  - (b) Time it.
  - Then run the top-down memoised version `edDistRecursiveMemo` (memo keyed by (len(x),
    len(y))), time it, and say what you deduce.
  - Practice: write a bottom-up DP version with `numpy.zeros((len(x)+1, len(y)+1),
    dtype=int)` and time it.
- **Problem 2, NLTK**: `nltk.metrics.distance.edit_distance` and `jaccard_distance`.
  - S1 (the original): "It might help to re-install Python if possible."
  - S2 "It can help to install Python again if possible."
  - S3 "It can be so helpful to reinstall C++ if possible."
  - S4 "help It possible Python to re-install if might."
  - S5 "I love Python programming."
  - (a) Edit distance from S1 to each sentence: which were plagiarised?
  - (b) Jaccard distance, after converting to sets, e.g. `set('mapping')`.
  - (c) What do you deduce? Which two sentences are most similar?

**Class notebook (pp. 188-228)**:
- The class answer for abcdef vs bdaefc (insert/delete only) is "2 ins, 2 del" = 4. This
  matches the verified answer.
- The cosine slide's "1 − s = 1/2 … θ is 60 degrees, so that is the cosine distance" is
  ticked without comment. The two-definition issue stands (see Errors).
- The INTENTION/EXECUTION backtrace table (p. 223) is annotated with the alignment path.

## Verified facts (tools/verify_sources.py, section "LECTURE: Distance measures")

**Lab 2** (section "LAB 2"; Problem 2 cross-checked against nltk 3.10):
- Problem 1: ed('Shakespeare', 'shake spear') = **3**: S→s, insert a space, delete the
  final e.
  - The plain recursion makes **67,570,078 calls**; it took about 10 s in this
    environment. Timing depends on the machine.
  - The memoised version solves each (i, j) prefix pair once: at most 121 results.
  - The bottom-up table is 12 × 12 = 144 cells, O(mn).
  - **Deduction**: DP turns an exponential recursion into O(mn) by reusing subproblem
    results (memoisation).
- Problem 2:

  | S1 vs | Edit distance (characters) | Jaccard dist., character sets | Jaccard dist., word sets (punctuation removed) |
  |---|---|---|---|
  | S2 | **14** | 0.1818 | 0.4545 |
  | S3 | 19 | 0.36 | 0.7143 |
  | S4 | 32 | **0.0** | **0.0** |
  | S5 | 33 | 0.2273 | 0.9091 |

  - (a) By edit distance, **S2** is the plagiarised one (fewest edits). S4 looks unrelated
    (32) because its words are shuffled.
  - (b)/(c) Jaccard ignores order. **S4 uses exactly the same words (and characters) as
    S1, so its distance is 0: S1 and S4 are the most similar.** S4 is a reordered copy that
    edit distance misses.
  - Conclusion: use edit distance for near-identical strings and Jaccard (sets) for
    reordered content. Character sets are too coarse: S2 and S5 also score low.
  - Splitting on spaces without removing punctuation gives 0.4 for S4, because
    'possible.' ≠ 'possible'. Strip punctuation first.

**Tutorial 2** (section "TUTORIAL 2"):
- Q1(a): A∩B = {0, 2, 5}, A∪B = {0,1,2,3,5,6,7,9}. **JS = 3/8 = 0.375** (Jaccard
  distance 0.625).
- Q1(b), per-document 2-gram sets:
  - D1 {I am, am Sam}; D2 {Sam I, I am};
  - D3 {I do, do not, not like, like green, green eggs, eggs and, and ham} (7);
  - D4 {I do, do not, not like, like them, them Sam, Sam I, I am} (7).

| Pair | JS |
|---|---|
| D1, D2 | 1/3 ≈ 0.333 |
| D1, D3 | 0 |
| D1, D4 | 1/8 = 0.125 |
| D2, D3 | 0 |
| D2, D4 | 2/7 ≈ 0.286 |
| D3, D4 | 3/11 ≈ 0.273 |

- The character 3-grams of D1∪D2 ({iam, ams, msa, sam, ami, mia}, 6 of them) match the
  sheet.
- Q1(c): both CBOW vectors were rebuilt from the corpus and match the sheet.
  - v1·v2 = 2, ‖v1‖ = ‖v2‖ = 2, so **cos θ = 0.5**.
  - **Cosine distance 1 − cos θ = 0.5**. The angle is θ = 60° = π/3 rad (the angular
    distance).
  - This is the lecture's own cosine example ("θ is 60 degrees"), so the same mixing of
    definitions applies (see Errors). State both numbers.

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

**Lab 2:**
- `D = zeros((param1,param2, dtype=int)` has a misplaced parenthesis. It should be
  `zeros((len(x)+1, len(y)+1), dtype=int)`.
- The header is from an older module ("CSE3090Y Semester II, Feb 11, 2018"). The content
  still applies.
- "Subproblems (D[i, j]s) can be reused…" is garbled in the PDF text. It means: reusing
  solutions to subproblems is memoisation.
- The S3 and S4 strings have stray spaces ("possible. " and "might ."). Taken literally,
  they shift the edit distances by 1 (20 and 33).

**Tutorial 2:**
- **The 2-gram list for D1∪D2∪D3∪D4 is not the union of the documents' 2-grams.**
  - It contains [Sam Sam] and [am I], which only appear if the four documents are glued
    into one corpus.
  - Glued that way, the corpus has 15 distinct 2-grams; the sheet's list of 14 omits
    [ham I].
  - The true union of the per-document sets has 12. Use the per-document sets for Q1(b).
- A stray footnote marker: "D1∪D2∪D3∪D4 1".
- The title promises dynamic programming, but there is no DP question. The edit-distance
  practice is in the lecture deck.
- "Cosine distance" is not defined on the sheet; see the lecture's mixed definitions
  below.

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

Use Tutorial 2 as the Jaccard and cosine practice set (answers above). Show the per-
document 2-gram sets explicitly, because the sheet's union list is misleading.

Add a "Lab 2" section: the three versions of edit distance (recursive, memoised,
bottom-up) with the call count and timing argument, then the plagiarism table showing
why edit distance and Jaccard disagree on S4.
