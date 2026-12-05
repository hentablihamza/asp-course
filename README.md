# Answer Set Programming with Clingo: a short hands-on course

[![CI](https://github.com/hentablihamza/asp-course/actions/workflows/ci.yml/badge.svg)](https://github.com/hentablihamza/asp-course/actions/workflows/ci.yml)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hentablihamza/asp-course/blob/main/notebooks/01_why_asp.ipynb)
![Python](https://img.shields.io/badge/python-3.11-blue)
![Notebooks](https://img.shields.io/badge/notebooks-Jupyter-orange)

A short introductory course in **Answer Set Programming** (ASP) with
[Clingo](https://potassco.org/clingo/). ASP is not "programming how to solve":
it is describing what a solution looks like, and letting a solver search for it.
You will colour a small map in about ten lines, derive a family tree from
`parent` facts, watch Clingo ground a rule by hand, and then model graph
colouring, a timetable, N-queens and Sudoku with the same generate-and-test
pattern: choices propose, constraints reject.

Every ASP program is a real `.lp` file, written in the notebook with
`%%writefile` and run with `!clingo`, so the language you see is the language
you would type in a terminal. Every figure comes from executed code. Every
notebook opens in Google Colab from the badges above. There is no large dataset and no
GPU: the examples are a 4-region map, a 5-node cycle, a 9×9 Sudoku and a
four-exam timetable.

![A legal colouring of the running example](docs/figures/01_coloring.png)

## Who it is for

- Undergraduate L3 students taking a first course in logic programming or
  constraint modelling
- Teachers who need short, executable lecture notebooks with exercises
- Anyone who wants to learn Clingo by writing small, complete programs rather
  than by reading a language reference first

You need basic Python. No prior logic programming is assumed.

## About this course

This material was used for teaching Answer Set Programming to **undergraduate
L3 students in the Computer Science Department at the University of Médéa
(2021–2023)**. It has been reorganised into self-contained, executable Jupyter
notebooks so that anyone can follow it on their own. The teaching idea is
unchanged: start from a puzzle, add syntax only when the puzzle needs it, and
let the solver do the searching.

## Notebooks

| # | Notebook | Topics | Colab |
|---|---|---|---|
| 01 | [Why ASP?](notebooks/01_why_asp.ipynb) | declarative vs imperative, a 4-region map in ~10 lines, what an answer set is | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hentablihamza/asp-course/blob/main/notebooks/01_why_asp.ipynb) |
| 02 | [Facts and rules](notebooks/02_facts_and_rules.ipynb) | `head :- body.`, family relations, `#show`, siblings and ancestors | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hentablihamza/asp-course/blob/main/notebooks/02_facts_and_rules.ipynb) |
| 03 | [Grounding versus solving](notebooks/03_grounding_vs_solving.ipynb) | `clingo --text`, grounding a rule by hand | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hentablihamza/asp-course/blob/main/notebooks/03_grounding_vs_solving.ipynb) |
| 04 | [Choice rules and generate-and-test](notebooks/04_choice_rules.ipynb) | `{ }` choices, the heart of ASP, graph colouring, why a 5-cycle is not 2-colourable | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hentablihamza/asp-course/blob/main/notebooks/04_choice_rules.ipynb) |
| 05 | [Integrity constraints](notebooks/05_integrity_constraints.ipynb) | `:- body.` as "never let this happen," counting models as constraints are added | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hentablihamza/asp-course/blob/main/notebooks/05_integrity_constraints.ipynb) |
| 06 | [Variables, safety and ranges](notebooks/06_variables_and_safety.ipynb) | the `unsafe variables` error, how to read it and fix it, intervals `1..n` | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hentablihamza/asp-course/blob/main/notebooks/06_variables_and_safety.ipynb) |
| 07 | [Arithmetic and aggregates](notebooks/07_arithmetic_and_aggregates.ipynb) | `#count`, `#sum`, a first small timetable | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hentablihamza/asp-course/blob/main/notebooks/07_arithmetic_and_aggregates.ipynb) |
| 08 | [Optimization](notebooks/08_optimization.ipynb) | `#minimize` / `#maximize`, weak constraints, the chromatic number of a graph | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hentablihamza/asp-course/blob/main/notebooks/08_optimization.ipynb) |
| 09 | [Negation as failure](notebooks/09_negation_as_failure.ipynb) | `not` vs classical `-`, the closed-world assumption, "scheduled unless cancelled" | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hentablihamza/asp-course/blob/main/notebooks/09_negation_as_failure.ipynb) |
| 10 | [Modeling and mini-projects](notebooks/10_modeling_and_projects.ipynb) | a four-step recipe, N-queens, Sudoku, exam timetabling, a project brief, the Clingo Python API | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/hentablihamza/asp-course/blob/main/notebooks/10_modeling_and_projects.ipynb) |

