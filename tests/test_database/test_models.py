"""Tests for database models."""

from datetime import datetime

from jas.database.models import Epic, Task


def test_epic_create_and_retrieve(test_db):
    """Test creating and retrieving an epic."""
    epic = Epic(
        title="Test Epic",
        description="A test epic",
        status="active",
        current_goal="Build something cool",
    )

    epic_id = epic.save()
    assert epic_id is not None
    assert epic.id == epic_id

    # Retrieve epic
    retrieved = Epic.get_by_id(epic_id)
    assert retrieved is not None
    assert retrieved.title == "Test Epic"
    assert retrieved.description == "A test epic"
    assert retrieved.status == "active"
    assert retrieved.current_goal == "Build something cool"


def test_epic_update(test_db):
    """Test updating an epic."""
    epic = Epic(title="Original Title", status="active")
    epic.save()

    # Update
    epic.title = "Updated Title"
    epic.status = "paused"
    epic.save()

    # Retrieve and verify
    retrieved = Epic.get_by_id(epic.id)
    assert retrieved.title == "Updated Title"
    assert retrieved.status == "paused"


def test_epic_get_all(test_db):
    """Test getting all epics."""
    Epic(title="Epic 1", status="active").save()
    Epic(title="Epic 2", status="paused").save()
    Epic(title="Epic 3", status="active").save()

    # Get all
    all_epics = Epic.get_all()
    assert len(all_epics) == 3

    # Get filtered by status
    active_epics = Epic.get_all(status="active")
    assert len(active_epics) == 2


def test_epic_delete(test_db):
    """Test deleting an epic."""
    epic = Epic(title="To Delete", status="active")
    epic.save()
    epic_id = epic.id

    epic.delete()

    # Verify deletion
    retrieved = Epic.get_by_id(epic_id)
    assert retrieved is None


def test_task_create_and_retrieve(test_db):
    """Test creating and retrieving a task."""
    task = Task(
        title="Test Task",
        description="A test task",
        priority=0,
        status="todo",
    )

    task_id = task.save()
    assert task_id is not None

    # Retrieve task
    retrieved = Task.get_by_id(task_id)
    assert retrieved is not None
    assert retrieved.title == "Test Task"
    assert retrieved.priority == 0
    assert retrieved.status == "todo"


def test_task_with_epic(test_db):
    """Test task associated with epic."""
    # Create epic
    epic = Epic(title="Test Epic", status="active")
    epic.save()

    # Create task for epic
    task = Task(
        title="Epic Task",
        priority=0,
        status="todo",
        epic_id=epic.id,
    )
    task.save()

    # Retrieve tasks for epic
    epic_tasks = Task.get_by_epic(epic.id)
    assert len(epic_tasks) == 1
    assert epic_tasks[0].title == "Epic Task"


def test_task_priority_filtering(test_db):
    """Test filtering tasks by priority."""
    Task(title="P0 Task", priority=0, status="todo").save()
    Task(title="P1 Task", priority=1, status="todo").save()
    Task(title="P0 Task 2", priority=0, status="todo").save()

    p0_tasks = Task.get_all(priority=0)
    assert len(p0_tasks) == 2

    p1_tasks = Task.get_all(priority=1)
    assert len(p1_tasks) == 1


def test_task_status_update(test_db):
    """Test updating task status."""
    task = Task(title="Test Task", priority=1, status="todo")
    task.save()

    # Update to in_progress
    task.status = "in_progress"
    task.save()

    retrieved = Task.get_by_id(task.id)
    assert retrieved.status == "in_progress"

    # Update to done with completion time
    task.status = "done"
    task.completed_at = datetime.now()
    task.save()

    retrieved = Task.get_by_id(task.id)
    assert retrieved.status == "done"
    assert retrieved.completed_at is not None

