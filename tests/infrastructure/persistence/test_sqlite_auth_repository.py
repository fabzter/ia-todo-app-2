"""Integration tests for SqliteAuthRepository."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from domain.user import User
from infrastructure.persistence.models import Base
from infrastructure.persistence.models import User as UserModel
from infrastructure.persistence.sqlite_auth_repository import (
    SqliteAuthRepository,
    UserMapper,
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
def auth_repository(db_session):
    """Create an AuthRepository instance for testing."""
    return SqliteAuthRepository(db_session)


@pytest.fixture
def sample_user_model(db_session):
    """Create a sample user in the database."""
    user = UserModel(password_hash="password_hash_123")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


class TestUserMapper:
    """Test cases for UserMapper."""

    def test_to_domain(self, sample_user_model):
        """Test converting persistence model to domain entity."""
        domain_user = UserMapper.to_domain(sample_user_model)

        assert domain_user.id == sample_user_model.id
        assert domain_user.password_hash == "password_hash_123"

    def test_to_persistence(self):
        """Test converting domain entity to persistence model."""
        domain_user = User(id=1, password_hash="test_hash")

        persistence_user = UserMapper.to_persistence(domain_user)

        assert persistence_user.id == 1
        assert persistence_user.password_hash == "test_hash"


class TestSqliteAuthRepository:
    """Test cases for SqliteAuthRepository."""

    def test_get_user_found(self, auth_repository, sample_user_model):
        """Test getting user when user exists."""
        # Act
        result = auth_repository.get_user()

        # Assert
        assert result is not None
        assert result.id == sample_user_model.id
        assert result.password_hash == "password_hash_123"

    def test_get_user_not_found(self, auth_repository):
        """Test getting user when no user exists."""
        # Act
        result = auth_repository.get_user()

        # Assert
        assert result is None

    def test_get_user_by_id_found(self, auth_repository, sample_user_model):
        """Test getting user by ID when user exists."""
        # Act
        result = auth_repository.get_user_by_id(sample_user_model.id)

        # Assert
        assert result is not None
        assert result.id == sample_user_model.id
        assert result.password_hash == "password_hash_123"

    def test_get_user_by_id_not_found(self, auth_repository):
        """Test getting user by ID when user doesn't exist."""
        # Act
        result = auth_repository.get_user_by_id(999)

        # Assert
        assert result is None

    def test_save_user(self, auth_repository, db_session):
        """Test saving a new user."""
        # Act
        auth_repository.save_user("new_password_hash")

        # Assert
        saved_user = db_session.query(UserModel).first()
        assert saved_user is not None
        assert saved_user.password_hash == "new_password_hash"
        assert saved_user.id is not None

    def test_save_user_multiple_calls(self, auth_repository, db_session):
        """Test that multiple save_user calls create multiple users."""
        # Act
        auth_repository.save_user("password1")
        auth_repository.save_user("password2")

        # Assert
        users = db_session.query(UserModel).all()
        assert len(users) == 2
        passwords = [user.password_hash for user in users]
        assert "password1" in passwords
        assert "password2" in passwords
