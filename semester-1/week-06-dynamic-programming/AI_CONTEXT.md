---
week: 6
semester: 1
topic: Distance measures and heuristics, Edit Distance in NLP
coverage: missing
sources: []
readings: ["AIMA Ch 22.1, 22.2", "SLP Ch 2.5"]
last_reviewed: 2026-12-12
---

# Week 6: AI context

## Status

No source material has been received for this week yet. Everything below is a plan: the catalogue requirements, related material already in the repo, and what needs a source.

## Syllabus requirements vs coverage

- [missing] Apply dynamic programming in AI (reinforcement learning, path finding, NLP).
- [missing] Implement dynamic programming for the edit-distance measure in NLP.

## Source material received

None yet.

Related material from other weeks:

- Week 16 (value and policy iteration) is dynamic programming as well. Cross-link the two.

## Verified facts

None yet. Add a section to `tools/verify_sources.py` for every number you write in the notes.

## Errors and inconsistencies in the source

Not applicable yet.

## Gaps to fill

1. Dynamic programming principles: overlapping subproblems, optimal substructure, memoisation vs tabulation.
2. Minimum edit distance (Levenshtein), following SLP 2.5: insertion, deletion and substitution costs (SLP uses substitution cost 2); the DP table filled cell by cell; backtrace and alignment. Worked example intention → execution (distance 8 with sub = 2, or 5 with sub = 1).
3. Other distance measures and heuristics: Hamming, Jaccard, cosine.
4. Corpus-based methods and N-grams (self-learning; AIMA 22.1 is language models).
5. Python implementation of edit distance.

## Guidance for note generation

Exam questions will ask for a filled DP table. State the cost convention explicitly, because SLP and many slides differ (sub cost 1 or 2). Verify tables with code.
When the user sends material for this week, update the front matter (`sources`, `coverage`) and every section of this file before writing notes.
