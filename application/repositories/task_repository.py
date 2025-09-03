from abc import ABC, abstractmethod
from typing import List, Optional

from domain.task import Task, TaskPriority


class TaskRepository(ABC):
    @abstractmethod
    def create_task(
        self, title: str, description: Optional[str], priority: TaskPriority
    ) -> Task:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, task_id: int) -> Optional[Task]:
        raise NotImplementedError

    @abstractmethod
    def get_all(self) -> List[Task]:
        raise NotImplementedError

    @abstractmethod
    def update(self, task: Task) -> Optional[Task]:
        raise NotImplementedError

    @abstractmethod
    def delete(self, task_id: int) -> None:
        raise NotImplementedError
