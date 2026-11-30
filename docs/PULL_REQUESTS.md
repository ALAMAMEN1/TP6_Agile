# Pull requests

The practical work asks the team to develop each feature on a short-lived
branch and to integrate it through a reviewed pull request.

| PR | Branch | Feature | Review focus |
|----|--------|---------|--------------|
| #1 | `feature/add-task` | Add a task | Blank-title rule, increasing identifiers |
| #2 | `feature/complete-task` | Complete a task | State, counters, unknown identifier |
| #3 | `feature/delete-task` | Delete a task | Removal and identifier not reused |

Each branch must be green before the merge:

```bash
python3 -m pytest -q code
```

The repository keeps `main` releasable: the GitHub Actions pipeline runs the
21 tests on Python 3.11 and 3.12 for every push and every pull request.
