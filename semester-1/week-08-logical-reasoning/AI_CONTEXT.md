---
week: 8
semester: 1
topic: Resolution and theorem proving, Rule-based Expert Systems
coverage: partial
sources: ["Orion: Logic Ch03 Inference Rules", "Orion: Logic Ch04 Truth Trees", "Lecture slides: AI_logic.pdf (B Durgahee 2025, 'Week 6', inference half)", "Lecture slides: AI_logic_II_m.pdf (B Durgahee 2025, 'Week 7: First Order Logic', inference half)", "Image: Rules of inference table (Calcworkshop, user-supplied screenshot)", "Image: AIMA Figure 7.11 standard logical equivalences (CNF laws; detail in week 7)", "Tutorial: Tutorial4.pdf ('Tutorial 4: Propositional Logic', 3 pp), Q3.2, Q5-Q10", "Tutorial: Tutorial5.pdf ('Tutorial 5: First Order Logic (FOL)', 2 pp), resolution", "Lab: Lab6_propLogic.pdf ('Lab6 - Propositional Logic', 3 pp; harry.py, logic.py, model checking, Clue)", "Class notebook: Artificial_Intelligence__260922_100935.pdf (291 pp: the lecturer's decks for weeks 1-6 with the user's handwritten class annotations, Tutorial 1, Tutorial 1a and a minimax tutorial), pp. 229-291 (logic deck; almost no annotations)", "Past paper: AI_test1_25.26.pdf (class test, semester 1, 3 Oct 2025, 1 hour, 40 marks), Q2(ii)", "Past paper: AI_25-26.pdf (final exam, 20 May 2026, 3 hours, 100 marks), Q2(b)"]
readings: ["AIMA Ch 8.1-8.3", "AIMA Ch 9.1, 9.2, 9.4, 9.5"]
last_reviewed: 2026-12-15
---

# Week 8: AI context

## Status

**Notes generated (2026-12-15):** `Week08_Inference_and_Resolution_Revision.pdf` (21 pages), built
by `tools/notes/build_week08_pdf.py`. The builder replays every proof: a natural-deduction
checker (each derived line must be entailed by the lines it cites), propositional and
first-order resolution with unification (occurs check), forward and backward chaining, a
production-system interpreter and certainty-factor arithmetic. The Clue listing is executed
during the build. It fills these gaps:
- backward chaining on the lecture's rules 1-7, with the loop on P that rule 4 causes, and a
  forward vs backward comparison;
- rule-based expert systems: architecture, the recognise-act cycle, conflict-resolution
  strategies, a worked rule base (specificity picks R5, then R7 gives "tiger"), MYCIN and
  certainty factors;
- the Curiosity homework (translation and CNF of all six sentences) and the Und/Gt exercise;
- generalised modus ponens named, plus AIMA unification examples and the occurs check;
- Skolemisation shown to preserve satisfiability (all 64 models of a 2-object domain);
- truth trees, conditional proof, the corrected Modus Tollens row;
- 30 revision questions and 7 practice problems with answers.
New numbers are checked in tools/verify_sources.py, section "WEEK 8 NOTES".

Mostly covered now. The lecturer's slides supply what the Orion pages lacked:

- propositional CNF and resolution refutation (with a Wumpus resolution graph);
- forward chaining on definite clauses;
- theorem proving framed as search;
- substitution and unification;
- FOL conversion to CNF with Skolemisation;
- the full "Curiosity killed the cat" FOL resolution proof.

Every example was re-checked. Truth tables or code confirm each entailment, and every FOL
resolution step was re-derived by unification. One substitution label on the last step is
wrong.

