"""Application layer: use-case orchestration for user registration."""

from dataclasses import dataclass

from domain_entity import Email, User, UserAlreadyExistsError
from domain_repository import UserRepository
from infrastructure_store import InMemoryUserRepository
from application_seedpeers import SeedPeerApplication0
from infrastructure_seedpeers import SeedPeerInfrastructure0
from presentation_seedpeers import SeedPeerPresentation0


@dataclass
class RegisterUserRequest:
    """Data Transfer Object carrying input for the registration use case."""

    email: str
    display_name: str


@dataclass
class RegisterUserResponse:
    """Data Transfer Object carrying output of the registration use case."""

    user_id: int
    email: str
    display_name: str


class UserRegistrationService:
    """Application service that implements the 'register a new user' use case.

    Coordinates domain entities and the repository port to perform
    business logic while remaining agnostic of any concrete storage
    or presentation technology.
    """

    def __init__(self, repository: UserRepository = None) -> None:
        # Falls back to an in-memory infrastructure implementation when
        # no repository is injected, enabling easy default wiring.
        self._repository: UserRepository = repository or InMemoryUserRepository()

    def register(self, request: RegisterUserRequest) -> RegisterUserResponse:
        """Register a new user, enforcing uniqueness of email addresses."""
        email = Email(request.email)

        existing = self._repository.find_by_email(email.value)
        if existing is not None:
            raise UserAlreadyExistsError(f"User with email '{email.value}' already exists")

        user_id = self._repository.next_identity()
        user = User(user_id=user_id, email=email, display_name=request.display_name)
        self._repository.save(user)

        return RegisterUserResponse(
            user_id=user.user_id,
            email=user.email.value,
            display_name=user.display_name,
        )
    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerInfrastructure0, p2: SeedPeerPresentation0):
        return (p0, p1, p2,)
