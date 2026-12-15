---
week: 7
semester: 1
topic: Propositional logic and Predicate logic
coverage: covered
sources: ["Handout: Essential_Translation_FOL.pdf (4 pp, 'Translation Practice and cues')", "Orion: Logic Ch01 What Formal Logic Is", "Orion: Logic Ch02 English to Formal", "Lecture slides: AI_logic.pdf (B Durgahee 2025, 'Week 6: Propositional Logic and Logic Agents', 63 pp)", "Lecture slides: AI_logic_II_m.pdf (B Durgahee 2025, 'Week 7: First Order Logic', 30 pp)", "Image: AIMA Figure 7.11 'Standard logical equivalences' (user-supplied screenshot)", "Tutorial: Tutorial4.pdf ('Tutorial 4: Propositional Logic', 3 pp), Q1-Q4", "Tutorial: Tutorial5.pdf ('Tutorial 5: First Order Logic (FOL)', 2 pp), translations", "Lab: Lab6_propLogic.pdf (KB construction in Python; inference in week 8)", "Past paper: AI_test1_25.26.pdf (class test, semester 1, 3 Oct 2025, 1 hour, 40 marks), Q2(i)"]
readings: ["AIMA Ch 7.1-7.5"]
last_reviewed: 2026-12-15
---

# Week 7: AI context

## Status

