from datetime import datetime, timezone
from typing import List, Optional

from application.repositories.task_repository import TaskRepository
from domain.task import Task, TaskPriority, TaskStatus


class TaskService:
    def __init__(self, task_repository: TaskRepository):
        self.task_repository = task_repository

    def create_task(
        self, title: str, description: Optional[str], priority: TaskPriority
    ) -> Task:
        return self.task_repository.create_task(title, description, priority)

    def get_task_by_id(self, task_id: int) -> Optional[Task]:
        return self.task_repository.get_by_id(task_id)

    def get_all_tasks(self) -> List[Task]:
        return self.task_repository.get_all()

    def update_task(
        self,
        task_id: int,
        title: Optional[str] = None,
        description: Optional[str] = None,
        status: Optional[TaskStatus] = None,
    ) -> Optional[Task]:
        task = self.get_task_by_id(task_id)
        if not task:
            return None

        update_made = False
        if title is not None:
            task.title = title
            update_made = True
        if description is not None:
            task.description = description
            update_made = True
        if status is not None:
            task.status = status
            update_made = True

        if update_made:
            task.updated_at = datetime.now(timezone.utc)
            return self.task_repository.update(task)

        return task

    def delete_task(self, task_id: int) -> None:
        return self.task_repository.delete(task_id)