The Orion pages still provide natural deduction and truth trees. Still missing are
**rule-based expert systems** (week 9's slides give only a short overview), backward
chaining as an algorithm, and conflict resolution.

## Syllabus requirements vs coverage

- [covered] Convert a logic statement into clausal form (CNF):
  - propositional: A→(W↔B);
  - FOL: eliminate →, move ¬ inwards, standardise variables, Skolemise, drop ∀,
    distribute ∨ over ∧.
- [covered] Apply resolution to answer a query:
  - KB ∧ ¬α → empty clause, with a propositional example and a Wumpus example;
  - FOL resolution with unification (Curiosity/Tuna).
- [covered] Encode a natural-language problem symbolically and reason with it to answer a
  query. Examples: Und/Gt/Party, Curiosity, Harry Potter.
- [partial] Rule-based expert systems. Forward chaining is in AI_logic. Rule-based, case-based
  and model-based systems are described in week 9's slides. Backward chaining is defined in
  one line only. Conflict resolution, the MYCIN example and certainty factors are missing.
- [covered] First-order inference: substitution, unification, most general unifier, and
  FOL resolution. Generalised modus ponens is implied by the failed P(alice) example but not
  named.

## Source material received

**Lecture AI_logic.pdf, inference half:**
- **Inference**: deriving new sentences from old ones. A proof demonstrates entailment.
  There are two methods, model checking and theorem proving.
- **Model checking**: enumerate all models; KB ⊨ α iff α is true in every model where the
  KB is true.
  - Example KB: (P∧¬Q)→R, P, ¬Q. Query: R.
  - The full 8-row table is shown. The KB is true only in the row P = T, Q = F, R = T,
    where R holds, so KB ⊨ R.
- **Theorem proving as search**:
  - initial state = the starting KB;
  - actions = inference rules;
  - transition = the new KB;
  - goal test = the statement to prove;
  - path cost = the number of proof steps.
- **Forward chaining**: repeated modus ponens on definite clauses until nothing new can be
  added.
  - Rules: 1 P⇒Q, 2 L∧M⇒P, 3 B∧L⇒M, 4 A∧P⇒L, 5 A∧B⇒L, 6 A, 7 B. Query: Q.
- **Inference rules** (with Harry Potter sentences): modus ponens, and-elimination, double
  negation elimination, implication elimination, biconditional elimination, De Morgan (both
  forms), distributive (both forms).
- **Resolution**:
  - Unit resolution: P∨Q, ¬P ⊢ Q. General form: P∨Q1∨…∨Qn and ¬P∨R1∨…∨Rm give
    Q1∨…∨Qn∨R1∨…∨Rm.
  - Method: convert KB ∧ ¬α to CNF and resolve repeatedly. The empty clause (False) means
    KB ⊨ α. If no new clauses can be added, there is no entailment.
  - Example: (A∨B)∧(¬B∨C)∧(¬C) ⊨ A? The clauses are 1 A∨B, 2 ¬B∨C, 3 ¬C and 4 ¬A. Then
    5 ¬B (2 and 3), 6 A (1 and 5), 7 False (4 and 6).
  - Wumpus resolution graph proving ¬P1,2:
    - KB = {¬P2,1∨B1,1, ¬B1,1∨P1,2∨P2,1, ¬P1,2∨B1,1, ¬B1,1}, plus the negated goal P1,2;
    - the resolvents include tautologies, ¬P2,1 and ¬P1,2;
    - ¬P1,2 with P1,2 gives □.
- **SAT and entailment exercise**:
  - Und = "students understood", Gt = "I am a good teacher", Party = "students went to a
    party".
  - KB = (¬Und ⇔ (¬Gt ∨ Party)) ∧ Und. Prove Gt.

**Lecture AI_logic_II_m.pdf, inference half:**
- **Why unification**: from P(alice) and ∀x P(x)→Q(x), plain modus ponens cannot fire,
  because P(x) and P(alice) do not match.
- **Substitution**:
  - Subst[{x/alice}, P(x)] = P(alice).
  - Subst[{x/alice, y/z}, P(x)∧K(x, y)] = P(alice)∧K(alice, z).
- **Unification**: Unify[f, g] is the most general θ with Subst[θ, f] = Subst[θ, g], or fail.
  Examples:
  - Knows(alice, arithmetic) and Knows(x, arithmetic) give {x/alice}.
  - Knows(alice, y) and Knows(x, z) give {x/alice, y/z}.
  - Knows(alice, y) and Knows(bob, z) fail.
  - Knows(alice, y) and Knows(x, F(x)) give {x/alice, y/F(alice)}.
- **FOL resolution**: convert to CNF, add ¬α, then resolve with unification. It is
  refutation-complete.
- **FOL to CNF**, worked on "Everyone who loves all animals is loved by someone",
  ∀x[∀y Animal(y)→Loves(x, y)] → [∃y Loves(y, x)]:
  1. Eliminate implications: ∀x ¬[∀y ¬Animal(y) ∨ Loves(x, y)] ∨ [∃y Loves(y, x)].
  2. Move ¬ inwards: ∀x [∃y Animal(y) ∧ ¬Loves(x, y)] ∨ [∃y Loves(y, x)].
  3. Standardise variables: the second ∃y becomes ∃z.
  4. Skolemise: ∀x [Animal(F(x)) ∧ ¬Loves(x, F(x))] ∨ [Loves(G(x), x)].
     - A Skolem constant is the special case with no enclosing ∀: ∃x Crown(x) ∧
       OnHead(x, John) becomes Crown(C1) ∧ OnHead(C1, John).
  5. Drop ∀.
  6. Distribute: [Animal(F(x)) ∨ Loves(G(x), x)] ∧ [¬Loves(x, F(x)) ∨ Loves(G(x), x)].
- **The Curiosity problem**:
  - Statements: all cats are animals; everyone who loves all animals is loved by someone;
    anyone who kills an animal is loved by no one; Jack loves all animals; Tuna is a cat;
    either Curiosity or Jack killed Tuna. Did Curiosity kill the cat?
  - Homework: translate, convert and list the clauses.
  - Clauses:
    1. Animal(F(x)) ∨ Loves(G(x), x)
    2. ¬Loves(x, F(x)) ∨ Loves(G(x), x)
    3. ¬Loves(m, n) ∨ ¬Animal(z) ∨ ¬Kills(n, z)
    4. Kills(Jack, Tuna) ∨ Kills(Curiosity, Tuna)
    5. ¬Animal(w) ∨ Loves(Jack, w)
    6. ¬Cat(t) ∨ Animal(t)
    7. Cat(Tuna)
    8. ¬Kills(Curiosity, Tuna) (the negated query)
  - Steps:
    - 9 Kills(Jack, Tuna) [4, 8]
    - 10 Animal(Tuna) [6, 7] {t/Tuna}
    - 11 ¬Loves(m, n) ∨ ¬Kills(n, Tuna) [3, 10] {z/Tuna}
    - 12 ¬Loves(m, Jack) [9, 11] {n/Jack}
    - 13 ¬Animal(F(Jack)) ∨ Loves(G(Jack), Jack) [2, 5] {x/Jack, w/F(Jack)}
    - 14 Loves(G(Jack), Jack) [1, 13] {x/Jack}
    - 15 False [12, 14]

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

**Image: Rules of inference table (Calcworkshop).** Columns: Rule (premises, a line, then ∴
conclusion), Tautology, Name.

| Rule | Tautology (as printed) | Name |
|---|---|---|
| p→q, p ∴ q | ((p→q)∧p) ⇒ q | Modus Ponens (Law of Detachment) |
| p→q, ¬q ∴ ¬p | ((p→q)∧¬q) ⇒ **¬q** [printing error: should be ¬p] | Modus Tollens |
| p→q, q→r ∴ p→r | ((p→q)∧(q→r)) ⇒ (p→r) | Hypothetical Syllogism (Transitivity) |
| p∨q, ¬p ∴ q | ((p∨q)∧¬p) ⇒ q | Disjunctive Syllogism |
| p ∴ p∨q | p ⇒ p∨q | Addition |
| p∧q ∴ p | (p∧q) ⇒ p | Simplification |
| p, q ∴ p∧q | (p)∧(q) ⇒ (p∧q) | Conjunction |
| p∨q, ¬p∨r ∴ q∨r | ((p∨q)∧(¬p∨r)) ⇒ (q∨r) | Resolution |

- The table pairs each rule with the tautology that justifies it: a rule is sound exactly
  when (premises) ⇒ conclusion is a tautology.
- The Resolution row is the propositional resolution rule the lecture uses for refutation
  proofs.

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

**Tutorial4.pdf, inference and resolution** (model answers; rule names as in the
Calcworkshop table):
- **Q3.2, CNF of (q → p) ∧ (¬q ↔ (p ∨ q))**:
  1. Eliminate ↔ and →: (¬q∨p) ∧ (¬¬q ∨ p∨q) ∧ (¬(p∨q) ∨ ¬q).
  2. Simplify ¬¬q and apply De Morgan: (¬q∨p) ∧ (q∨p∨q) ∧ ((¬p∧¬q) ∨ ¬q).
  3. Distribute: **(p∨¬q) ∧ (p∨q) ∧ (¬p∨¬q) ∧ ¬q**.
  4. This simplifies to p ∧ ¬q, the only model.
- **Q5, password KB**. Symbols: P = correct password given, O = open-area access, R =
  restricted-area access, S = can read sensitive data.
  - 1 ¬P→O; 2 S→R; 3 ¬(O∧R); 4 ¬P.
  - 5 O (M.P. 1, 4); 6 ¬O∨¬R (DeM 3); 7 ¬R (D.S. 5, 6); **8 ¬S (M.T. 2, 7)**.
- **Q6**:
  - 1 p→q; 2 ¬q∧r; 3 ¬p→s; 4 s→t.
  - 5 ¬q (Simp 2); 6 ¬p (M.T. 1, 5); 7 s (M.P. 3, 6); **8 t (M.P. 4, 7)**.
- **Q7**:
  - 1 p; 2 p→q; 3 s∨r; 4 r→¬q.
  - 5 q (M.P. 1, 2); 6 ¬r (M.T. 4, 5); 7 s (D.S. 3, 6); **8 s∨t (Add 7)**.
- **Q8**:
  - 1 p→q; 2 r→s; 3 p∨r; 4 s→t; 5 ¬t; 6 q→(u→v); 7 u.
  - 8 ¬s (M.T. 4, 5); 9 ¬r (M.T. 2, 8); 10 p (D.S. 3, 9); 11 q (M.P. 1, 10);
    12 u→v (M.P. 6, 11); **13 v (M.P. 12, 7)**.
- **Q9, prove (P∧Q→R) ∧ (P∨Q∨R) → ((P↔Q)→R) by resolution.** Negating the goal gives the
  premises plus (P↔Q) ∧ ¬R. Clauses:
  - 1 ¬P∨¬Q∨R; 2 P∨Q∨R; 3 ¬P∨Q; 4 P∨¬Q; 5 ¬R.
  - Resolution: 6 ¬P∨¬Q (1, 5); 7 P∨Q (2, 5); 8 ¬P (6, 3); 9 ¬Q (6, 4); 10 Q (7, 8);
    **11 □ (9, 10)**.
- **Q10, resolution**:
  - (a) KB ¬P∨Q, plus the negated query ¬Q and P. Resolution gives ¬P, then □.
    **Entailed.**
  - (b) Valid. The negation gives ¬Q∨P, Q, ¬P; then P and □.
  - (c) **Not entailed.** Clauses ¬P∨Q, ¬P∨R, Q, ¬R give only ¬P, and saturation reaches
    no □. Countermodel: P = F, Q = T, R = F.

**Tutorial5.pdf, FOL resolution** (translations in week 7). Clauses use the slide format
"n. clause [Res i & j] {θ}":
- **Q1(a)** with an answer literal: ¬Parent(z, Jane)∨Ans(z). Resolving with clause 3,
  then Father(Tom, Jane), gives **Ans(Tom)**.
- **Q1(b) Hoofers**: **yes, Ellen**.
  - Tony likes rain and snow, so Ellen likes neither (Ellen likes y → Tony dislikes y).
  - Ellen does not like snow, so she is not a skier (skiers like snow).
  - She is a member, so she is a skier or a climber: therefore a climber.
- **Q2 Ravi likes peanuts**:
  - Clauses: ¬Food(x)∨Likes(Ravi,x); ¬Eats(y,z)∨Killed(y)∨Food(z); Eats(Ajay,Peanuts);
    Alive(Ajay); ¬Alive(m)∨¬Killed(m); negated goal ¬Likes(Ravi,Peanuts).
  - Proof: ¬Food(Peanuts) {x/Peanuts}; ¬Eats(y,Peanuts)∨Killed(y) {z/Peanuts};
    Killed(Ajay) {y/Ajay}; ¬Alive(Ajay) {m/Ajay}; □.
  - Apples, chicken and Rita are distractors.
- **Q3 Lulu**, with the parent alive (see Errors):
  - (i) Lulu is older than **Fifi**;
  - (ii) "something is older than Fifi": refute ¬Older(x, Fifi), {x/Lulu};
  - (iii) Older(Lulu, Fifi).
  - Proof: ¬Older(Lulu,z)∨Ans(z) → ¬Parent(Lulu,n)∨¬Alive(Lulu)∨Ans(n) →
    ¬Mother(Lulu,y)∨… → Ans(Fifi)∨¬Alive(Lulu) → Ans(Fifi).
- **Q4 Marcus hates Caesar: yes.**
  - 10 ¬Roman(Marcus)∨Loyalto(Marcus,Caesar) (9, 5);
  - 11 ¬Pompeian(Marcus)∨Loyalto(Marcus,Caesar) (10, 3);
  - 12 Loyalto(Marcus,Caesar) (11, 2);
  - 13 ¬Person(Marcus)∨¬Ruler(Caesar)∨¬Tryassassinate(Marcus,Caesar) (12, 7);
  - then 1, 4 and 8 reduce it to □.
  - "Everyone is loyal to someone" (Loyalto(x, f(x)) after Skolemisation) is never used.
- **Second Q4 (horses): Harry is faster than Ralph.**
  - CNF: 1 ¬Horse(x)∨¬Dog(y)∨Faster(x,y); 2a Greyhound(G) (G is a Skolem constant);
    2b ¬Rabbit(z)∨Faster(G,z); 3 ¬Greyhound(w)∨Dog(w);
    4 ¬Faster(m,n)∨¬Faster(n,t)∨Faster(m,t); 5 Horse(Harry); 6 Rabbit(Ralph);
    7 ¬Faster(Harry,Ralph).
  - Proof:
    - 8 ¬Faster(Harry,n)∨¬Faster(n,Ralph) (7, 4);
    - 9 ¬Faster(Harry,G)∨¬Rabbit(Ralph) (8, 2b) {n/G, z/Ralph};
    - 10 ¬Faster(Harry,G) (9, 6);
    - 11 ¬Horse(Harry)∨¬Dog(G) (10, 1);
    - 12 ¬Dog(G) (11, 5);
    - 13 ¬Greyhound(G) (12, 3);
    - 14 □ (13, 2a).

**Lab6_propLogic.pdf, "Lab6 - Propositional Logic"**. It uses the CS50-style `logic.py`
(Symbol, And, Or, Not, Implication, `model_check`):
- **harry.py**:
  - KB = (¬rain → hagrid) ∧ (hagrid ∨ dumbledore) ∧ ¬(hagrid ∧ dumbledore) ∧ dumbledore.
  - `check_all(knowledge, query, symbols, model)` recursively assigns True and False to
    each symbol. In every complete model where the KB is true, the query must be true.
  - Task 1: "What can you deduce?" **It rained, and Harry did not visit Hagrid.** Proof:
    dumbledore and ¬(hagrid ∧ dumbledore) give ¬hagrid; then ¬rain → hagrid gives rain
    by modus tollens.
- **Clue**: people Mustard, Plum, Scarlet; tools knife, revolver, wrench; rooms ballroom,
  kitchen, library. Model answer for the KB:
  1. Or(mustard, plum, scarlet) ∧ Or(knife, revolver, wrench) ∧ Or(ballroom, kitchen,
     library);
  2. our cards: ¬mustard ∧ ¬kitchen ∧ ¬revolver;
  3. the wrong guess: ¬(scarlet ∧ wrench ∧ library) ≡ ¬scarlet ∨ ¬wrench ∨ ¬library;
  4. shown Plum: ¬plum;
  5. ¬ballroom.
  - Model checking then entails **scarlet, knife, library**. All other symbols are
    entailed false.

### Past paper: class test 3 Oct 2025, Q2(ii) FOL proof [10 marks]

Prove that some student loves Star Wars, α = ∃x Student(x) ∧ Loves(x, StarWars). The
translations are in week 7.

**CNF.** Skolemise 3 with a constant S1 and 5 with a function F(x):
- 1a-c: SciFi(StarTrek), SciFi(StarWars), SciFi(Matrix).
- 2: ¬Student(x) ∨ Loves(x, StarTrek) ∨ Loves(x, StarWars).
- 3a: Student(S1).
- 3b: ¬Loves(S1, StarTrek).
- 4: ¬Student(x) ∨ ¬Loves(x, StarTrek) ∨ Loves(x, Matrix).
- 5a: ¬Student(x) ∨ SciFi(F(x)).
- 5b: ¬Student(x) ∨ Loves(x, F(x)).
- 6 (negated goal): ¬Student(y) ∨ ¬Loves(y, StarWars).

**Resolution.**
- 7. ¬Student(x) ∨ Loves(x, StarTrek): Res 6 & 2 {y/x}.
- 8. Loves(S1, StarTrek): Res 7 & 3a {x/S1}.
- 9. □: Res 8 & 3b.

Statements 1, 4 and 5 are distractors.

An equivalent natural-deduction proof:
1. Existential instantiation on 3 gives Student(S1) ∧ ¬Loves(S1, StarTrek).
2. Universal instantiation on 2 with S1, then Modus Ponens, gives
   Loves(S1, StarTrek) ∨ Loves(S1, StarWars).
3. Disjunctive syllogism gives Loves(S1, StarWars).
4. Existential generalisation gives α.

The proof was replayed with the lecture's unify/resolve code. A finite-model check (14
models with 1-2 students) found α true in every model.

