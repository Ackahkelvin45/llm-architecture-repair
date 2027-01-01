"""Application layer: use cases / business logic orchestration.

Defines the port (interface) that infrastructure must implement, plus the
RegistrationService which contains the actual business logic for the
"register a new user" use case. Depends only on the domain layer.
"""

from abc import ABC, abstractmethod

from domain_entity import User, PasswordHasher, EmailAlreadyRegisteredError, InvalidUserDataError


class UserRepositoryInterface(ABC):
    """Port describing persistence operations needed by the use case.

    Infrastructure-layer classes must implement this interface. The
    application layer never depends on concrete storage technology.
    """

    @abstractmethod
    def find_by_email(self, email: str):
        """Return a User with the given email, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def save(self, user: User) -> None:
        """Persist the given user."""
        raise NotImplementedError


class RegistrationRequest:
    """Data Transfer Object carrying raw input for the registration use case."""

    def __init__(self, username: str, email: str, password: str):
        self.username = username
        self.email = email
        self.password = password


class RegistrationResult:
    """Data Transfer Object carrying the outcome of a registration attempt."""

    def __init__(self, success: bool, user_data: dict = None, error: str = None):
        self.success = success
        self.user_data = user_data
        self.error = error


class RegistrationService:
    """Core business logic for registering new users.

    Coordinates domain objects and the repository port to fulfil the
    'register user' use case, enforcing application-level rules such as
    uniqueness of email addresses.
    """

    def __init__(self, user_repository: UserRepositoryInterface):
        self._user_repository = user_repository

    def register(self, request: RegistrationRequest) -> RegistrationResult:
        """Execute the user registration use case.

        Validates uniqueness, hashes the password via the domain service,
        builds the User entity, persists it and returns a result DTO.
        """
        try:
            existing = self._user_repository.find_by_email(request.email)
            if existing is not None:
                raise EmailAlreadyRegisteredError(
                    f"Email '{request.email}' is already registered."
                )

            password_hash = PasswordHasher.hash_password(request.password)
            user = User(
                username=request.username,
                email=request.email,
                password_hash=password_hash,
            )
            self._user_repository.save(user)
            return RegistrationResult(success=True, user_data=user.to_public_dict())

        except (InvalidUserDataError, EmailAlreadyRegisteredError) as exc:
            return RegistrationResult(success=False, error=str(exc))