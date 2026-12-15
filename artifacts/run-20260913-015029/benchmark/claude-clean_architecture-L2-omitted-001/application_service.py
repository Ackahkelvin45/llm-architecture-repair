"""Application layer: use cases orchestrating domain logic.

This layer coordinates domain entities and repository ports to
implement application-specific business rules. It depends only on
the domain layer (entities + repository interfaces), never on
infrastructure or presentation details.
"""

from dataclasses import dataclass

from domain_entity import User, DomainError
from domain_repository import UserRepository


class ApplicationError(Exception):
    """Raised when a use case cannot be completed due to business rules."""
    pass


@dataclass
class RegisterUserRequest:
    """Input DTO for the user registration use case."""
    username: str
    email: str


@dataclass
class RegisterUserResponse:
    """Output DTO returned after successful user registration."""
    user_id: str
    username: str
    email: str


class UserRegistrationService:
    """Holds the business logic for registering new users.

    This service depends on the UserRepository abstraction (a port),
    allowing any concrete storage mechanism to be substituted without
    changing this class.
    """

    def __init__(self, user_repository: UserRepository):
        self._repository = user_repository

    def register_user(self, request: RegisterUserRequest) -> RegisterUserResponse:
        """Register a new user, ensuring email uniqueness.

        Raises ApplicationError if the email is already taken or the
        domain entity cannot be constructed.
        """
        existing = self._repository.get_by_email(request.email)
        if existing is not None:
            raise ApplicationError(
                f"A user with email '{request.email}' already exists."
            )

        new_id = self._repository.next_id()
        try:
            user = User(user_id=new_id, username=request.username, email=request.email)
        except DomainError as exc:
            raise ApplicationError(str(exc)) from exc

        self._repository.save(user)

        return RegisterUserResponse(
            user_id=user.user_id,
            username=user.username,
            email=user.email,
        )