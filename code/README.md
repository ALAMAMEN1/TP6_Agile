# To-Do List — Agile TP (Scrum & XP)

Small, tested To-Do application used as the running example of Practical Work
No. 5 (Scrum) and No. 6 (Extreme Programming).

## Features

| # | Feature | User story |
|---|---------|------------|
| 1 | Add a task | US01 |
| 2 | Delete a task | US02 |
| 3 | Modify a task | US03 |
| 4 | Complete a task | US04 |
| 5 | Search a task | US05 |
| 6 | Assign a priority | US06 (customer feedback) |

## Layout

```
todo.py                     domain model: Task, TaskManager, JSON persistence
cli.py                      command-line front-end
gui.py                      Tkinter front-end (add, edit, complete, delete, search)
test_todo.py                21 pytest tests (TDD)
requirements.txt            pytest
.github/workflows/ci.yml    continuous-integration pipeline
```

## Run

```bash
python3 -m pip install -r requirements.txt
python3 -m pytest -q          # 21 passed
python3 cli.py add "Write the report" --priority High
python3 cli.py list
python3 cli.py done 1
python3 cli.py search report
python3 gui.py                # graphical front-end
```

Tasks are stored in `tasks.json`, written atomically so that an interrupted
save never leaves a truncated file. The graphical front-end offers the same
operations as the command line: select a task to load and edit it, double-click
its status cell to complete it, or type in the search field for a
case-insensitive partial match.

## Design notes

* The domain has no dependency on the user interface or on the storage format.
* Defensive validation lives in the entity (`Task.__post_init__`), so every
  entry point benefits from it.
* `TaskManager.load` returns an empty manager for a missing file: first launch
  needs no special case.
* The next identifier is persisted, so deleting the last task does not cause an
  identifier to be reused.