### Past paper: final exam 20 May 2026, Q2(b) propositional resolution [6 marks]

KB = ((r→c) ∨ (b→c)) ∧ (¬(e∧a) → ¬(r→c)) ∧ (¬e ∧ ¬c). Query α = ¬b.

**CNF.**
- 1: ¬r ∨ ¬b ∨ c. The two implications merge, since c appears in both.
- 2: e ∨ r.
- 3: e ∨ ¬c.
- 4: a ∨ r.
- 5: a ∨ ¬c.
  (2-5 come from (e∧a) ∨ (r∧¬c), distributed.)
- 6: ¬e.
- 7: ¬c.
- 8 (negated query): b.

**Resolution.**
- 9. ¬r ∨ c: Res 8 & 1.
- 10. ¬r: Res 9 & 7.
- 11. r: Res 2 & 6.
- 12. □: Res 10 & 11.

So **KB ⊨ ¬b**. The KB has exactly 2 models, both with r = T, b = F, c = F, e = F; a is
free. The CNF was checked equivalent to the KB by truth table.

Verified in `tools/verify_sources.py`, sections "CLASS TEST 1, 3 Oct 2025" and "FINAL EXAM, 20 May 2026".

## Verified facts (truth tables, tools/verify_sources.py)

**Lab 6** (section "LAB 6"):
- harry KB ⊨ rain and KB ⊨ ¬hagrid.
- Clue KB ⊨ Scarlet, Knife, Library.
- Explanation: Mustard and Plum are excluded, so Scarlet; kitchen and ballroom are
  excluded, so library; revolver is excluded, and wrench would contradict the wrong guess
  (rule 3) given Scarlet and library, so knife.
