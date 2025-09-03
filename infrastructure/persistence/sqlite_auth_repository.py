from typing import Optional

from sqlalchemy.orm import Session

from application.repositories.auth_repository import AuthRepository
from domain.user import User
from infrastructure.persistence.models import User as UserModel


class UserMapper:
    """Mapper between domain User entities and persistence models."""

    @staticmethod
    def to_domain(persistence_user: UserModel) -> User:
        """Convert persistence model to domain entity."""
        return User(
            id=persistence_user.id, password_hash=persistence_user.password_hash
        )

    @staticmethod
    def to_persistence(domain_user: User) -> UserModel:
        """Convert domain entity to persistence model."""
        return UserModel(id=domain_user.id, password_hash=domain_user.password_hash)


class SqliteAuthRepository(AuthRepository):
    def __init__(self, db_session: Session):
        self.db_session = db_session
        self.mapper = UserMapper()

    def get_user(self) -> Optional[User]:
        user_model = self.db_session.query(UserModel).first()
        return self.mapper.to_domain(user_model) if user_model else None

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        db_user = (
            self.db_session.query(UserModel).filter(UserModel.id == user_id).first()
        )
        return self.mapper.to_domain(db_user) if db_user else None

    def save_user(self, hashed_password: str) -> None:
        user_model = UserModel(password_hash=hashed_password)
        self.db_session.add(user_model)
        self.db_session.commit()
