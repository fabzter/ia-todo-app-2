"""Integration tests for SqliteTaskRepository."""

from datetime import datetime

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from domain.task import TaskFactory, TaskPriority, TaskStatus
from infrastructure.persistence.models import Base
from infrastructure.persistence.models import Task as PersistenceTask
from infrastructure.persistence.sqlite_task_repository import (
    SqliteTaskRepository,
    TaskMapper,
)


@pytest.fixture
def in_memory_db():
    """Create an in-memory SQLite database for testing."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return engine


@pytest.fixture
def db_session(in_memory_db):
    """Create a database session for testing."""
    Session = sessionmaker(bind=in_memory_db)
    session = Session()
    yield session
    session.close()


@pytest.fixture
def task_repository(db_session):
    """Create a TaskRepository instance for testing."""
    return SqliteTaskRepository(session=db_session)


@pytest.fixture
def sample_persistence_task(db_session):
    """Create a sample persistence task in the database."""
    task = PersistenceTask(
        title="Test Task",
        description="Test Description",
        status="pending",
        priority="high",
        created_at=datetime(2023, 1, 1, 12, 0, 0),
        updated_at=datetime(2023, 1, 1, 12, 0, 0),
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)
    return task


class TestTaskMapper:
    """Test cases for TaskMapper."""

    def test_to_domain(self, sample_persistence_task):
        """Test converting persistence model to domain entity."""
        domain_task = TaskMapper.to_domain(sample_persistence_task)

        assert domain_task.id == sample_persistence_task.id
        assert domain_task.title == "Test Task"
        assert domain_task.description == "Test Description"
        assert domain_task.status == TaskStatus.PENDING
        assert domain_task.priority == TaskPriority.HIGH
        assert domain_task.created_at == sample_persistence_task.created_at
        assert domain_task.updated_at == sample_persistence_task.updated_at

    def test_to_persistence(self):
        """Test converting domain entity to persistence model."""
        domain_task = TaskFactory.create_task(
            id=1,
            title="Test Task",
            description="Test Description",
            priority=TaskPriority.LOW,
            status=TaskStatus.COMPLETED,
        )

        persistence_task = TaskMapper.to_persistence(domain_task)

        assert persistence_task.id == 1
        assert persistence_task.title == "Test Task"
        assert persistence_task.description == "Test Description"
        assert persistence_task.status == "completed"
        assert persistence_task.priority == "low"
        assert persistence_task.created_at == domain_task.created_at
        assert persistence_task.updated_at == domain_task.updated_at


class TestSqliteTaskRepository:
    """Test cases for SqliteTaskRepository."""

    def test_create_task(self, task_repository, db_session):
        """Test creating a task through repository."""
        # Act
        created_task = task_repository.create_task(
            title="New Task",
            description="New Description",
            priority=TaskPriority.MEDIUM,
        )

        # Assert
        assert created_task.id is not None
        assert created_task.title == "New Task"
        assert created_task.description == "New Description"
        assert created_task.priority == TaskPriority.MEDIUM
        assert created_task.status == TaskStatus.PENDING
        assert isinstance(created_task.created_at, datetime)
        assert isinstance(created_task.updated_at, datetime)

        # Verify in database
        db_task = (
            db_session.query(PersistenceTask).filter_by(id=created_task.id).first()
        )
        assert db_task is not None
        assert db_task.title == "New Task"
        assert db_task.status == "pending"
        assert db_task.priority == "medium"

    def test_get_by_id_found(self, task_repository, sample_persistence_task):
        """Test getting task by ID when task exists."""
        # Act
        result = task_repository.get_by_id(sample_persistence_task.id)

        # Assert
        assert result is not None
        assert result.id == sample_persistence_task.id
        assert result.title == "Test Task"
        assert result.status == TaskStatus.PENDING
        assert result.priority == TaskPriority.HIGH

    def test_get_by_id_not_found(self, task_repository):
        """Test getting task by ID when task doesn't exist."""
        # Act
        result = task_repository.get_by_id(999)

        # Assert
        assert result is None

    def test_get_all_empty(self, task_repository):
        """Test getting all tasks when database is empty."""
        # Act
        result = task_repository.get_all()

        # Assert
        assert result == []

    def test_get_all_with_tasks(
        self, task_repository, sample_persistence_task, db_session
    ):
        """Test getting all tasks when tasks exist."""
        # Add another task
        task2 = PersistenceTask(
            title="Second Task",
            description="Second Description",
            status="in_progress",
            priority="low",
        )
        db_session.add(task2)
        db_session.commit()

        # Act
        result = task_repository.get_all()

        # Assert
        assert len(result) == 2
        titles = [task.title for task in result]
        assert "Test Task" in titles
        assert "Second Task" in titles

    def test_update_success(self, task_repository, sample_persistence_task):
        """Test successful task update."""
        # Arrange
        domain_task = task_repository.get_by_id(sample_persistence_task.id)
        domain_task.update_status(TaskStatus.COMPLETED)
        domain_task.title = "Updated Title"

        # Act
        updated_task = task_repository.update(domain_task)

        # Assert
        assert updated_task is not None
        assert updated_task.id == sample_persistence_task.id
        assert updated_task.title == "Updated Title"
        assert updated_task.status == TaskStatus.COMPLETED

    def test_update_not_found(self, task_repository):
        """Test updating task that doesn't exist."""
        # Arrange
        non_existent_task = TaskFactory.create_task(
            id=999, title="Non-existent", priority=TaskPriority.LOW
        )

        # Act
        result = task_repository.update(non_existent_task)

        # Assert
        assert result is None

    def test_delete_success(self, task_repository, sample_persistence_task, db_session):
        """Test successful task deletion."""
        task_id = sample_persistence_task.id

        # Act
        task_repository.delete(task_id)

        # Assert
        deleted_task = db_session.query(PersistenceTask).filter_by(id=task_id).first()
        assert deleted_task is None

    def test_delete_not_found(self, task_repository, db_session):
        """Test deleting task that doesn't exist."""
        # Act (should not raise exception)
        task_repository.delete(999)

        # Assert - no exception should be raised
        assert True