**Notes generated (2026-12-15):** `Week07_Logic_Representation_Revision.pdf` (18 pages), built by
`tools/notes/build_week07_pdf.py`. The builder has a truth-table engine and a finite-domain FOL
model checker; every table, model count, verdict and countermodel is computed and asserted, and
the Python TT-ENTAILS listing is executed during the build. It fills these gaps:
- TELL / ASK, entailment ⊨ vs derivation ⊢, soundness and completeness;
- the Wumpus enumeration as a truth table (3 of 8 models; 3 of 128 with AIMA's full R1-R5);
- Orion's translation table with each usual wrong answer and the row that exposes it;
- Fig 7.11 plus Orion's extra laws, four false "laws" with countermodels, Tutorial 4 Q2-Q4;
- CNF steps with the lecture's and AIMA's examples;
- the five lecture FOL exercises answered, each slip refuted by a small model;
- quantifier order and duality checked on all 512 relations over 3 objects;
- the handout's numerical / only / all-but formulas, the class test Q2(i) and Tutorial 5
  translations, and propositionalisation;
- 27 revision questions and 7 practice problems with answers.
New numbers are checked in tools/verify_sources.py, section "WEEK 7 NOTES".

Covered. The Orion pages give propositional translation, connectives and equivalence laws,
with 20 practice questions. The lecturer's slides add the rest:

- **AI_logic.pdf** covers the logical-agent view: models, the knowledge base, the Wumpus
  world, entailment, the vocabulary, truth tables and CNF.
- **AI_logic_II_m.pdf** covers first-order logic: syntax, the quantifiers, FOL models and
  propositionalisation.

A 4-page handout, Essential_Translation_FOL.pdf, adds an English-to-FOL cue table and
covers "only", "any", "none but", numerical quantities with identity, "only/all but
Socrates", and quantifier order. Its formulas were checked by finite models.

Both decks also carry the reasoning half (model checking, inference rules, resolution,
forward chaining, unification and FOL resolution). That half is recorded in week 8.

The lecturer numbers these decks "Week 6" and "Week 7". The catalogue puts logic in weeks 7
and 8, so the lecturer's labels are one week earlier. Gap: the five English-to-FOL translation
exercises are set but not answered.

## Syllabus requirements vs coverage

- [covered] Translate an English sentence into **propositional** logic.
- [covered] Translate an English sentence into **predicate** logic (AI_logic_II_m):
  - terms, predicates, the quantifiers and their duality;
  - why ∃x∀y differs from ∀y∃x;
  - Harry-Potter examples.

  The 5 translation exercises have no answers. Supply them, with the ∀→ / ∃∧ patterns.
- [covered] Evidence: encode a natural-language problem as a logical representation. Week 8
  covers the reasoning half.

## Source material received

**Handout Essential_Translation_FOL.pdf ("Translation Practice and cues"):**
- **Cue table**:

  | English | FOL |
  |---|---|
  | All A's are B's | ∀x (A(x) ⇒ B(x)) |
  | No A's are B's | ∀x (A(x) ⇒ ¬B(x)) |
  | Some A's are B's | ∃x (A(x) ∧ B(x)) |
  | Some A's are not B's | ∃x (A(x) ∧ ¬B(x)) |
  | All and only A's are B's | ∀x (A(x) ⇔ B(x)) |
  | Only A's are B's | the same as "all B's are A's" |
  | Not all A's are B's | the same as "some A's are not B's" |
  | All A's are not B's | the same as "no A's are B's" |

- **"Only"**: "Only B's are A's" ≡ "All A's are B's", i.e. ∀x (A(x) ⇒ B(x)). Example:
  "only bad people are ax-murderers". Venn diagram: the antecedent is the inner circle
  (subset), the consequent the outer circle.
- **"Any"** can be universal ("Any bat is a mammal": ∀) or existential ("If any bats are in
  the room, I'm out": ∃x(bat(x) ∧ inroom(x)) ⇒ out(i)). Paraphrase first.
- **"None but"**: "None but ripe bananas are edible" is
  ∀x ((banana(x) ∧ edible(x)) ⇒ ripe(x)).
- **Numerical expressions with identity**:
  - Zero: ∀x ¬human(x) or ¬∃x human(x).
  - Exactly one: ∃x∀y (human(x) ∧ (human(y) ⇒ x = y)).
  - Exactly two: ∃x∃y∀z (human(x) ∧ human(y) ∧ x ≠ y ∧ (human(z) ⇒ z = x ∨ z = y)).
  - At least one: ∃x human(x). At least two: ∃x∃y (human(x) ∧ human(y) ∧ x ≠ y).
  - At most one: ∀x∀y (human(x) ⇒ (human(y) ⇒ x = y)).
  - At most two: ∀x∀y∀z ((human(x) ∧ human(y) ∧ x ≠ y) ⇒ (human(z) ⇒ z = x ∨ z = y)).
- **"Only Socrates"**: human(socrates) ∧ ∀x (x ≠ socrates ⇒ ¬human(x)). The same pattern
  covers "only Socrates and Plato", "all but Socrates" (¬human(socrates) ∧
  ∀x (x ≠ socrates ⇒ human(x))) and "all but Socrates and Plato".
- **Quantifier order**: the first quantifier quantifies the subject, the rest the objects.
  - ∀x∃y loves(x, y): everyone loves someone.
  - ∃y∀x loves(x, y): someone is loved by everyone.
  - ∀x∃y loves(y, x): everyone is loved by someone.
  - ∃y∀x loves(y, x): someone loves everyone.
- **Ten "attracts" sentences**: everything attracts or is attracted by everything,
  something, nothing; with the mixed quantifier orders 7-10.

**Lecture AI_logic.pdf ("Week 6: Propositional Logic and Logic Agents"), representation part:**
- **Models and knowledge bases**: a model assigns a value to every variable. A KB is a
  collection of rules, observations and things already worked out (Sudoku is the example).
- **Wumpus world**:
  - Percepts: breeze next to a pit, stench next to the Wumpus.
  - Symbols: Bij (breeze), Sij (stench), Pij (pit), Wij (Wumpus).
  - Possible-model diagrams over P1,2, P2,2 and P3,1. The KB is "breeze ⇒ adjacent pit,
    nothing in [1,1], breeze in [2,1]".
  - The query α1, "no pit in [1,2]", is entailed (the KB's models lie inside α1's).
  - The query α2, "no pit in [2,2]", is not entailed.
- **Propositional vs first-order** symbols.
- **Vocabulary**: literal, clause, definite clause, Horn clause; model ("possible world"),
  sentence, KB, query, entailment α ⊨ β, satisfy, satisfiable, valid.
- **Truth tables**:
  - α→β ≡ ¬α∨β;
  - α↔β ≡ (α→β)∧(β→α);
  - number of rows = 2^n, where n is the number of symbols;
  - number of columns = the number of symbols + the number of operators. Example:
    (p∧q)∨r.
- **CNF**: a conjunction of clauses, each a disjunction of literals. Worked conversion:
  A→(W↔B) ⇒ A→((W→B)∧(B→W)) ⇒ … ⇒ (¬A∨¬W∨B)∧(¬A∨¬B∨W).

**Lecture AI_logic_II_m.pdf ("Week 7: First Order Logic"):**
- **Motivation**: propositional logic cannot generalise. Examples: "painting a block green
  makes it green" for every block, and "sterilising a jar kills all bacteria".
- **Syntax**:
  - Terms are constants (Fred, Japan), variables, and functions applied to terms
    (mother-of(John)).
  - Sentences are predicates applied to terms, t1 = t2, ∀v.φ and ∃v.φ, closed under the
    connectives.
- **Examples**: Person(Minerva), House(Gryffindor), ¬House(Minerva), BelongsTo(Minerva,
  Gryffindor).
- **Quantifiers**:
  - ∀x P(x) behaves like P(A)∧P(B)∧…, and ∃x P(x) like P(A)∨P(B)∨….
  - Example: ∀x BelongsTo(x, Gryffindor) → ¬BelongsTo(x, Hufflepuff).
- **Quantifier properties**:
  - ∀x∀y = ∀y∀x and ∃x∃y = ∃y∃x.
  - ∃x∀y Loves(x, y) ≠ ∀y∃x Loves(x, y).
  - Duality: ∀x Likes(x, IceCream) ≡ ¬∃x ¬Likes(x, IceCream), and ∃x Likes(x, Broccoli) ≡
    ¬∀x ¬Likes(x, Broccoli).
- **Translation exercise** (no answers given):
  1. every student knows arithmetic;
  2. some student knows arithmetic;
  3. some course every student has taken;
  4. every even integer > 2 is the sum of two primes;
  5. takes ∧ covers → knows.
- **Models**:
  - In propositional logic a model maps symbols to truth values.
  - In FOL a model maps constants to objects and predicates to sets of tuples.
  - Unique-names assumption: each object has at most one constant. Domain closure: each
    object has at least one constant.
- **Propositionalisation**: with both assumptions, FOL is "syntactic sugar". The
  Student/Person/Creative KB is shown in both forms.
- **Definite clause**: ∀x1…∀xn (a1∧…∧ak) → b. Example: ∀x∀y∀z (Takes(x, y) ∧ Covers(y, z))
  → Knows(x, z).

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

**Image: AIMA Figure 7.11, "Standard logical equivalences"** (α, β, γ are arbitrary
propositional sentences). The 12 laws, as printed:

| # | Law | Name |
|---|---|---|
| 1 | (α∧β) ≡ (β∧α) | commutativity of ∧ |
| 2 | (α∨β) ≡ (β∨α) | commutativity of ∨ |
| 3 | ((α∧β)∧γ) ≡ (α∧(β∧γ)) | associativity of ∧ |
| 4 | ((α∨β)∨γ) ≡ (α∨(β∨γ)) | associativity of ∨ |
| 5 | ¬(¬α) ≡ α | double-negation elimination |
| 6 | (α⇒β) ≡ (¬β⇒¬α) | contraposition |
| 7 | (α⇒β) ≡ (¬α∨β) | implication elimination |
| 8 | (α⇔β) ≡ ((α⇒β)∧(β⇒α)) | biconditional elimination |
| 9 | ¬(α∧β) ≡ (¬α∨¬β) | de Morgan |
| 10 | ¬(α∨β) ≡ (¬α∧¬β) | de Morgan |
| 11 | (α∧(β∨γ)) ≡ ((α∧β)∨(α∧γ)) | distributivity of ∧ over ∨ |
| 12 | (α∨(β∧γ)) ≡ ((α∨β)∧(α∨γ)) | distributivity of ∨ over ∧ |

These are exactly the laws the CNF conversion uses (week 8):
- biconditional elimination (8), then implication elimination (7);
- move ¬ inwards with de Morgan (9, 10) and double negation (5);
- distribute ∨ over ∧ (12).

Orion's list has the same laws plus absorption, idempotence, negation, identity and
domination, which Fig 7.11 does not include.

**Tutorial4.pdf, "Tutorial 4: Propositional Logic", Q1-Q4** (model answers):
- **Q1, translation** (Keanu Reeves, Kirsten Dunst, Spider-Man 2):
  - (i) "starred together": a single atom T. "Together" is a relation between the two,
    so K ∧ D ("Keanu starred" ∧ "Kirsten starred") loses it. Mention both and prefer T.
  - (ii) H → (¬S ∧ ¬A), with H = Keanu is Kirsten's husband, S = Kirsten is single, A =
    Keanu is an actress.
  - (iii) ¬(K ∨ D) ≡ ¬K ∧ ¬D, with K and D = "Spider-Man 2 starred Keanu / Kirsten".
  - (iv) W → (¬C ∧ ¬M), with W = Keanu is a woman, C = Keanu is an actor, M = Keanu is
    married to Kirsten.
- **Q2, model counts over the 4 symbols A-D** (AIMA Ex 7.5-style). Symbols that do not
  appear double the count:
  - (a) (A∧B)∨(B∧C): **6**;
  - (b) A∨B: **12**;
  - (c) A⇔B⇔C: **8**. ⇔ is associative, so both bracketings give 8.
- **Q3.1**: four equivalences to show by truth table. All valid:
  - p∨(p∧q) ≡ p (absorption);
  - ¬(p∨(¬p∧q)) ≡ ¬p∧¬q;
  - (p∧q)→r ≡ p→(q→r) (exportation);
  - ¬(p→q) ≡ p∧¬q.
- **Q4, validity** (AIMA Ex 7.10). Valid: a, d, e, f, g. Neither: b, c, h. None is
  unsatisfiable.
  - (b) Smoke ⇒ Fire is false when Smoke = T and Fire = F.
  - (c) is the "inverse" fallacy: Smoke = F, Fire = T makes it false.
  - (e) holds because (S∧H)⇒F ≡ ¬S∨¬H∨F ≡ (S⇒F)∨(H⇒F).
  - (g) Big ∨ Dumb ∨ ¬Big∨Dumb contains Big∨¬Big.
  - (h) is false when Big = F and Dumb = T.

**Tutorial5.pdf: FOL translations** (the resolution parts are in week 8):
- Q1(a): Father(Tom, Jane), Father(Bob, Anne), ∀x∀y Father(x,y) → Parent(x,y). Query
  ∃z Parent(z, Jane).
- Q1(b), the Hoofers Club (predicates as given: S, M, L):
  - Member(Tony) ∧ Member(ShiKuo) ∧ Member(Ellen);
  - ∀x Member(x) → S(x) ∨ M(x);
  - ∀x M(x) → ¬L(x, Rain);
  - ∀x S(x) → L(x, Snow);
  - ∀y L(Ellen, y) → ¬L(Tony, y);
  - ∀y ¬L(Tony, y) → L(Ellen, y);
  - L(Tony, Rain) ∧ L(Tony, Snow).
  - Query: ∃x Member(x) ∧ M(x) ∧ ¬S(x).
- Q2:
  - ∀x Food(x) → Likes(Ravi, x);
  - Food(Apple) ∧ Food(Chicken);
  - ∀x∀y Eats(x,y) ∧ ¬Killed(x) → Food(y);
  - Eats(Ajay, Peanuts) ∧ Alive(Ajay);
  - ∀x Eats(Ajay, x) → Eats(Rita, x);
  - plus the implied ∀x Alive(x) → ¬Killed(x).
- Q3:
  - Mother(Lulu, Fifi), Alive(Lulu);
  - ∀x∀y Mother(x,y) → Parent(x,y);
  - ∀x∀y Parent(x,y) ∧ Alive(x) → Older(x,y) (see Errors for the reading).
- Q4, Marcus:
  - Person(Marcus), Pompeian(Marcus);
  - ∀x Pompeian(x) → Roman(x);
  - Ruler(Caesar);
  - ∀x Roman(x) → Loyalto(x, Caesar) ∨ Hate(x, Caesar);
  - ∀x∃y Loyalto(x, y);
  - ∀x∀y Person(x) ∧ Ruler(y) ∧ Tryassassinate(x,y) → ¬Loyalto(x,y);
  - Tryassassinate(Marcus, Caesar).
- Second "Q4", horses (Rich & Knight-style):
  - ∀x∀y Horse(x) ∧ Dog(y) → Faster(x,y);
  - ∃y Greyhound(y) ∧ ∀z (Rabbit(z) → Faster(y,z));
  - ∀y Greyhound(y) → Dog(y);
  - ∀x∀y∀z Faster(x,y) ∧ Faster(y,z) → Faster(x,z);
  - Horse(Harry), Rabbit(Ralph).

### Past paper: class test 3 Oct 2025, Q2(i) FOL translation [5 marks]

1. Star Trek, Star Wars and The Matrix are science-fiction movies:
   SciFi(StarTrek) ∧ SciFi(StarWars) ∧ SciFi(Matrix)
2. Every student loves Star Trek or Star Wars:
   ∀x Student(x) ⇒ Loves(x, StarTrek) ∨ Loves(x, StarWars)
3. Some students do not love Star Trek:
   ∃x Student(x) ∧ ¬Loves(x, StarTrek)
4. All students who love Star Trek also love The Matrix:
   ∀x Student(x) ∧ Loves(x, StarTrek) ⇒ Loves(x, Matrix)
5. Every student loves some science-fiction movie:
   ∀x Student(x) ⇒ ∃y SciFi(y) ∧ Loves(x, y)

The handout's cue rules apply: ∀ goes with ⇒, ∃ goes with ∧, and in 5 the ∃y sits inside
the scope of ∀x. Part (ii), the proof, is in week 8.

## Verified facts

**Tutorial 4 Q2-Q4** (section "TUTORIAL 4"):
- Model counts 6 / 12 / 8.
- All four Q3.1 equivalences are valid.
- Q4 verdicts: a valid, b neither, c neither, d valid, e valid, f valid, g valid,
  h neither.

From the FOL handout (tools/verify_sources.py, section "HANDOUT: Essential translation to
FOL", by finite-model checking):
- Every numerical, "only Socrates" and "all but Socrates" formula is true exactly when
  intended, on every subset of a 4-element domain.
- For the 10 "attracts" sentences, checked against all 512 relations on a 3-element domain:
  - 1 ≡ 2, 3 ≡ 4 and 5 ≡ 6, since swapping same-type quantifiers changes nothing;
  - 7, 8, 9 and 10 are pairwise **not** equivalent (7 ≢ 9, 8 ≢ 10, 7 ≢ 8), since
    mixed-quantifier order matters.

From the lecture (tools/verify_sources.py, section "LECTURE: Propositional logic"):
- Wumpus KB over P1,2, P2,2 and P3,1: 3 of the 8 models satisfy it. KB ⊨ ¬P1,2 holds;
  KB ⊨ ¬P2,2 does not.
- A→(W↔B) is equivalent to (¬A∨¬W∨B)∧(¬A∨¬B∨W) under all 8 assignments.

From the AIMA Fig 7.11 image (tools/verify_sources.py, section "IMAGE: AIMA Fig 7.11"):
- All **12 equivalences are valid**: both sides agree under every assignment of α, β, γ.
- For contrast, three common wrong "laws" were checked:
  - the converse, (α⇒β) ≡ (β⇒α): **not** an equivalence;
  - the inverse, (α⇒β) ≡ (¬α⇒¬β): **not** an equivalence;
  - the negated implication, ¬(α⇒β) ≡ (α∧¬β): valid. It is an Orion law that Fig 7.11
    omits.

From the Orion pages:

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

**Tutorial 4:**
- Q3.1(4) "¬(p → q) ≡ p ∧ (¬(q)" has an unbalanced parenthesis. It means p ∧ ¬q.
- Q1(ii) "Keanu Reeves is not an actress" and Q1(iv) "he isn't an actor" are deliberate
  traps: use distinct symbols for "actor" and "actress".
- Q4 refers to "the equivalence rules uploaded on the module classroom". That is most
  likely AIMA Fig 7.11, already transcribed in this file.

**Tutorial 5:**
- Two questions are numbered "Question 4" (Marcus, then horses). Call the second one Q5
  in notes.

- **FOL handout notation is mixed**: & and ∧, | and ∨, ~ and ¬, != and ≠, => and ⇒, and
  an upper-case X in "∀X (A(x) ⇒ B(x))". In notes, use ¬ ∧ ∨ ⇒ ⇔ ≠ consistently, with
  lower-case variables.
- **FOL handout, "at least two"**: the explanation is cut off ("There is a y.").
  Complete it: "there is an x and a different y that are both human".
- **FOL handout, "exactly two"**: the formula has unbalanced parentheses. The verified
  form is the one written above.

- **AI_logic_II_m, existential example**: the slide writes ∃x. House(x) ∧ ¬BelongsTo(Minerva,
  x) and reads it as "Minerva belongs to a house". The ¬ is a typo; the correct formula is
  ∃x. House(x) ∧ BelongsTo(Minerva, x). (With the ¬ the formula means "there is a house
  Minerva does not belong to".)
- **AI_logic, model-checking slides**: the symbol key changes between slides. Earlier
  slides use P = raining and Q = Tuesday; the model-checking slides use P = Tuesday and
  Q = raining. The truth table is unaffected.
- **AI_logic, wording**: "Number of rows = 2n" in the extracted text is 2^n on the slide.
  Write 2^n.

- Minor: Logic Ch01 calls Philo of Megara part of the Stoic circle. He belonged to the
  Dialectical school, though the Stoics built on his conditional. This is not exam-relevant.
- Gödel's completeness theorem was in his 1929 dissertation and published in 1930.
  Either year is acceptable.

## Gaps to fill

1. **Answers to the 5 FOL translation exercises.** The handout's cue table gives the
   patterns. Expected answers:
   1. ∀x (Student(x) → Knows(x, Arithmetic))
   2. ∃x (Student(x) ∧ Knows(x, Arithmetic))
   3. ∃y (Course(y) ∧ ∀x (Student(x) → Takes(x, y)))
   4. ∀x (Even(x) ∧ x > 2 → ∃y∃z (Prime(y) ∧ Prime(z) ∧ x = y + z))
   5. ∀x∀y∀z (Student(x) ∧ Takes(x, y) ∧ Course(y) ∧ Covers(y, z) → Knows(x, z))
   Also cover the common mistakes: ∀ with ∧, and ∃ with →.
2. A worked Wumpus truth-table enumeration: 3 of the 8 models satisfy the KB, and all
   have ¬P1,2 (verified). The slides show only the model diagrams.
3. TELL and ASK are named but not explained; use AIMA 7.1. Cover entailment ⊨ vs
   derivation ⊢.

## Exam conventions and pitfalls

- Marks are given for the key as well as the formula.
- Bracket compound conditions once and reuse them.
- Read the formula back as English to check it.
- When asked whether two formulas are equivalent, give either a chain of laws or the
  single row where they differ.
- One law per line in a rewrite, with the law named.

## Guidance for note generation

Order the notes like the lecture:

1. models and the KB;
2. the Wumpus world;
3. the vocabulary;
4. truth tables;
5. CNF;
6. FOL syntax;
7. the quantifiers;
8. FOL models;
9. propositionalisation.

Use the lecturer's examples: Harry Potter, Minerva and Gryffindor, Alice and Bob.

Present the equivalence laws as the Fig 7.11 table (name each law the way AIMA does), then
add Orion's extra laws (absorption, idempotence, negated implication, and so on) beneath it.

Keep the Orion Ch02 translation table and its "usual wrong answer" pattern, and apply the
same style to FOL (the key, the formula, the wrong answer, the model that exposes it).
Treat the Ch01 history as a short background section; it was also proposed as support for
week 1.

Inference (model checking, rules, resolution, chaining, unification) goes in week 8.

Use Tutorial 4 Q1-Q4 as the propositional practice set (translation, model counting,
equivalence by truth table, validity). Use the Tutorial 5 translations as the FOL
translation practice, and point to week 8 for the resolution proofs.

Lab 6 (week 8) is the practical for building a propositional KB in Python: Symbol,
And, Or, Not, Implication. Point there from the representation notes.
