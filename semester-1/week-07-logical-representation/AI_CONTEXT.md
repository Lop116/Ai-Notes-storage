---
week: 7
semester: 1
topic: Propositional logic and Predicate logic
coverage: partial
sources: ["Orion: Logic Ch01 What Formal Logic Is", "Orion: Logic Ch02 English to Formal"]
readings: ["AIMA Ch 7.1-7.5"]
last_reviewed: 2026-12-12
---

# Week 7: AI context

## Status

Propositional logic is covered thoroughly: translating English into formulas, the
connectives, and the equivalence laws, with 20 practice questions. **Predicate (first-order)
logic is missing entirely.** There are no quantifiers, predicates or English-to-FOL
translations, even though the lecture title and the learning outcome both name predicate
logic.

## Syllabus requirements vs coverage

- [covered] Translate an English sentence into **propositional** logic.
- [missing] Translate an English sentence into **predicate** logic (∀, ∃, predicates,
  constants, functions, quantifier scope, "all A are B" as ∀x(A(x)→B(x)), "some A are B" as
  ∃x(A(x)∧B(x))).
- [covered] Evidence: encode a natural-language problem as a logical representation. Week 8
  covers the reasoning half.

## Source material received

**Logic Ch01 (background, light exam weight):**
- Validity (form) vs truth (statement) vs soundness (valid plus true premises).
- Syntax (proof rules) vs semantics (assignments).
- History: Aristotle, the Stoics and Chrysippus, Philo's reading of the conditional,
  Leibniz, Boole and De Morgan (1847), Frege (1879), Gödel completeness (1929) and
  incompleteness (1931), Tarski (1933), Gentzen (1934), Church and Turing (1936,
  first-order logic undecidable).
- Logic in AI: the Logic Theorist (1956, proved 38 of the first 52 Principia theorems),
  McCarthy's Advice Taker (1958), Robinson's resolution (1965), DPLL, Prolog, SAT and SMT
  solvers.
- Propositional logic is decidable; first-order logic is not.
- 12 short-answer practice questions.

**Logic Ch02 (core):**
- **Atoms**: a letter stands for one whole statement with no connective inside it. The
  letter is always positive, and the negation is written explicitly.
- **Write the key.** Use capital letters.
- **Connective truth tables**: P→Q is false only when P = T and Q = F.
- **Translation table**:
  - "P only if Q" is P→Q.
  - "P if Q" is Q→P.
  - A necessary condition goes on the right; a sufficient condition on the left.
  - "P unless Q" is P∨Q, which is the same as ¬Q→P.
  - "no P without Q" is P→Q.
  - "neither" is ¬P∧¬Q.
  - "not both" is ¬(P∧Q).
  - "P, otherwise Q" is ¬P→Q.
- **Equivalence laws**: implication, equivalence (two forms), negated implication, De
  Morgan, double negation, contrapositive, commutative, associative, distributive,
  absorption, idempotent, negation, identity, domination.
- 12 translation questions (with the usual wrong answer and the row that exposes it) and 8
  rewrite questions, each step naming its law.

## Verified facts

The following were checked by truth table (tools/verify_sources.py):
- **De Morgan**: valid.
- **Exportation** P→(Q→R) ≡ (P∧Q)→R: valid.
- **Converse** (P→Q)→(Q→P): invalid; countermodel P = F, Q = T.
- **(P∨Q)→(P∧Q)**: invalid; countermodel P = T, Q = F.
- **Q11 translation**: ((S∧W)→O)∧(¬(S∧W)→I) is NOT equivalent to the common wrong answer
  with ¬S∧¬W. They differ at S = T, W = F, O = T, I = F (among other rows).

The 8 rewrite chains (absorption, De Morgan, contrapositive, P∧(Q∨¬Q), and so on) are
standard identities and are correct.

## Errors and inconsistencies in the source

- Minor: Logic Ch01 calls Philo of Megara part of the Stoic circle. He belonged to the
  Dialectical school, though the Stoics built on his conditional. This is not exam-relevant.
- Gödel's completeness theorem was in his 1929 dissertation and published in 1930.
  Either year is acceptable.

## Gaps to fill

1. **Predicate logic** (this is the biggest gap):
   - syntax, and quantifier translation patterns;
   - common mistakes: ∀ with ∧ instead of →, and ∃ with → instead of ∧;
   - nested quantifiers and their order (∀x∃y vs ∃y∀x);
   - negating quantifiers (¬∀ ≡ ∃¬);
   - worked English-to-FOL examples, for instance from AIMA Ch 8 (this week's readings stop
     at Ch 7).
2. Propositional models, entailment and truth-table enumeration as in AIMA 7.4 (the
   wumpus-world style). The source uses truth trees instead.
3. Knowledge-base vocabulary used by AIMA: KB, TELL and ASK, entailment ⊨ vs derivation ⊢.

## Exam conventions and pitfalls

- Marks are given for the key as well as the formula.
- Bracket compound conditions once and reuse them.
- Read the formula back as English to check it.
- When asked whether two formulas are equivalent, give either a chain of laws or the
  single row where they differ.
- One law per line in a rewrite, with the law named.

## Guidance for note generation

Use Ch02's translation table and the "usual wrong answer" pattern. Write the predicate-logic
section from AIMA Ch 8 using the same style (a key, the formula, the wrong answer, and the
model that exposes it). Treat Ch01 history as a short background section; it was also
proposed as support for week 1.
