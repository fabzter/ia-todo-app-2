import enum
from datetime import datetime, timezone
from typing import Optional


class TaskStatus(str, enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class TaskPriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Task:
    """Pure domain entity - no framework dependencies."""

    def __init__(
        self,
        title: str,
        description: Optional[str] = None,
        status: TaskStatus = TaskStatus.PENDING,
        priority: TaskPriority = TaskPriority.MEDIUM,
        id: Optional[int] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
    ):
        self.id = id
        self.title = title
        self.description = description
        self.status = status
        self.priority = priority
        self.created_at = created_at
        self.updated_at = updated_at

    def update_status(self, new_status: TaskStatus) -> None:
        """Business rule: Update task status."""
        self.status = new_status
        self.updated_at = datetime.now(timezone.utc)

    def update_priority(self, new_priority: TaskPriority) -> None:
        """Business rule: Update task priority."""
        self.priority = new_priority
        self.updated_at = datetime.now(timezone.utc)

    def __eq__(self, other) -> bool:
        if not isinstance(other, Task):
            return False
        return self.id == other.id if self.id and other.id else False

    def __repr__(self) -> str:
        return f"Task(id={self.id}, title='{self.title}', status={self.status})"


class TaskFactory:
    """Factory for creating Task entities with proper validation."""

    @staticmethod
    def create_task(
        title: str,
        description: Optional[str] = None,
        priority: TaskPriority = TaskPriority.MEDIUM,
        id: Optional[int] = None,
        status: TaskStatus = TaskStatus.PENDING,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
    ) -> Task:
        """Create a new Task with business rule validation."""
        if not title or not title.strip():
            raise ValueError("Task title cannot be empty")

        if len(title) > 2048:
            raise ValueError("Task title cannot exceed 2048 characters")

        if description and len(description) > 65535:
            raise ValueError("Task description cannot exceed 65535 characters")

        return Task(
            title=title.strip(),
            description=description.strip() if description else None,
            priority=priority,
            status=status,
            id=id,
            created_at=created_at or datetime.now(timezone.utc),
            updated_at=updated_at or datetime.now(timezone.utc),
        )
