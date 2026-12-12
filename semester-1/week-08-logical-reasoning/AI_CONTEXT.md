---
week: 8
semester: 1
topic: Resolution and theorem proving, Rule-based Expert Systems
coverage: partial
sources: ["Orion: Logic Ch03 Inference Rules", "Orion: Logic Ch04 Truth Trees"]
readings: ["AIMA Ch 8.1-8.3", "AIMA Ch 9.1, 9.2, 9.4, 9.5"]
last_reviewed: 2026-12-12
---

# Week 8: AI context

## Status

The sources teach **natural deduction** (a forward proof, one named rule per line) and
**truth trees** (semantic tableaux). Both are solid and verified. The catalogue, however,
asks explicitly for **conversion to clausal form and resolution**, and the lecture title
includes rule-based expert systems. None of those appear in the sources. The class test
for semester 1 comes right after this week.

## Syllabus requirements vs coverage

- [missing] Convert a logic statement into clausal form (CNF). This means: eliminate ↔ and
  →, push ¬ inward, standardise variables, Skolemise, drop ∀, distribute ∨ over ∧.
- [missing] Apply resolution to a set of logic statements to answer a query (refutation:
  add the negated query and derive the empty clause; unification for first-order logic).
- [partial] Encode a natural-language problem symbolically and reason with it to answer a
  query. Natural deduction and truth trees both do this, for propositional logic only.
- [missing] Rule-based expert systems: forward and backward chaining, production rules,
  conflict resolution, examples such as MYCIN.
- [missing] First-order inference: unification, generalised modus ponens (AIMA Ch 9).

## Source material received

**Logic Ch03, inference rules:**
- **Proof format**: numbered lines, each citing the rule and its source lines, e.g.
  "M.P. 2, 5".
- **Rule abbreviations**: M.P., M.T., H.S., D.S., Simp., Conj., Add., D.N., Contra.,
  Sw. (switcheroo: P→Q ⇔ ¬P∨Q), Bicond. (elimination and introduction), DeM.
- **Conditional proof**: assume the antecedent, derive the consequent, then discharge.
  Lines inside the assumption cannot be cited afterwards.
- **Fallacies**: affirming the consequent, and denying the antecedent. Both have the
  countermodel P = F, Q = T.
- **Lecture proof**: from ¬S∧C, ¬S→¬W, ¬W→A, A→E, derive E: Simp. 1, then M.P. three times.
- 20 practice proofs.

**Logic Ch04, truth trees (Beth, Hintikka 1955; α/β from Smullyan):**
- **α rules stack**: ¬¬P, P∧Q, ¬(P∨Q), ¬(P→Q).
- **β rules split**: P∨Q, ¬(P∧Q), P→Q, P↔Q, ¬(P↔Q).
- **Order**: apply every α rule before any β rule.
- **Branches**: a branch closes (✗) on P and ¬P; an open branch (○) gives a model.
- **What to start the tree from**: the formula itself for satisfiability, ¬A for validity,
  ¬(A↔B) for equivalence, and premises ∧ ¬conclusion for an argument.
- **A complete answer has four parts**: the root, the tree, a mark under every branch, and
  a verdict sentence with the countermodel.
- 20 practice trees. The tool's default example is ¬(¬(P∧Q)↔(¬P∨¬Q)).

## Verified facts (truth tables, tools/verify_sources.py)

- Valid: De Morgan, exportation, constructive dilemma.
- Invalid, with countermodel P = F, Q = T: affirming the consequent, denying the
  antecedent, the converse.
- Invalid, with countermodel P = T, Q = F (P = F, Q = T also works): (P∨Q)→(P∧Q).

The lecture proof checks out line by line. All 20 truth-tree verdicts agree with full
truth tables:

| Questions | Verdict |
|---|---|
| Q1-Q5, Q8-Q16 | valid |
| Q6 (the converse) | invalid; countermodel P = F, Q = T |
| Q7 | invalid; countermodel P = T, Q = F |
| Q17-Q19 | unsatisfiable |
| Q20 | satisfiable, with P = T, Q = F or P = F, Q = T |

## Errors and inconsistencies in the source

- No logical errors found.
- The rule name "switcheroo (Sw.)" is the Orion site's own term. The usual names are
  "material implication" or "implication law". Use the lecturer's term if it is known;
  otherwise give both.
- The source says its proof tool "settles 8 of the 20 questions". That is irrelevant to
  the notes.

## Gaps to fill (high priority, examined and before the class test)

1. **CNF conversion**, with propositional and first-order worked examples, including
   Skolemisation.
2. **Resolution refutation**: the clause set, resolving complementary literals, the empty
   clause □, and a resolution tree diagram. Unification and the most general unifier for
   first-order logic.
3. **Forward chaining vs backward chaining** on Horn clauses, and rule-based expert systems
   (production rules, working memory, inference engine, conflict resolution, MYCIN).
4. **Theorem proving**: soundness and completeness of resolution (in brief).

## Exam conventions and pitfalls

- One rule per line, citing the rule and the line numbers.
- Take conjunctions apart first (Simp.).
- From P→Q and ¬P, nothing follows. From P→Q and Q, nothing follows.
- To show invalidity, give a countermodel rather than a failed proof.
- In trees: write ¬¬P → P as its own line, mark every branch, and finish with a verdict
  sentence.

## Guidance for note generation

Keep the natural-deduction and truth-tree material; the lecturer appears to teach the
inference-rule style, since the source calls ¬S∧C … ⊢ E "the proof from the lecture". Add
a full CNF and resolution section from AIMA 7.5 (propositional) and 9.5 (first-order),
plus forward and backward chaining from AIMA 7.5.4 and 9.3-9.4. Ask the user for the
lecture slides on resolution and expert systems if they have them.
