from typing import Optional

from application.exceptions import (
    InvalidCredentialsError,
    UserAlreadyExistsError,
    UserNotSetUpError,
)
from application.repositories.auth_repository import AuthRepository
from application.security.password_manager_interface import PasswordManagerInterface
from application.security.token_manager_interface import TokenManagerInterface
from domain.user import User
from infrastructure.security.ip_lockout import ip_lockout_manager


class AuthService:
    def __init__(
        self,
        auth_repo: AuthRepository,
        password_manager: PasswordManagerInterface,
        token_manager: TokenManagerInterface,
    ):
        self.auth_repo = auth_repo
        self.password_manager = password_manager
        self.token_manager = token_manager

    def get_user(self) -> Optional[User]:
        return self.auth_repo.get_user()

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        return self.auth_repo.get_user_by_id(user_id)

    def user_exists(self) -> bool:
        return self.auth_repo.get_user() is not None

    def setup_user(self, password: str) -> None:
        if self.auth_repo.get_user() is not None:
            raise UserAlreadyExistsError("User already exists")

        hashed_password = self.password_manager.get_password_hash(password)
        self.auth_repo.save_user(hashed_password)

    def login(self, password: str, ip_address: str = "127.0.0.1") -> str:
        """Login with password and return JWT token."""
        # Check if IP is locked out
        if ip_lockout_manager.is_locked_out(ip_address):
            remaining_time = ip_lockout_manager.get_remaining_lockout_time(ip_address)
            minutes = int(remaining_time.total_seconds() / 60) if remaining_time else 0
            raise InvalidCredentialsError(
                f"Too many failed attempts. Try again in {minutes} minutes."
            )

        user = self.auth_repo.get_user()
        if user is None:
            ip_lockout_manager.record_failed_attempt(ip_address)
            raise UserNotSetUpError("User not set up")

        if not self.password_manager.verify_password(password, user.password_hash):
            ip_lockout_manager.record_failed_attempt(ip_address)
            raise InvalidCredentialsError("Invalid credentials")

        # Successful login - clear any lockout
        ip_lockout_manager.record_successful_attempt(ip_address)
        return self.token_manager.create_token({"sub": str(user.id)})
