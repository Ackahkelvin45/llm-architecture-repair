"""Application layer: use case orchestrating user registration."""

from dataclasses import dataclass

from domain_entity import User, DomainError
from domain_ports import UserRepository, PasswordHasher


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register an email that is already taken."""


@dataclass
class RegisterUserRequest:
    """Input data required to register a new user."""

    email: str
    password: str


@dataclass
class RegisterUserResponse:
    """Output data returned after a successful registration."""

    user_id: str
    email: str


class UserRegistrationService:
    """Application service holding the business logic for user registration.

    Coordinates domain entities and repository/hasher ports to fulfil
    the user registration use case, independent of any delivery
    mechanism or storage technology.
    """

    def __init__(self, repository: UserRepository, hasher: PasswordHasher):
        self._repository = repository
        self._hasher = hasher

    def register(self, request: RegisterUserRequest) -> RegisterUserResponse:
        """Register a new user, enforcing business rules.

        Raises:
            UserAlreadyExistsError: if the email is already registered.
            DomainError: if the entity invariants are violated.
        """
        if self._repository.exists_by_email(request.email):
            raise UserAlreadyExistsError(
                f"A user with email {request.email!r} already exists"
            )

        hashed_password = self._hasher.hash(request.password)

        try:
            user = User(email=request.email, hashed_password=hashed_password)
        except DomainError:
            raise

        self._repository.add(user)

        return RegisterUserResponse(user_id=user.user_id, email=user.email)