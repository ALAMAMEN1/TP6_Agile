# TP6 — Agile XP

Practical Work No. 6 of the **Agile Management Methods** module
(Mohamed Khider University of Biskra, 2026/2027).

The project applies Extreme Programming to a small To-Do List application:
user stories, a small first release, Test-Driven Development
(Red–Green–Refactor), pair programming, continuous integration, refactoring
and customer feedback (task priority).

## Contents

| Path | Description |
|------|-------------|
| `main.pdf` | Complete answer report (Exercises 1–9 + application) |
| `main.tex` | LaTeX source of the report |
| `assets/logo.png` | University logo used on the cover |
| `code/todo.py` | Domain model and atomic JSON persistence |
| `code/cli.py` | Command-line front-end |
| `code/gui.py` | Tkinter desktop front-end |
| `code/test_todo.py` | 21 automated TDD tests |
| `code/requirements.txt` | Test dependency (`pytest`) |
| `.github/workflows/ci.yml` | GitHub Actions pipeline |

## Run the application

```bash
python3 -m pip install -r code/requirements.txt
python3 -m pytest -q code              # 21 passed
python3 code/cli.py add "Write the XP report" --priority High
python3 code/cli.py list
python3 code/gui.py                    # graphical interface
```

## XP practices covered

- User stories with acceptance criteria and estimates
- Small releases: Release 1 only adds and displays a task
- TDD: recorded Red–Green–Refactor cycles, 21 tests
- Pair programming: driver/navigator sessions and review
- Continuous integration: short branches, pull requests, green pipeline
- Refactoring: duplicated title validation extracted to `Task.clean_title`
- Customer feedback: priority (High / Medium / Low) added as US06
- Simple design: standard library, JSON storage, no framework


## Documentation

- [`docs/XP_PRACTICES.md`](docs/XP_PRACTICES.md) — XP practices mapped to the report and the code
- [`docs/PULL_REQUESTS.md`](docs/PULL_REQUESTS.md) — branch and pull-request workflow

## Author

**Mamen Ala Eddine** — Group 1, Section 1 — Registration No. 202335264515
