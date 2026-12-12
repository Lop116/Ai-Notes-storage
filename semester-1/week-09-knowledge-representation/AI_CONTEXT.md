---
week: 9
semester: 1
topic: Representation models and Semantic Networks
coverage: partial
sources: ["Lecture slides: AI_knowledge_represntation.pdf (B Durgahee 2025, 'Week 8: Knowledge Representation & AI Approaches', 38 pp)", "Tutorial: Tutorial6.pdf ('Tutorial: Knowledge Representation', 1 p, semantic nets and frames)", "Past paper: AI_25-26.pdf (final exam, 20 May 2026, 3 hours, 100 marks), Q2(a)"]
readings: ["AIMA Ch 12.1, 12.2, 12.3, 12.5, 12.6"]
last_reviewed: 2026-12-12
---

# Week 9: AI context

## Status

The lecturer's slides cover this week. They are titled "Week 8". From distance measures onward, the lecturer
labels each topic one week earlier than the catalogue (see the root index). The deck covers:

- what a representation must achieve, and its properties;
- categories, relations, composition and prototypes in FOL;
- hierarchies and inheritance;
- semantic networks, including is_a vs ako and Skolemisation of an arc;
- frames;
- rule-based vs case-based vs model-based reasoning.

The last third of the deck moves on to an ML overview: the supervised pipeline, five steps,
and evaluation (accuracy, the confusion matrix, sensitivity and specificity, precision,
recall and F-measure). That part is recorded in week 17.

The deck is descriptive and contains no numbers to verify.

**Tutorial 6** ("Tutorial: Knowledge Representation") is the practice exercise for this week:
- the aorta/artery/vein net and frames;
- the Car/VW/Golf/TDi/C637SRK net and frames, with a demon.

Model answers are written up below. Watch the relation names: the tutorial uses
instance/isa/haspart, where isa means subclass. The lecture uses is_a for an instance and
ako for a subclass.

Gaps: production rules in
detail, the CBR cycle, description logics and default reasoning, and a strengths and
weaknesses comparison table.

## Syllabus requirements vs coverage

- [partial] Compare and contrast common models for structured knowledge representation.
  - Covered: the four properties (representational adequacy, inferential adequacy,
    inferential efficiency, acquisitional efficiency), and short notes on when to use frames
    vs semantic nets.
  - Missing: a direct comparison table.
- [covered] Apply knowledge representation techniques in problem solving.
  - The lecture gives worked diagrams (Tom the cat, the birds/vet/owners net and its frames).
  - Tutorial 6 gives two exercises (blood vessels; cars), with model answers below.
- [covered] Explain the difference between rule-based, case-based and model-based reasoning.
  - A three-column comparison.
  - Rule-based systems: the KB (rules + facts) and an inference engine that matches facts
    to antecedents; forward and backward chaining.
  - Case-based: retrieve, adapt and reapply past solutions (the Google Maps journey-time
    example).
  - Model-based: simulate a model of the system for monitoring, control and diagnosis.
- [partial] Apply logical, semantic network, frame and production-rule representations.
  - Logical, semantic-net and frame representations are each shown.
  - Production rules appear only as "if condition then action".

## Source material received

