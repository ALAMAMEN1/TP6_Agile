"""Core domain model of the To-Do List application.

This module contains no user-interface code and no persistence format details
leaking into the domain objects, so that it can be tested in isolation (TDD)
and reused by the command-line and the Tkinter layers.
"""

from __future__ import annotations

import json
import os
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, Iterator

PRIORITIES = ("High", "Medium", "Low")
DEFAULT_PRIORITY = "Medium"


# --------------------------------------------------------------------------- #
# Domain errors
# --------------------------------------------------------------------------- #
class TodoError(Exception):
    """Base class for every error raised by the domain."""


class ValidationError(TodoError, ValueError):
    """Raised when a field of a task is not acceptable."""


class TaskNotFound(TodoError, KeyError):
    """Raised when a task identifier does not exist."""


# --------------------------------------------------------------------------- #
# Entity
# --------------------------------------------------------------------------- #
@dataclass
class Task:
    """A single To-Do item."""

    id: int
    title: str
    done: bool = False
    priority: str = DEFAULT_PRIORITY

    def __post_init__(self) -> None:
        self.title = self.title.strip()
        if not self.title:
            raise ValidationError("A task needs a non-empty title.")
        if self.priority not in PRIORITIES:
            raise ValidationError(f"Unknown priority: {self.priority!r}")

    def as_dict(self) -> dict:
        return asdict(self)

    def __str__(self) -> str:
        box = "[x]" if self.done else "[ ]"
        return f"{box} {self.id:>2}. {self.title}  ({self.priority})"


# --------------------------------------------------------------------------- #
# Aggregate / service
# --------------------------------------------------------------------------- #
class TaskManager:
    """In-memory collection of tasks with the operations of the backlog."""

    def __init__(self, tasks: Iterable[Task] | None = None) -> None:
        self._tasks: dict[int, Task] = {}
        self._next_id = 1
        for task in tasks or ():
            self._register(task)

    # -- helpers ----------------------------------------------------------- #
    def _register(self, task: Task) -> None:
        self._tasks[task.id] = task
        self._next_id = max(self._next_id, task.id + 1)

    # -- commands ---------------------------------------------------------- #
    def add(self, title: str, priority: str = DEFAULT_PRIORITY) -> Task:
        """Create a task and return it."""
        title = title.strip()
        if not title:
            raise ValidationError("A task needs a non-empty title.")
        task = Task(id=self._next_id, title=title, priority=priority)
        self._register(task)
        return task

    def update(
        self,
        task_id: int,
        *,
        title: str | None = None,
        priority: str | None = None,
    ) -> Task:
        """Modify the title and/or the priority of an existing task."""
        task = self.get(task_id)
        if title is not None:
            title = title.strip()
            if not title:
                raise ValidationError("A task needs a non-empty title.")
            task.title = title
        if priority is not None:
            if priority not in PRIORITIES:
                raise ValidationError(f"Unknown priority: {priority!r}")
            task.priority = priority
        return task

    def complete(self, task_id: int) -> Task:
        """Mark a task as completed."""
        task = self.get(task_id)
        task.done = True
        return task

    def delete(self, task_id: int) -> None:
        """Remove a task from the list."""
        self.get(task_id)  # raises TaskNotFound when absent
        del self._tasks[task_id]

    # -- queries ----------------------------------------------------------- #
    def get(self, task_id: int) -> Task:
        try:
            return self._tasks[task_id]
        except KeyError:
            raise TaskNotFound(f"No task with id {task_id}.") from None

    def all(self) -> list[Task]:
        return [self._tasks[key] for key in sorted(self._tasks)]

    def pending(self) -> list[Task]:
        return [task for task in self.all() if not task.done]

    def search(self, keyword: str) -> list[Task]:
        """Case-insensitive substring search on the title."""
        needle = keyword.strip().lower()
        if not needle:
            return self.all()
        return [task for task in self.all() if needle in task.title.lower()]

    def stats(self) -> dict[str, int]:
        total = len(self._tasks)
        done = sum(1 for task in self._tasks.values() if task.done)
        return {"total": total, "done": done, "open": total - done}

    # -- dunder ------------------------------------------------------------ #
    def __len__(self) -> int:
        return len(self._tasks)

    def __iter__(self) -> Iterator[Task]:
        return iter(self.all())

    # -- persistence ------------------------------------------------------- #
    def to_dict(self) -> dict:
        return {"next_id": self._next_id, "tasks": [t.as_dict() for t in self.all()]}

    @classmethod
    def from_dict(cls, payload: dict) -> "TaskManager":
        manager = cls(Task(**row) for row in payload.get("tasks", []))
        manager._next_id = max(manager._next_id, payload.get("next_id", 1))
        return manager

    def save(self, path: str | Path) -> None:
        """Write the list to a JSON file atomically (no half-written file)."""
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=target.parent, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                json.dump(self.to_dict(), stream, indent=2, ensure_ascii=False)
            os.replace(tmp, target)
        except BaseException:
            os.unlink(tmp)
            raise

    @classmethod
    def load(cls, path: str | Path) -> "TaskManager":
        """Read a JSON file, or return an empty manager when it does not exist."""
        source = Path(path)
        if not source.exists():
            return cls()
        with source.open(encoding="utf-8") as stream:
            return cls.from_dict(json.load(stream))
