from unittest.mock import create_autospec

import pytest

from application.exceptions import (
    InvalidCredentialsError,
    UserAlreadyExistsError,
    UserNotSetUpError,
)
from application.repositories.auth_repository import AuthRepository
from application.security.password_manager_interface import PasswordManagerInterface
from application.security.token_manager_interface import TokenManagerInterface
from application.services.auth_service import AuthService
from domain.user import User


@pytest.fixture
def mock_auth_repo():
    return create_autospec(AuthRepository)


@pytest.fixture
def mock_password_manager():
    return create_autospec(PasswordManagerInterface)


@pytest.fixture
def mock_token_manager():
    return create_autospec(TokenManagerInterface)


@pytest.fixture
def auth_service(mock_auth_repo, mock_password_manager, mock_token_manager):
    return AuthService(
        auth_repo=mock_auth_repo,
        password_manager=mock_password_manager,
        token_manager=mock_token_manager,
    )


# Test cases for setup_user


def test_setup_user_success(auth_service, mock_auth_repo, mock_password_manager):
    """Test successful user setup when no user exists."""
    # Arrange
    mock_auth_repo.get_user.return_value = None
    mock_password_manager.get_password_hash.return_value = "hashed_password"
    password = "strongpassword"

    # Act
    auth_service.setup_user(password)

    # Assert
    mock_auth_repo.get_user.assert_called_once()
    mock_password_manager.get_password_hash.assert_called_once_with(password)
    mock_auth_repo.save_user.assert_called_once_with("hashed_password")


def test_setup_user_already_exists(auth_service, mock_auth_repo):
    """Test that setting up a user fails if one already exists."""
    # Arrange
    mock_auth_repo.get_user.return_value = User(id=1, password_hash="existing_hash")

    # Act & Assert
    with pytest.raises(UserAlreadyExistsError, match="User already exists"):
        auth_service.setup_user("any_password")
    mock_auth_repo.save_user.assert_not_called()


# Test cases for login


def test_login_success(
    auth_service, mock_auth_repo, mock_password_manager, mock_token_manager
):
    """Test successful login with correct credentials."""
    # Arrange
    password = "correct_password"
    hashed_password = "hashed_password"
    user = User(id=1, password_hash=hashed_password)
    mock_auth_repo.get_user.return_value = user
    mock_password_manager.verify_password.return_value = True
    mock_token_manager.create_token.return_value = "test_token"

    # Act
    token = auth_service.login(password)

    # Assert
    assert token == "test_token"
    mock_password_manager.verify_password.assert_called_once_with(
        password, user.password_hash
    )
    mock_token_manager.create_token.assert_called_once_with({"sub": str(user.id)})


def test_login_no_user(auth_service, mock_auth_repo):
    """Test login failure when no user is set up."""
    # Arrange
    mock_auth_repo.get_user.return_value = None

    # Act & Assert
    with pytest.raises(UserNotSetUpError, match="User not set up"):
        auth_service.login("any_password")


def test_login_wrong_password(
    auth_service, mock_auth_repo, mock_password_manager, mock_token_manager
):
    """Test login failure with an incorrect password."""
    # Arrange
    password = "wrong_password"
    hashed_password = "hashed_password"
    user = User(id=1, password_hash=hashed_password)
    mock_auth_repo.get_user.return_value = user
    mock_password_manager.verify_password.return_value = False

    # Act & Assert
    with pytest.raises(InvalidCredentialsError, match="Invalid credentials"):
        auth_service.login(password)
    mock_token_manager.create_token.assert_not_called()
