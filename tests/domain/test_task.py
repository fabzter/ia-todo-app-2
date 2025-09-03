"""Unit tests for Task domain entity."""

from datetime import datetime

import pytest

from domain.task import Task, TaskFactory, TaskPriority, TaskStatus


class TestTask:
    """Test cases for Task domain entity."""

    def test_task_creation(self):
        """Test basic task creation."""
        task = Task(
            title="Test Task",
            description="Test Description",
            priority=TaskPriority.HIGH,
            status=TaskStatus.PENDING,
        )

        assert task.title == "Test Task"
        assert task.description == "Test Description"
        assert task.priority == TaskPriority.HIGH
        assert task.status == TaskStatus.PENDING
        assert task.id is None

    def test_task_defaults(self):
        """Test task creation with default values."""
        task = Task(title="Test Task")

        assert task.title == "Test Task"
        assert task.description is None
        assert task.priority == TaskPriority.MEDIUM
        assert task.status == TaskStatus.PENDING

    def test_update_status(self):
        """Test updating task status."""
        task = TaskFactory.create_task(title="Test Task")
        original_updated_at = task.updated_at

        task.update_status(TaskStatus.IN_PROGRESS)

        assert task.status == TaskStatus.IN_PROGRESS
        assert task.updated_at > original_updated_at

    def test_update_priority(self):
        """Test updating task priority."""
        task = TaskFactory.create_task(title="Test Task")
        original_updated_at = task.updated_at

        task.update_priority(TaskPriority.HIGH)

        assert task.priority == TaskPriority.HIGH
        assert task.updated_at > original_updated_at

    def test_task_equality(self):
        """Test task equality comparison."""
        task1 = Task(title="Test", id=1)
        task2 = Task(title="Test", id=1)
        task3 = Task(title="Test", id=2)
        task4 = Task(title="Test")  # No ID

        assert task1 == task2
        assert task1 != task3
        assert task4 != task1  # No ID means not equal
        assert task4 != "not a task"

    def test_task_repr(self):
        """Test task string representation."""
        task = Task(title="Test Task", id=1, status=TaskStatus.IN_PROGRESS)

        expected = "Task(id=1, title='Test Task', status=TaskStatus.IN_PROGRESS)"
        assert repr(task) == expected


class TestTaskFactory:
    """Test cases for TaskFactory."""

    def test_create_task_success(self):
        """Test successful task creation via factory."""
        task = TaskFactory.create_task(
            title="Test Task",
            description="Test Description",
            priority=TaskPriority.HIGH,
        )

        assert task.title == "Test Task"
        assert task.description == "Test Description"
        assert task.priority == TaskPriority.HIGH
        assert task.status == TaskStatus.PENDING
        assert isinstance(task.created_at, datetime)
        assert isinstance(task.updated_at, datetime)

    def test_create_task_with_defaults(self):
        """Test task creation with default values."""
        task = TaskFactory.create_task(title="Test Task")

        assert task.title == "Test Task"
        assert task.description is None
        assert task.priority == TaskPriority.MEDIUM
        assert task.status == TaskStatus.PENDING

    def test_create_task_empty_title_raises_error(self):
        """Test that empty title raises ValueError."""
        with pytest.raises(ValueError, match="Task title cannot be empty"):
            TaskFactory.create_task(title="")

        with pytest.raises(ValueError, match="Task title cannot be empty"):
            TaskFactory.create_task(title="   ")

    def test_create_task_title_too_long_raises_error(self):
        """Test that title exceeding 2048 characters raises ValueError."""
        long_title = "x" * 2049

        with pytest.raises(
            ValueError, match="Task title cannot exceed 2048 characters"
        ):
            TaskFactory.create_task(title=long_title)

    def test_create_task_description_too_long_raises_error(self):
        """Test that description exceeding 65535 characters raises ValueError."""
        long_description = "x" * 65536

        with pytest.raises(
            ValueError, match="Task description cannot exceed 65535 characters"
        ):
            TaskFactory.create_task(title="Test", description=long_description)

    def test_create_task_strips_whitespace(self):
        """Test that factory strips whitespace from title and description."""
        task = TaskFactory.create_task(
            title="  Test Task  ", description="  Test Description  "
        )

        assert task.title == "Test Task"
        assert task.description == "Test Description"

    def test_create_task_with_all_parameters(self):
        """Test task creation with all parameters specified."""
        created_at = datetime(2023, 1, 1, 12, 0, 0)
        updated_at = datetime(2023, 1, 1, 12, 30, 0)

        task = TaskFactory.create_task(
            title="Test Task",
            description="Test Description",
            priority=TaskPriority.LOW,
            id=42,
            status=TaskStatus.COMPLETED,
            created_at=created_at,
            updated_at=updated_at,
        )

        assert task.id == 42
        assert task.title == "Test Task"
        assert task.description == "Test Description"
        assert task.priority == TaskPriority.LOW
        assert task.status == TaskStatus.COMPLETED
        assert task.created_at == created_at
        assert task.updated_at == updated_at


class TestTaskEnums:
    """Test cases for Task enums."""

    def test_task_status_values(self):
        """Test TaskStatus enum values."""
        assert TaskStatus.PENDING == "pending"
        assert TaskStatus.IN_PROGRESS == "in_progress"
        assert TaskStatus.COMPLETED == "completed"

    def test_task_priority_values(self):
        """Test TaskPriority enum values."""
        assert TaskPriority.LOW == "low"
        assert TaskPriority.MEDIUM == "medium"
        assert TaskPriority.HIGH == "high"