**AI_knowledge_represntation.pdf** (the filename's spelling):

1. **Representation systems**:
   - The goal is common-sense reasoning.
   - Kinds of knowledge: objects, events, procedures, relations, mental states,
     meta-knowledge.
   - Properties: representational adequacy, inferential adequacy, inferential efficiency,
     acquisitional efficiency (ideally automatic).
2. **Categories in FOL**:
   - A category as a predicate, Basketballs(BB9), or reified: Member(BB9, Basketballs),
     abbreviated BB9 ∈ Basketballs.
   - Subset(Basketballs, Ball), abbreviated Basketballs ⊂ Ball.
   - A taxonomy is a system of categories and subcategories.
3. **Relations**:
   - Disjoint({Animals, Vegetables});
   - ExhaustiveDecomposition({Americans, Canadians, Mexicans}, NorthAmericans);
   - Partition({Males, Females}, Animals).
4. **Composition**:
   - The PartOf chain Bucharest → Romania → EasternEurope → Europe → Earth.
   - The definition of Biped(a): two distinct legs and a body, both legs attached to the
     body, and no other legs.
5. **Prototypes**: natural categories are hard to define, so typical members are used
   (Typical(Bird), CanFly).
6. **Hierarchies and inheritance**:
   - Inheritance means reasoning along paths, i.e. the transitive closure of IS-A.
   - Example: Clyde → Elephant → Grey, so Clyde is grey.
   - Strict inheritance: every reachable node is implied. Example graph: Rat and Elephant
     are Grey; Ben is a Rat; Clyde is an Elephant.
   - Multiple inheritance (AND parents): Ernest is a Student and an Employee; Student is
     Academic and Illiterate(?); Employee is Taxpayer and Salaried. The slide notes that it
     cannot represent "is not".
7. **Semantic networks**:
   - Nodes are objects and arcs are relations; this is an alternative to predicate logic.
   - The example net encodes: Tom is a cat; Tom caught a bird; Tom is owned by John; Tom is
     ginger; cats like cream; the cat sat on the mat; a cat is a mammal; a bird is an
     animal; all mammals are animals; mammals have fur.
8. **Meaning of nodes**:
   - A class node and an individual node must be told apart.
   - is_a links an individual to its class; a_kind_of (ako) links a subclass to a class.
     Frames use "instance" and "subclass" instead.
   - The logical readings are Cat(Tom); ∃x∃y(Cat(x)∧Mat(y)∧SatOn(x, y)); and
     ∀x(Cat(x)→Mammal(x)).
   - "Tom caught a bird" is ∃x(Bird(x)∧Caught(Tom, x)), drawn as a node Bird1, a Skolem
     constant.
9. **Inference in nets**: an object inherits the properties of its class through is_a, and
   inheritance continues across ako links. Example: Tom (Cats) and Fido (Dogs) both inherit
   "have Fur" from Mammals.
10. **Frames**:
    - A frame is a set of slots and fillers describing a class or an instance.
    - Slots have default fillers or are empty. A filler may be a value, a procedure, or a
      pointer to another frame.
    - Frames are linked by specialisation and generalisation.
    - Example as a net: Birds, Ravens, Pet Canaries, Edgar, Tweety, Cheepy, John, Mary,
      Person, Vet, Sally.
    - The same example as frames:
      - Birds: Flying T, Feathered T.
      - Ravens: subclass Birds, Colour Black.
      - Pet Canaries: subclass Birds, Colour Yellow.
      - Edgar: instance of Ravens.
      - Tweety: instance of Pet Canaries.
      - Cheepy: instance of Pet Canaries, vet Sally.
      - John: instance of Person, owns Tweety.
      - Mary: instance of Person, owns Cheepy.
      - Person: planet Earth.
      - Vet: subclass of Person.
      - Sally: instance of Vet.
    - Uses: frames suit causal knowledge and describing devices (a car); semantic nets suit
      broad knowledge.
11. **AI approaches**:
    - Rule-based: predefined rules; forward chaining (facts → conclusions) and backward
      chaining (goals → facts); application in chatbots and customer targeting.
    - Case-based: analogy with past cases (Google Maps journey time).
    - Model-based: reasoning with an understandable model that has intuitive semantics.
12. **ML overview and evaluation**: see week 17.

**Tutorial6.pdf: "Tutorial: Knowledge Representation" (Question 1):**

- **(a)** Represent as (1) a semantic network and (2) a set of frames: "The aorta is a
  particular kind of artery which has a diameter of 2.5 cm. An artery is a kind of blood
  vessel. An artery always has a muscular wall, and generally has a diameter of 0.4 cm. A
  vein is a kind of blood vessel, but has a fibrous wall. Blood vessels all have tubular
  form and contain blood."
- **(b)** Construct a semantic net for:
  - Cars have 4 wheels, are moved by an engine and run on fuel (petrol or diesel).
  - VW is a particular type of car, manufactured in Germany.
  - Golf is a particular type of VW, which has a sunroof top.
  - TDi is a particular type of Golf, which runs on diesel. A TDi has 4 cylinders and an
    engine capacity of 1.8 litres.
  - "My car, called C637SRK, is a Golf TDi. It hasn't got a sunroof."
  - A car's cylinder size is the total engine capacity divided by the number of cylinders.
- **(b)(i)** "You may use these common semantic relations: instance, isa and haspart."
- **(b)(ii)** "Draw the frames for Car, C637SRK and the demon, CalculateSize(frame1,
  frame2) to calculate a car's cylinder size." Note: specify all your assumptions clearly.

