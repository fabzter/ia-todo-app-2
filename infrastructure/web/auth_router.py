import logging

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.orm import Session

from application.exceptions import (
    InvalidCredentialsError,
    UserAlreadyExistsError,
    UserNotSetUpError,
)
from application.services.auth_service import AuthService
from domain.user import User
from infrastructure.persistence.database import get_db
from infrastructure.persistence.sqlite_auth_repository import SqliteAuthRepository
from infrastructure.security.ip_lockout import ip_lockout_manager
from infrastructure.security.password_manager import PasswordManager
from infrastructure.security.token_manager import TokenManager
from infrastructure.web.models import (
    AuthStatusResponse,
    Token,
    UserLoginRequest,
    UserSetupRequest,
)

router = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

# Singleton instances
_password_manager = PasswordManager()
_token_manager = TokenManager()


def get_auth_service(session: Session) -> AuthService:
    """Create auth service with dependencies."""
    auth_repository = SqliteAuthRepository(session)
    return AuthService(
        auth_repo=auth_repository,
        password_manager=_password_manager,
        token_manager=_token_manager,
    )


def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: Session = Depends(get_db),
) -> User:
    service = get_auth_service(session)
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = service.token_manager.decode_token(token)
        user_id_str: str = payload.get("sub")
        if user_id_str is None:
            raise credentials_exception
        user_id = int(user_id_str)
    except (JWTError, ValueError):
        raise credentials_exception

    user = service.get_user_by_id(user_id)
    if user is None:
        raise credentials_exception

    return user


@router.get("/status", response_model=AuthStatusResponse)
def get_auth_status(session: Session = Depends(get_db)):
    service = get_auth_service(session)
    return {"user_exists": service.user_exists()}


@router.post("/setup", status_code=status.HTTP_201_CREATED)
def setup_user(request: UserSetupRequest, session: Session = Depends(get_db)):
    try:
        service = get_auth_service(session)
        service.setup_user(request.password)
        return {"message": "User setup successful."}
    except UserAlreadyExistsError as e:
        logging.error(f"User already exists error: {e}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logging.error(f"Unexpected error in setup_user: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error during user setup",
        )


@router.post("/login", response_model=Token)
def login_for_access_token(
    request_data: UserLoginRequest, request: Request, session: Session = Depends(get_db)
):
    # Get client IP address
    client_ip = request.client.host if request.client else "127.0.0.1"

    # Check IP lockout
    if ip_lockout_manager.is_locked_out(client_ip):
        remaining_time = ip_lockout_manager.get_remaining_lockout_time(client_ip)
        minutes_remaining = (
            int(remaining_time.total_seconds() / 60) if remaining_time else 0
        )
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Too many failed login attempts. Try again in {minutes_remaining} minutes.",
        )

    service = get_auth_service(session)
    try:
        access_token = service.login(request_data.password, client_ip)
        # Record successful login
        ip_lockout_manager.record_successful_attempt(client_ip)
        return {"access_token": access_token, "token_type": "bearer"}
    except (UserNotSetUpError, InvalidCredentialsError) as e:
        # Record failed login attempt
        ip_lockout_manager.record_failed_attempt(client_ip)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )
