from abc import ABC, abstractmethod
from typing import Optional

from domain.user import User


class AuthRepository(ABC):
    @abstractmethod
    def get_user(self) -> Optional[User]:
        pass

    @abstractmethod
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        pass

    @abstractmethod
    def save_user(self, hashed_password: str) -> None:
        pass