**Model answer, (a) blood vessels** (tutorial relation names; the lecture's names in
brackets):
- Net:
  - Aorta —isa (ako)→ Artery; Artery —isa (ako)→ BloodVessel; Vein —isa (ako)→ BloodVessel.
  - BloodVessel —form→ tubular; BloodVessel —contains→ blood.
  - Artery —wall→ muscular; Artery —diameter→ 0.4 cm (default).
  - Aorta —diameter→ 2.5 cm.
  - Vein —wall→ fibrous.
- Frames:
  - BloodVessel { form: tubular; contains: blood }
  - Artery { isa: BloodVessel; wall: muscular; diameter: 0.4 cm (default) }
  - Aorta { isa: Artery; diameter: 2.5 cm }
  - Vein { isa: BloodVessel; wall: fibrous }
- Points the question is testing:
  - "always" (wall) is a strict property, while "generally" (diameter) is a **default**.
    The aorta's 2.5 cm **overrides** the inherited 0.4 cm default: an exception.
  - The aorta still inherits wall = muscular from Artery, and form and contents from
    BloodVessel.
  - "a particular kind of artery" reads as a subclass (isa). Treating Aorta as an instance
    is also defensible, since there is one aorta per body. State whichever you assume.

**Model answer, (b) cars:**
- Net:
  - VW —isa→ Car; Golf —isa→ VW; TDi —isa→ Golf; C637SRK —instance→ TDi.
  - Car —haspart→ Wheel (number 4); Car —haspart→ Engine (Car "is moved by" Engine).
  - Car —fuel→ {petrol, diesel}.
  - VW —manufactured_in→ Germany.
  - Golf —sunroof→ yes.
  - TDi —fuel→ diesel; TDi —cylinders→ 4; TDi —engine_capacity→ 1.8 L.
  - C637SRK —sunroof→ no.
- Frames:
  - Car { wheels: 4; moved_by: engine; fuel: petrol or diesel; cylinder_size: if-needed →
    CalculateSize }
  - C637SRK { instance: TDi; sunroof: no }. Inherited: fuel diesel (TDi), cylinders 4,
    engine capacity 1.8 L, manufactured in Germany (VW), wheels 4 (Car).
- **Demon** CalculateSize(frame1, frame2): an if-needed procedure attached to the
  cylinder_size slot. It returns engine_capacity / cylinders, looking each value up by
  inheritance. Assumption to state: frame1 is the car asked about (C637SRK) and frame2 is
  the frame the two values are inherited from (TDi).
- For C637SRK the demon gives **1.8 / 4 = 0.45 L per cylinder** (450 cc).
- Exceptions: C637SRK's sunroof = no **overrides** Golf's sunroof = yes. TDi's fuel = diesel
  narrows Car's petrol-or-diesel.

### Past paper: final exam 20 May 2026, Q2(a) semantic network [7 marks]

"A bird and an insect form part of living-being. However, insects are a subset of
invertebrates. An ant, a fly and a dragonfly are insects. A bird and an ant can build a
nest. A fly and a dragonfly are flying insects with wings. All apterygotes are insects and
a silverfish is a wingless apterygote."

The paper says: "Use ako (a kind of) and is_a (IS) for different types of relationships."
This is the lecture convention: **ako** links class to class, **is_a** links an individual
to its class.

Model answer:
- **Class links (ako)**:
  - Bird ako LivingBeing; Insect ako LivingBeing; Insect ako Invertebrate.
  - FlyingInsect ako Insect; Apterygote ako Insect.
- **Individual links (is_a)**:
  - Ant is_a Insect.
  - Fly is_a FlyingInsect; Dragonfly is_a FlyingInsect.
  - Silverfish is_a Apterygote.
- **Properties**:
  - Bird —can_build→ Nest; Ant —can_build→ Nest.
  - FlyingInsect —has→ Wings; FlyingInsect —can→ Fly.
  - Apterygote —has_wings→ no. Silverfish inherits this.

Ant, fly, dragonfly and silverfish can also be drawn as subclasses (ako), because they
are species. The question wants **both** link types, so state the reading.

Inheritance path for the silverfish: Silverfish → Apterygote → Insect → Invertebrate and
LivingBeing. It inherits "no wings" from Apterygote, not "has wings" from FlyingInsect.

## Verified facts

There are no numeric examples. The logical readings of the semantic-net slides were checked
by hand and are standard:

