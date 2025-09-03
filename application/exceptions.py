class ApplicationException(Exception):
    """Base class for application-level exceptions."""

    pass


class UserAlreadyExistsError(ApplicationException):
    """Raised when trying to create a user that already exists."""

    pass


class UserNotSetUpError(ApplicationException):
    """Raised when trying to log in a user that has not been set up."""

    pass


class InvalidCredentialsError(ApplicationException):
    """Raised when login credentials are invalid."""

    pass