Each notebook has learning objectives, explanations in markdown, ASP programs in
real `.lp` files, executed solver output, and two exercises with collapsible
solutions.

## Figures

The notebooks draw every figure below (see [`docs/figures/`](docs/figures/)).

| | |
|---|---|
| ![The uncoloured map and its graph](docs/figures/01_puzzle.png)<br>**The opening puzzle** (notebook 01)<br>Four regions, drawn as a map and as a graph. | ![A legal colouring](docs/figures/01_coloring.png)<br>**One answer set** (notebook 01)<br>A complete, legal colouring found by Clingo. |
| ![The family tree](docs/figures/02_family.png)<br>**Facts and rules** (notebook 02)<br>A small family tree used to derive grandparents, siblings and ancestors. | ![A 3-colouring](docs/figures/08_chromatic.png)<br>**Chromatic number 3** (notebook 08)<br>`#minimize` proves that the triangle forces three colours. |
| ![A 4-queens pair](docs/figures/10_queens.png)<br>**4-queens** (notebook 10)<br>The two solutions of the 4-queens puzzle. | ![A Sudoku](docs/figures/10_sudoku.png)<br>**Sudoku** (notebook 10)<br>An easy 30-clue puzzle and its unique completion. |

## Run it

**On Google Colab:** click any badge above. The first cell installs clingo and
clones this repository.

**Locally:**

```bash
git clone https://github.com/hentablihamza/asp-course.git
cd asp-course
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
jupyter lab notebooks/
```

Open notebooks from the `notebooks/` folder so that the shared helper
`asp_course.py` is found. The setup cell puts a `clingo` command on your `PATH`
(the PyPI package is invoked as `python -m clingo`), so the `!clingo file.lp`
cells run as they would in a terminal. No data is downloaded at runtime and the
whole course runs on a laptop CPU in well under a minute.

## Continuous integration

On every push, GitHub Actions executes **every** notebook from top to bottom on
Python 3.11 with `jupyter nbconvert --execute`, fully offline.

## Repository layout

```text
asp_course.py       shared helpers: the clingo CLI shim, graph / map / timetable /
                    N-queens / Sudoku drawings
notebooks/          the ten course notebooks
docs/figures/       every figure in this README, drawn by the notebooks
```

## Author

**Hamza Hentabli, Ph.D.**
- Google Scholar: https://scholar.google.com/citations?user=-7dUlnMAAAAJ
- ORCID: [0000-0002-9530-2815](https://orcid.org/0000-0002-9530-2815)
- LinkedIn: https://www.linkedin.com/in/hentabli-hamza/

### Related repositories

- [classic-ai-course](https://github.com/hentablihamza/classic-ai-course) — classic artificial intelligence before deep learning (search, games, constraints, early learning)
- [optimization-techniques-course](https://github.com/hentablihamza/optimization-techniques-course) — metaheuristics from scratch, with chemistry examples
- [practical-nlp-course](https://github.com/hentablihamza/practical-nlp-course) — a hands-on course in classical natural language processing
- [steganography-watermarking-course](https://github.com/hentablihamza/steganography-watermarking-course) — a short course in image steganography and digital watermarking

## Citation

If you use this course, please cite it via [`CITATION.cff`](CITATION.cff)
(GitHub's "Cite this repository" button).
