"""Dependency injection container - simplified approach."""

from sqlalchemy.orm import Session

from application.services.auth_service import AuthService
from application.services.task_service import TaskService
from infrastructure.persistence.sqlite_auth_repository import SqliteAuthRepository
from infrastructure.persistence.sqlite_task_repository import SqliteTaskRepository
from infrastructure.security.password_manager import PasswordManager
from infrastructure.security.token_manager import TokenManager

# Singleton instances
_password_manager = PasswordManager()
_token_manager = TokenManager()


# FastAPI dependency functions
def get_task_service(session: Session) -> TaskService:
    """FastAPI dependency for task service."""
    task_repository = SqliteTaskRepository(session)
    return TaskService(task_repository=task_repository)


def get_auth_service(session: Session) -> AuthService:
    """FastAPI dependency for auth service."""
    auth_repository = SqliteAuthRepository(session)
    return AuthService(
        auth_repo=auth_repository,
        password_manager=_password_manager,
        token_manager=_token_manager,
    )
