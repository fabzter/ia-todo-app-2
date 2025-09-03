"""Mappers between domain entities and web API models."""

from domain.task import Task as DomainTask
from domain.user import User as DomainUser
from infrastructure.web.models import TaskInDB


class TaskWebMapper:
    """Mapper between domain Task entities and web API models."""

    @staticmethod
    def to_web_model(domain_task: DomainTask) -> TaskInDB:
        """Convert domain entity to web API model."""
        return TaskInDB(
            id=domain_task.id,
            title=domain_task.title,
            description=domain_task.description,
            status=domain_task.status,
            priority=domain_task.priority,
            created_at=domain_task.created_at,
            updated_at=domain_task.updated_at,
        )

    @staticmethod
    def to_web_models(domain_tasks: list[DomainTask]) -> list[TaskInDB]:
        """Convert list of domain entities to web API models."""
        return [TaskWebMapper.to_web_model(task) for task in domain_tasks]


class UserWebMapper:
    """Mapper between domain User entities and web API models."""

    @staticmethod
    def to_domain(user_id: int, hashed_password: str) -> DomainUser:
        """Create domain entity from web layer data."""
        return DomainUser(id=user_id, hashed_password=hashed_password)