- Note: "one person / one tool / one room" only needs "at least one" (Or) here. Adding
  "at most one" changes nothing.

**Tutorials 4 and 5** (sections "TUTORIAL 4" and "TUTORIAL 5"):
- Q3.2: the CNF has exactly one model, p = T, q = F. The 4-clause CNF and p∧¬q are both
  equivalent to the original.
- Q5-Q8: every KB entails its query (checked by model enumeration). Q9 is valid, and its
  6-step resolution was replayed clause by clause. Q10(a) and (b) hold; (c) fails with
  countermodel P = F, Q = T, R = F.
- Q1(b) Hoofers: in all 5 models of the KB, Ellen is a climber and not a skier. Shi-Kuo
  is in some models and not others, so the answer is Ellen only.
- Q1(a), Q2, Q3, Q4 and the second Q4: each FOL resolution proof above was replayed with
  the lecture's unify/resolve code. Each reaches □ or the answer literal, with exactly the
  unifiers shown.

**Lecture checks** (sections "LECTURE: Propositional logic" and "LECTURE: First-order logic
resolution"):

| Item | Result |
|---|---|
| Model checking, KB (P∧¬Q)→R, P, ¬Q | The only KB model is P = T, Q = F, R = T, so KB ⊨ R |
| (A∨B)∧(¬B∨C)∧¬C ⊨ A | true; the 7-line refutation is correct |
| Wumpus resolution KB ⊨ ¬P1,2 | true |
| Exercise: (¬Und⇔(¬Gt∨Party))∧Und ⊨ Gt | true (and ⊨ ¬Party as well) |
| Forward chaining (Rules 1-7) | derives L (rule 5, A∧B), then M (rule 3, B∧L), then P (rule 2, L∧M), then Q (rule 1). Q is true |
| Unification examples | all 4 match the slide, including {x/alice, y/F(alice)} and fail |
| Curiosity steps 9-14 | each resolvent and substitution re-derived by code; all match |
| Curiosity step 15 | correct conclusion (False), but the unifier is {m/G(Jack)} |

The model answer for the Und/Gt exercise, which the slides leave unanswered. Convert to
CNF using X⇔Y ≡ (¬X∨Y)∧(X∨¬Y), with X = ¬Und and Y = ¬Gt∨Party:
- ¬X∨Y gives the clause Und∨¬Gt∨Party.
- X∨¬Y = ¬Und∨(Gt∧¬Party) gives the clauses ¬Und∨Gt and ¬Und∨¬Party.

The clause set is {Und∨¬Gt∨Party, ¬Und∨Gt, ¬Und∨¬Party, Und}. Add the negated goal ¬Gt.
Then ¬Und∨Gt with Und gives Gt, and Gt with ¬Gt gives □.

**Orion checks:**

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

**Rules of inference image** (section "IMAGE: Rules of inference table"):
- All 8 rules are tautologies when Modus Tollens is written correctly as
  ((p→q)∧¬q) ⇒ ¬p.
- The printed MT line ((p→q)∧¬q) ⇒ ¬q is also a tautology, but only trivially: the
  conclusion just repeats a premise. It does not justify the inference "∴ ¬p" shown in the
  Rule column.
- Contrast: affirming the consequent ((p→q)∧q) ⇒ p and denying the antecedent
  ((p→q)∧¬p) ⇒ ¬q are **not** tautologies.

## Errors and inconsistencies in the source

**Tutorial 5 (do NOT copy):**
- **Q2 cannot be proved as stated.** Sentence 3 needs "not killed", but sentence 4 gives
  "alive". Add ∀x Alive(x) → ¬Killed(x) (the standard version of this problem has it), and
  say so.
- **Q3 is ambiguous.** "Every parent of someone who is still alive is older than that
  person."
  - If "alive" is the child, nothing follows, because only Lulu is known to be alive.
  - The intended reading (the classic Nilsson problem) is Parent(x,y) ∧ Alive(x) →
    Older(x,y). State the assumption.
- Q3(ii) is phrased as a statement ("Suppose the desired conclusion is …"). Treat it as
  "prove ∃x Older(x, Fifi)".
- Q4's sentence 6, "Everyone is loyal to someone", is a red herring. It is not needed.

**Tutorial 4:**
- Q10(b) is a validity question (no KB), unlike (a) and (c). Refute its negation.

**Lecture slides (do NOT copy):**
- **Curiosity step 15** is labelled {x/G(Jack)}. Resolving 12 ¬Loves(m, Jack) with
  14 Loves(G(Jack), Jack) binds the variable m of clause 12, so the unifier is {m/G(Jack)}.
- **FOL-to-CNF step numbering repeats.** The sequence is 1, 2, 3 standardise, 4 Skolemise,
  then "3 Drop universal quantifiers, 4 Distribute". The last two should be steps 5 and 6.
- **Unification example typo**: "{x/alice, y/F(alice))}" has an extra closing parenthesis.
- **Wumpus resolution graph**: several resolvents are tautologies (for example
  ¬B1,1∨P1,2∨B1,1). They are legal but useless; say so if they are reproduced.
- **Clause 3's translation**: "Anyone who kills animals is loved by no one" gives
  ¬Loves(m, n)∨¬Animal(z)∨¬Kills(n, z). This is correct, but the variable names differ from
  the usual AIMA version. Keep the slide's names so the step numbers line up.

**Rules of inference image (Calcworkshop):**
- **Modus Tollens tautology misprinted.** The image reads "((p→q)∧¬q) ⇒ ¬q". It should be
  **((p→q)∧¬q) ⇒ ¬p**. The image's own Rule column correctly concludes ∴ ¬p.
- Notation is mixed: → inside formulas and ⇒ for the main "implies". In notes, use one
  arrow, or explain that ⇒ is the tautological (main) implication.

**Orion pages:**

- No logical errors found.
- The rule name "switcheroo (Sw.)" is the Orion site's own term. The usual names are
  "material implication" or "implication law". Use the lecturer's term if it is known;
  otherwise give both.
- The source says its proof tool "settles 8 of the 20 questions". That is irrelevant to
  the notes.

## Gaps to fill (high priority, examined and before the class test)

1. **Homework answer for the Curiosity problem.** Give the FOL translation of the 6
   sentences, then each conversion to CNF, ending in the slide's 7 clauses. For example,
   "Anyone who kills an animal is loved by no one" is
   ∀x [∃z Animal(z) ∧ Kills(x, z)] → [∀y ¬Loves(y, x)].
2. **Backward chaining** as an algorithm, on the same Rules 1-7: Q ← P ← L∧M, and so on.
   Compare it with forward chaining: data-driven vs goal-driven.
3. **Rule-based expert systems**: production rules, working memory, inference engine,
   the match-resolve-act cycle, conflict-resolution strategies, explanation facility, and
   MYCIN as the example. Certainty factors link to week 10.
4. **Soundness and completeness** of resolution, in brief. Generalised modus ponens named
   explicitly.

## Exam conventions and pitfalls

- **Past papers**: a 10-mark FOL resolution proof was in the 2025 class test, and a 6-mark
  propositional resolution proof was in the 2026 exam. Both expect CNF conversion first,
  the negated query added, then numbered "Res i & j" steps to □.

- One rule per line, citing the rule and the line numbers.
- Take conjunctions apart first (Simp.).
- From P→Q and ¬P, nothing follows. From P→Q and Q, nothing follows.
- To show invalidity, give a countermodel rather than a failed proof.
- In trees: write ¬¬P → P as its own line, mark every branch, and finish with a verdict
  sentence.

## Guidance for note generation

The lecture slides are the primary source. Follow their order:

1. model checking;
2. theorem proving as search;
3. forward chaining;
4. inference rules (use the 8-row rule/tautology/name table from the image, with Modus
   Tollens corrected; add D.N., Bicond. and the fallacies from Orion);
5. resolution, propositional then Wumpus;
6. the Und/Gt exercise;
7. unification;
8. FOL CNF;
9. the Curiosity proof.

Lay resolution out the way the lecturer does: numbered clauses, then "n. clause — Res i & j
{θ}".

Keep the Orion natural-deduction and truth-tree material as additional methods. Write the
Und/Gt exercise and the Curiosity homework in full, because the slides leave them as
exercises.

Write the expert-systems section from AIMA and the week 9 slides (rule-based vs case-based
vs model-based).

Use Tutorial 4 Q5-Q8 as natural-deduction drills, citing M.P., M.T., D.S., Simp., Add.
and DeM. Use Q9-Q10 for propositional resolution. Use Tutorial 5 Q2-Q4 and the horses
question as the FOL resolution exercises, in the lecturer's clause format, next to the
Curiosity proof.

Add a "Lab 6" section: the harry.py KB with its deduction (rain, ¬hagrid), the
check_all recursion explained, and the Clue KB (5 rules) with the model-checking
result Scarlet / knife / library and the hand proof.
