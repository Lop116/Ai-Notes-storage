# AI Notes: ICT 2210Y(3) Artificial Intelligence: Principles and Techniques

University of Mauritius, academic year 2026-2027. Year-long module (Semesters 1 & 2), 12 credits.
Each week: 2 hours of lectures + 1 hour of lab/tutorial.

Notes are organised with one folder per week. Each folder has a `README.md` with the week's
readings, learning outcomes from the module catalogue, and sections to fill in.

## For AI assistants

Start with [`AI_CONTEXT.md`](AI_CONTEXT.md). It indexes the sources received so far, what has
been verified, known errors and gaps. Each week folder also has its own `AI_CONTEXT.md`, and
the numbers are rechecked by [`tools/verify_sources.py`](tools/verify_sources.py).

## Weekly notes

### Semester 1: Search, logic and probabilistic reasoning

**Printable book:** [Semester1_Weeks01-10_Revision_Book.pdf](semester-1/Semester1_Weeks01-10_Revision_Book.pdf): weeks 1-10 in one 178-page A4 file (89 sheets) laid out for double-sided printing, with week tabs, book page numbers and bookmarks.
For a printer without automatic double-sided printing, use the separate fronts and backs in [semester-1/print](semester-1/print/README.md).

| Week | Topic | Notes |
|---|---|---|
| 1 | AI Problems: Examples of AI Applications, Problem Characteristics | [notes](semester-1/week-01-ai-introduction/README.md) |
| 2 | AI Problem formulation and representation | [notes](semester-1/week-02-representation-and-problem-solving/README.md) |
| 3 | Search problem formulation, Uninformed Search | [notes](semester-1/week-03-uninformed-search/README.md) |
| 4 | Informed Search: Heuristic graph search | [notes](semester-1/week-04-heuristic-search/README.md) |
| 5 | Adversarial Search, Pruning | [notes](semester-1/week-05-adversarial-search/README.md) |
| 6 | Distance measures and heuristics, Edit Distance in NLP | [notes](semester-1/week-06-dynamic-programming/README.md) |
| 7 | Propositional logic and Predicate logic | [notes](semester-1/week-07-logical-representation/README.md) |
| 8 | Resolution and theorem proving, Rule-based Expert Systems | [notes](semester-1/week-08-logical-reasoning/README.md) |
| - | **Class test (Semester 1)** | |
| 9 | Representation models and Semantic Networks | [notes](semester-1/week-09-knowledge-representation/README.md) |
| 10 | Conditional Independence, Bayesian Networks | [notes](semester-1/week-10-probabilistic-reasoning/README.md) |

### Semester 2: Machine learning

| Week | Topic | Notes |
|---|---|---|
| 11 | Regression & Decision Trees | [notes](semester-2/week-11-regression-and-decision-trees/README.md) |
| 12 | KNN, Random Forest & Support Vector Machines | [notes](semester-2/week-12-knn-random-forest-svm/README.md) |
| 13 | Overfitting and Pruning | [notes](semester-2/week-13-overfitting-and-pruning/README.md) |
| 14 | Clustering | [notes](semester-2/week-14-clustering-1/README.md) |
| 15 | Clustering | [notes](semester-2/week-15-clustering-2/README.md) |
| - | **Class test (Semester 2)** | |
| 16 | Markov Decision Process & Value and Policy Iteration | [notes](semester-2/week-16-reinforcement-learning/README.md) |
| 17 | Performance Metrics | [notes](semester-2/week-17-model-evaluation/README.md) |
| 18 | Multilayer Perceptrons | [notes](semester-2/week-18-multilayer-perceptrons/README.md) |
| 19 | CNN and RNN | [notes](semester-2/week-19-cnn-and-rnn/README.md) |
| 20 | Societal Impacts of AI | [notes](semester-2/week-20-societal-impacts/README.md) |

## Self-learning topics

These are part of the syllabus but not covered in lectures. Notes go in [`self-learning/`](self-learning/README.md).

## Assessment

| Component | Weight | When |
|---|---|---|
| Assignment 1: solve an AI problem | 10% | Due Week 10 |
| Class test, Semester 1 | 10% | After Week 8 |
| Class test, Semester 2 | 10% | After Week 15 |
| Assignment 2: AI tools on a real-life problem | 10% | Due Week 20 |
| Written exam (3 hrs, 2 sections, 4 compulsory questions, pass mark 40) | 60% | May/June (catalogue says 2026; check, likely 2027) |

## Textbooks and abbreviations

- **AIMA**: *Artificial Intelligence: A Modern Approach*, Russell & Norvig (catalogue lists the 4th ed. but labels it "AIMA3E"; check which edition the chapter numbers follow). <https://aima.cs.berkeley.edu/>
- **IAI**: *Introduction to Artificial Intelligence*, Sharma, Hug, Liang & Zhu (Berkeley CS188). <https://inst.eecs.berkeley.edu/~cs188/textbook/>
- **SLP**: *Speech and Language Processing*, Jurafsky & Martin. <https://web.stanford.edu/~jurafsky/slp3/>
- **Algo**: Jeff Erickson, *Algorithms*. <https://jeffe.cs.illinois.edu/teaching/algorithms/>
- *Hands-On Machine Learning with Scikit-Learn, Keras & TensorFlow*, Aurélien Géron (useful for Semester 2).

## Other resources

- [Google ML Crash Course](https://developers.google.com/machine-learning/crash-course)
- [Kaggle datasets](https://www.kaggle.com/datasets)
- [Google Colab](https://colab.research.google.com/)
- [Stanford CS231n lectures](https://www.youtube.com/playlist?list=PLC1qU-LWwrF64f4QKQT-Vg5Wr4qEE1Zxk)
