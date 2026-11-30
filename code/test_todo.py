"""pytest suite for the To-Do domain -- written before the implementation.

Each test follows the same shape: given a state, when an action is performed,
then the observable result is checked.
"""

import json

import pytest

from todo import PRIORITIES, Task, TaskManager, TaskNotFound, ValidationError


# --------------------------------------------------------------------------- #
# Cycle 1 -- adding a task
# --------------------------------------------------------------------------- #
def test_add_task_appends_it_to_the_list():
    # Given an empty list
    manager = TaskManager()

    # When the user adds "Complete TP"
    task = manager.add("Complete TP")

    # Then the list contains exactly that task
    assert len(manager) == 1
    assert manager.all() == [task]
    assert task.title == "Complete TP"
    assert task.done is False


def test_add_task_rejects_a_blank_title():
    manager = TaskManager()
    with pytest.raises(ValidationError):
        manager.add("   ")


def test_identifiers_are_unique_and_increasing():
    manager = TaskManager()
    first = manager.add("Write the report")
    second = manager.add("Review the report")
    assert (first.id, second.id) == (1, 2)


# --------------------------------------------------------------------------- #
# Cycle 2 -- completing a task
# --------------------------------------------------------------------------- #
def test_complete_task_marks_it_as_done():
    manager = TaskManager()
    task = manager.add("Complete TP")

    manager.complete(task.id)

    assert manager.get(task.id).done is True
    assert manager.stats() == {"total": 1, "done": 1, "open": 0}


def test_complete_unknown_task_raises():
    manager = TaskManager()
    with pytest.raises(TaskNotFound):
        manager.complete(99)


def test_pending_returns_only_unfinished_tasks():
    manager = TaskManager()
    done = manager.add("Add a task")
    manager.add("Delete a task")
    manager.complete(done.id)

    assert [task.title for task in manager.pending()] == ["Delete a task"]


# --------------------------------------------------------------------------- #
# Cycle 3 -- deleting a task
# --------------------------------------------------------------------------- #
def test_delete_task_removes_it():
    manager = TaskManager()
    task = manager.add("Temporary task")

    manager.delete(task.id)

    assert len(manager) == 0
    with pytest.raises(TaskNotFound):
        manager.get(task.id)


def test_delete_unknown_task_raises():
    manager = TaskManager()
    with pytest.raises(TaskNotFound):
        manager.delete(42)


def test_deleted_identifier_is_not_reused():
    manager = TaskManager()
    first = manager.add("First")
    manager.delete(first.id)
    second = manager.add("Second")
    assert second.id == first.id + 1


# --------------------------------------------------------------------------- #
# Cycle 4 -- modifying and searching
# --------------------------------------------------------------------------- #
def test_update_modifies_title_and_priority():
    manager = TaskManager()
    task = manager.add("Buy milk")

    manager.update(task.id, title="Buy bread", priority="High")

    assert task.title == "Buy bread"
    assert task.priority == "High"


def test_update_rejects_an_unknown_priority():
    manager = TaskManager()
    task = manager.add("Buy milk")
    with pytest.raises(ValidationError):
        manager.update(task.id, priority="Urgent")


def test_search_is_case_insensitive_and_partial():
    manager = TaskManager()
    manager.add("Write the report")
    manager.add("Review the REPORT")
    manager.add("Call the supervisor")

    results = manager.search("report")

    assert len(results) == 2


# --------------------------------------------------------------------------- #
# Cycle 5 -- priority (customer feedback) and persistence
# --------------------------------------------------------------------------- #
def test_priority_defaults_to_medium():
    manager = TaskManager()
    assert manager.add("Task without priority").priority == "Medium"


def test_invalid_priority_is_rejected_on_creation():
    manager = TaskManager()
    with pytest.raises(ValidationError):
        manager.add("Task", priority="Critical")


def test_save_and_load_round_trip(tmp_path):
    manager = TaskManager()
    task = manager.add("Persistent task", priority="High")
    manager.complete(task.id)
    path = tmp_path / "tasks.json"

    manager.save(path)
    restored = TaskManager.load(path)

    assert len(restored) == 1
    assert restored.get(task.id).title == "Persistent task"
    assert restored.get(task.id).priority == "High"
    assert restored.get(task.id).done is True


def test_load_missing_file_returns_empty_manager(tmp_path):
    assert len(TaskManager.load(tmp_path / "absent.json")) == 0


def test_saved_file_is_readable_json(tmp_path):
    manager = TaskManager()
    manager.add("Check the format")
    path = tmp_path / "tasks.json"
    manager.save(path)

    payload = json.loads(path.read_text(encoding="utf-8"))

    assert payload["tasks"][0]["title"] == "Check the format"
    assert payload["next_id"] == 2


@pytest.mark.parametrize("priority", PRIORITIES)
def test_every_priority_is_accepted(priority):
    manager = TaskManager()
    assert manager.add("Task", priority=priority).priority == priority


def test_task_entity_rejects_invalid_data():
    with pytest.raises(ValidationError):
        Task(id=1, title="")
    with pytest.raises(ValidationError):
        Task(id=1, title="Valid", priority="None")
