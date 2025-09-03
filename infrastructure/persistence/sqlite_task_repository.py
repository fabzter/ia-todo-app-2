from typing import List, Optional

from sqlalchemy.orm import Session

from application.repositories.task_repository import TaskRepository
from domain.task import Task as DomainTask
from domain.task import TaskFactory, TaskPriority, TaskStatus
from infrastructure.persistence.models import Task as PersistenceTask


class TaskMapper:
    """Mapper between domain entities and persistence models."""

    @staticmethod
    def to_domain(persistence_task: PersistenceTask) -> DomainTask:
        """Convert persistence model to domain entity."""
        return TaskFactory.create_task(
            id=persistence_task.id,
            title=persistence_task.title,
            description=persistence_task.description,
            status=TaskStatus(persistence_task.status),
            priority=TaskPriority(persistence_task.priority),
            created_at=persistence_task.created_at,
            updated_at=persistence_task.updated_at,
        )

    @staticmethod
    def to_persistence(domain_task: DomainTask) -> PersistenceTask:
        """Convert domain entity to persistence model."""
        return PersistenceTask(
            id=domain_task.id,
            title=domain_task.title,
            description=domain_task.description,
            status=domain_task.status.value,
            priority=domain_task.priority.value,
            created_at=domain_task.created_at,
            updated_at=domain_task.updated_at,
        )


class SqliteTaskRepository(TaskRepository):
    def __init__(self, session: Session):
        self.session = session
        self.mapper = TaskMapper()

    def create_task(
        self, title: str, description: Optional[str], priority: TaskPriority
    ) -> DomainTask:
        # Create domain entity first (with validation)
        domain_task = TaskFactory.create_task(
            title=title,
            description=description,
            priority=priority,
        )

        # Convert to persistence model
        db_task = PersistenceTask(
            title=domain_task.title,
            description=domain_task.description,
            status=domain_task.status.value,
            priority=domain_task.priority.value,
            created_at=domain_task.created_at,
            updated_at=domain_task.updated_at,
        )

        self.session.add(db_task)
        self.session.commit()
        self.session.refresh(db_task)

        return self.mapper.to_domain(db_task)

    def get_by_id(self, task_id: int) -> Optional[DomainTask]:
        db_task = (
            self.session.query(PersistenceTask)
            .filter(PersistenceTask.id == task_id)
            .first()
        )
        return self.mapper.to_domain(db_task) if db_task else None

    def get_all(self) -> List[DomainTask]:
        all_db_tasks = self.session.query(PersistenceTask).all()
        return [self.mapper.to_domain(task) for task in all_db_tasks]

    def update(self, task: DomainTask) -> Optional[DomainTask]:
        db_task = (
            self.session.query(PersistenceTask)
            .filter(PersistenceTask.id == task.id)
            .first()
        )
        if not db_task:
            return None

        # Update attributes from the domain model
        db_task.title = task.title
        db_task.description = task.description
        db_task.status = task.status.value
        db_task.priority = task.priority.value
        db_task.updated_at = task.updated_at

        self.session.commit()
        self.session.refresh(db_task)
        return self.mapper.to_domain(db_task)

    def delete(self, task_id: int) -> None:
        db_task = (
            self.session.query(PersistenceTask)
            .filter(PersistenceTask.id == task_id)
            .first()
        )
        if db_task:
            self.session.delete(db_task)
            self.session.commit()
