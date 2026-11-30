# XP practices — where to find them

This document maps each Extreme Programming practice required by Practical
Work No. 6 to the corresponding section of the report and to the code.

| XP practice | Report | Code / evidence |
|-------------|--------|-----------------|
| User stories | Exercise 1, Table 1 | Five stories US01–US05 with acceptance criteria and estimates |
| Small release | Exercise 2, Tables 2–3 | Release 1 = add + display only |
| TDD | Exercise 3, Tables 4–5 | `code/test_todo.py`, 21 tests, Red–Green–Refactor log |
| Pair programming | Exercise 4, Table 6 | Driver/navigator sessions and review notes |
| Continuous integration | Exercise 5, Figure 3 | `.github/workflows/ci.yml`, short branches, pull requests |
| Refactoring | Exercise 6, Listings 6–7 | Duplicated title validation → `Task.clean_title` |
| Customer feedback | Exercise 7, Table 8 | Priority (High/Medium/Low) added as US06 |
| Simple design | Sections 1.3 and 9 | Standard library, JSON storage, no framework |
| XP cycle | Exercise 9, Figure 5 | Requirements → stories → design → TDD → pairing → CI → release → feedback |

## Running the project

```bash
python3 -m pip install -r code/requirements.txt
python3 -m pytest -q code          # 21 passed
python3 code/cli.py list
python3 code/gui.py                # Tkinter interface
```
