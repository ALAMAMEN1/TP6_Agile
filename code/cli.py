"""Command-line front-end of the To-Do List application.

The CLI is a thin adapter: it parses arguments, calls the domain and prints
results.  All the rules live in :mod:`todo`, which keeps them testable.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from todo import DEFAULT_PRIORITY, PRIORITIES, Task, TaskManager, TodoError

DEFAULT_FILE = Path("tasks.json")


# --------------------------------------------------------------------------- #
# Rendering
# --------------------------------------------------------------------------- #
def render(tasks: list[Task]) -> str:
    """Return a plain-text table for the given tasks."""
    if not tasks:
        return "  (no task)"
    width = max(len(task.title) for task in tasks)
    lines = []
    for task in tasks:
        box = "[x]" if task.done else "[ ]"
        lines.append(
            f"  {box} {task.id:>3}  {task.title:<{width}}  {task.priority:<6}"
        )
    return "\n".join(lines)


# --------------------------------------------------------------------------- #
# Commands
# --------------------------------------------------------------------------- #
def cmd_add(args, manager: TaskManager) -> int:
    task = manager.add(args.title, priority=args.priority)
    print(f"Added task {task.id}: {task.title} ({task.priority})")
    return 0


def cmd_list(args, manager: TaskManager) -> int:
    tasks = manager.pending() if args.open else manager.all()
    print(render(tasks))
    return 0


def cmd_done(args, manager: TaskManager) -> int:
    task = manager.complete(args.id)
    print(f"Completed task {task.id}: {task.title}")
    return 0


def cmd_delete(args, manager: TaskManager) -> int:
    task = manager.get(args.id)
    manager.delete(task.id)
    print(f"Deleted task {task.id}: {task.title}")
    return 0


def cmd_edit(args, manager: TaskManager) -> int:
    task = manager.update(args.id, title=args.title, priority=args.priority)
    print(f"Updated task {task.id}: {task.title} ({task.priority})")
    return 0


def cmd_search(args, manager: TaskManager) -> int:
    print(render(manager.search(args.keyword)))
    return 0


def cmd_stats(args, manager: TaskManager) -> int:
    stats = manager.stats()
    print(
        f"{stats['total']} task(s): {stats['done']} done, {stats['open']} open"
    )
    return 0


# --------------------------------------------------------------------------- #
# Argument parsing
# --------------------------------------------------------------------------- #
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="todo", description="Manage a To-Do list.")
    parser.add_argument(
        "--file",
        type=Path,
        default=DEFAULT_FILE,
        help=f"JSON storage file (default: {DEFAULT_FILE})",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="add a task")
    add.add_argument("title")
    add.add_argument("--priority", choices=PRIORITIES, default=DEFAULT_PRIORITY)
    add.set_defaults(func=cmd_add)

    listing = sub.add_parser("list", help="list tasks")
    listing.add_argument("--open", action="store_true", help="only unfinished tasks")
    listing.set_defaults(func=cmd_list)

    done = sub.add_parser("done", help="mark a task as completed")
    done.add_argument("id", type=int)
    done.set_defaults(func=cmd_done)

    delete = sub.add_parser("delete", help="delete a task")
    delete.add_argument("id", type=int)
    delete.set_defaults(func=cmd_delete)

    edit = sub.add_parser("edit", help="modify a task")
    edit.add_argument("id", type=int)
    edit.add_argument("--title")
    edit.add_argument("--priority", choices=PRIORITIES)
    edit.set_defaults(func=cmd_edit)

    search = sub.add_parser("search", help="search a keyword in the titles")
    search.add_argument("keyword")
    search.set_defaults(func=cmd_search)

    stats = sub.add_parser("stats", help="show a small summary")
    stats.set_defaults(func=cmd_stats)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    manager = TaskManager.load(args.file)
    try:
        status = args.func(args, manager)
    except TodoError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    manager.save(args.file)
    return status


if __name__ == "__main__":
    raise SystemExit(main())
