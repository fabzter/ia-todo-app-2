"""Unit tests for TaskService."""

from unittest.mock import create_autospec

import pytest

from application.repositories.task_repository import TaskRepository
from application.services.task_service import TaskService
from domain.task import TaskFactory, TaskPriority, TaskStatus


@pytest.fixture
def mock_task_repo():
    return create_autospec(TaskRepository)


@pytest.fixture
def task_service(mock_task_repo):
    return TaskService(task_repository=mock_task_repo)


@pytest.fixture
def sample_task():
    return TaskFactory.create_task(
        id=1,
        title="Test Task",
        description="Test Description",
        priority=TaskPriority.HIGH,
        status=TaskStatus.PENDING,
    )


class TestTaskService:
    """Test cases for TaskService."""

    def test_create_task(self, task_service, mock_task_repo, sample_task):
        """Test task creation through service."""
        # Arrange
        mock_task_repo.create_task.return_value = sample_task

        # Act
        result = task_service.create_task(
            title="Test Task",
            description="Test Description",
            priority=TaskPriority.HIGH,
        )

        # Assert
        assert result == sample_task
        mock_task_repo.create_task.assert_called_once_with(
            "Test Task", "Test Description", TaskPriority.HIGH
        )

    def test_get_task_by_id_found(self, task_service, mock_task_repo, sample_task):
        """Test getting task by ID when task exists."""
        # Arrange
        mock_task_repo.get_by_id.return_value = sample_task

        # Act
        result = task_service.get_task_by_id(1)

        # Assert
        assert result == sample_task
        mock_task_repo.get_by_id.assert_called_once_with(1)

    def test_get_task_by_id_not_found(self, task_service, mock_task_repo):
        """Test getting task by ID when task doesn't exist."""
        # Arrange
        mock_task_repo.get_by_id.return_value = None

        # Act
        result = task_service.get_task_by_id(999)

        # Assert
        assert result is None
        mock_task_repo.get_by_id.assert_called_once_with(999)

    def test_get_all_tasks(self, task_service, mock_task_repo, sample_task):
        """Test getting all tasks."""
        # Arrange
        tasks = [sample_task]
        mock_task_repo.get_all.return_value = tasks

        # Act
        result = task_service.get_all_tasks()

        # Assert
        assert result == tasks
        mock_task_repo.get_all.assert_called_once()

    def test_update_task_status_success(
        self, task_service, mock_task_repo, sample_task
    ):
        """Test successful task status update."""
        # Arrange
        updated_task = TaskFactory.create_task(
            id=1,
            title="Test Task",
            description="Test Description",
            priority=TaskPriority.HIGH,
            status=TaskStatus.IN_PROGRESS,
        )
        mock_task_repo.get_by_id.return_value = sample_task
        mock_task_repo.update.return_value = updated_task

        # Act
        result = task_service.update_task_status(1, TaskStatus.IN_PROGRESS)

        # Assert
        assert result == updated_task
        mock_task_repo.get_by_id.assert_called_once_with(1)
        mock_task_repo.update.assert_called_once()
        # Verify the task's update_status method was called
        updated_call_args = mock_task_repo.update.call_args[0][0]
        assert updated_call_args.status == TaskStatus.IN_PROGRESS

    def test_update_task_status_task_not_found(self, task_service, mock_task_repo):
        """Test task status update when task doesn't exist."""
        # Arrange
        mock_task_repo.get_by_id.return_value = None

        # Act
        result = task_service.update_task_status(999, TaskStatus.IN_PROGRESS)

        # Assert
        assert result is None
        mock_task_repo.get_by_id.assert_called_once_with(999)
        mock_task_repo.update.assert_not_called()

    def test_update_task_status_update_fails(
        self, task_service, mock_task_repo, sample_task
    ):
        """Test task status update when repository update fails."""
        # Arrange
        mock_task_repo.get_by_id.return_value = sample_task
        mock_task_repo.update.return_value = None

        # Act
        result = task_service.update_task_status(1, TaskStatus.IN_PROGRESS)

        # Assert
        assert result is None
        mock_task_repo.get_by_id.assert_called_once_with(1)
        mock_task_repo.update.assert_called_once()

    def test_delete_task(self, task_service, mock_task_repo):
        """Test task deletion."""
        # Arrange
        mock_task_repo.delete.return_value = None

        # Act
        result = task_service.delete_task(1)

        # Assert
        assert result is None
        mock_task_repo.delete.assert_called_once_with(1)
