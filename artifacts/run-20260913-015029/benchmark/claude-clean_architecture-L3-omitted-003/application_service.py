"""Application layer: orchestrates use cases by coordinating domain
entities and infrastructure ports. Contains the core business logic
for the "register user" use case.
"""

from dataclasses import dataclass

from domain_entity import Email, Password, User, InvalidEmailError, WeakPasswordError
from domain_repository import UserRepository
from infrastructure_repository import SimplePasswordHasher


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register an email that is already taken."""


@dataclass
class RegisterUserRequest:
    """DTO carrying raw input data from the presentation layer."""

    email: str
    password: str


@dataclass
class RegisterUserResponse:
    """DTO carrying the result of a registration attempt."""

    user_id: str
    email: str


class UserRegistrationService:
    """Application service implementing the user-registration use case.

    Coordinates domain validation, uniqueness checks via the repository
    port, and password hashing via infrastructure, without knowing the
    concrete infrastructure details.
    """

    def __init__(self, user_repository: UserRepository, password_hasher=None):
        self._repository = user_repository
        self._hasher = password_hasher or SimplePasswordHasher()

    def register(self, request: RegisterUserRequest) -> RegisterUserResponse:
        """Execute the registration use case.

        Raises domain/application exceptions on invalid input or
        duplicate accounts; otherwise returns a response DTO.
        """
        email = Email(request.email)
        password = Password(request.password)

        if self._repository.get_by_email(email.value) is not None:
            raise UserAlreadyExistsError(f"Email '{email.value}' is already registered")

        password_hash = self._hasher.hash(password.value)
        user = User(email=email, password_hash=password_hash)

        self._repository.save(user)

        return RegisterUserResponse(user_id=user.user_id, email=user.email.value)