- is_a corresponds to membership: Cat(Tom).
- ako corresponds to subset: ∀x(Cat(x)→Mammal(x)).
- Skolemising ∃x(Bird(x)∧Caught(Tom, x)) gives Bird(Bird1)∧Caught(Tom, Bird1).
- Tutorial 6 cylinder size: 1.8 L / 4 = 0.45 L (arithmetic).
- Inheritance with override was checked by hand:
  - C637SRK: sunroof no (own slot beats Golf's yes); fuel diesel (from TDi); made in
    Germany (from VW).
  - Aorta: diameter 2.5 cm (own slot beats Artery's 0.4 cm); wall muscular (from Artery);
    form tubular (from BloodVessel).

## Errors and inconsistencies in the source (do NOT copy)

- **Prototype formula**: the slide writes "∃b ∈ Typical(Bird) → CanFly(b)". The intended
  meaning is "typical birds fly", which is ∀b (b ∈ Typical(Birds) → CanFly(b)). ∃ with →
  is the classic translation mistake (see week 7).
- **Multiple-inheritance figure** (Ernest, Student, Employee, Academic, Illiterate,
  Taxpayer, Salaried): the slide's line "Represent is not" is a fragment. It most likely
  means that strict inheritance cannot represent negative ("is not") links; for example,
  Ernest would inherit both Academic and Illiterate. Reword it rather than copying it, and
  ask the user what the lecturer said if it matters.
- **Frame typo**: Cheepy's slot "Vett: Sally" should be "Vet: Sally". The net shows the
  arc as has_vet.
- **Relation names differ between the tutorial and the lecture.**
  - Tutorial 6 uses instance (membership), isa (subclass) and haspart. This is the Rich &
    Knight / AIMA-style naming.
  - The lecture uses is_a for membership and ako for subclass.
  - So "isa" means opposite things in the two sources. In an answer, state the convention
    being used. Follow the tutorial's names when answering the tutorial.
- The slide "Cat is a single (nameless) cat … as well as the whole class" is the point
  being criticised (ambiguous nodes); it is not a recommendation. Make that clear.

## Gaps to fill

1. **Production rules**: IF-THEN syntax, working memory, the match-resolve-act cycle,
   conflict resolution, and an example rule base with forward and backward chaining. This
   is shared with week 8.
2. **The CBR cycle** (retrieve, reuse, revise, retain) and case similarity, which links to
   week 6 distance measures and week 12 KNN.
3. **A comparison table**: logic vs semantic nets vs frames vs production rules, against
   the four adequacy and efficiency properties, with strengths and weaknesses.
4. Description logics (AIMA 12.5) and default reasoning and exceptions such as penguins
   (AIMA 12.6). The slides only hint at these through "prototypes".
5. Events and ontological engineering (AIMA 12.1-12.3) are not in the slides.
6. A worked "represent this scenario" exercise rendered all four ways. Tutorial 6 covers
   the net and frame forms; the logic and production-rule forms are still missing.

## Exam conventions and pitfalls

- **Past paper**: the 2026 exam asked for a 7-mark semantic net and required both ako and
  is_a. Label every arc, and keep class nodes and individual nodes visibly distinct.

- In semantic nets, use is_a for instance → class and ako for class → class (lecture
  naming), or instance and isa (tutorial naming). Draw class nodes and instance nodes
  distinctly.
- Defaults and exceptions are the usual marking point. Mark "generally" or "usually"
  values as defaults. Show the more specific slot overriding the inherited one, as with
  the aorta's diameter and C637SRK's sunroof.
- A demon (an if-needed procedure) is attached to a slot and computes the slot's value on
  demand. Give its formula and say where its inputs are inherited from.
- Inherit properties along is_a and ako paths. State the path when answering "does X have
  property P?".
- In frames, give each frame an instance or subclass slot, then its own slots; leave
  inherited slots out unless they are overridden.
- When asked for the logical form of an arc, use the patterns from the verified facts
  above.

## Guidance for note generation

Follow the lecture order. Reuse the lecturer's examples: Tom the cat, the Birds/Vet/Owners
net together with its frames, and Clyde the elephant. Use Tutorial 6's two scenarios as the
worked exercises, with the model answers above. Add a production-rules section and
the CBR cycle from AIMA or standard texts, and finish with the comparison table. Do not put
the ML evaluation material here; it belongs in week 17.
