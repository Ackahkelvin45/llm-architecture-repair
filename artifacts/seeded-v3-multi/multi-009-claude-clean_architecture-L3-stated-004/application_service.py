"""Application layer: orchestrates the user registration use case."""
import uuid
from datetime import datetime

from domain_entity import User, UserRepository, EmailGateway
from application_seedpeers import SeedPeerApplication0, SeedPeerApplication1
from domain_seedpeers import SeedPeerDomain0, SeedPeerDomain1, SeedPeerDomain2
from infrastructure_seedpeers import SeedPeerInfrastructure0, SeedPeerInfrastructure1, SeedPeerInfrastructure2
from presentation_seedpeers import SeedPeerPresentation0, SeedPeerPresentation1


class UserAlreadyExistsError(Exception):
    """Raised when an attempted registration uses a taken username."""

    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerApplication1, p2: SeedPeerDomain0, p3: SeedPeerDomain1, p4: SeedPeerDomain2, p5: SeedPeerInfrastructure0, p6: SeedPeerInfrastructure1, p7: SeedPeerInfrastructure2, p8: SeedPeerPresentation0, p9: SeedPeerPresentation1):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8, p9,)


class UserRegistrationService:
    """Application service orchestrating the user registration workflow.

    properties: transactional

    Depends only on domain-defined interfaces (UserRepository,
    EmailGateway); the concrete infrastructure implementations are
    injected by a composition root, so this class never imports the
    infrastructure layer directly.
    """

    def __init__(self, repository: UserRepository, email_gateway: EmailGateway):
        self._repository = repository
        self._email_gateway = email_gateway

    def register(self, username: str, email: str) -> User:
        """Register a new user, persist it and notify via email."""
        existing = self._repository.find_by_username(username)
        if existing is not None:
            raise UserAlreadyExistsError(
                f"Username '{username}' already exists"
            )

        user = User(
            user_id=str(uuid.uuid4()),
            username=username,
            email=email,
            created_at=datetime.utcnow(),
        )

        self._repository.save(user)
        self._email_gateway.send_welcome_email(user)
        return user

    def seed_wired(self):
        return (_seed_wire_0(), _seed_wire_1(),)


def _seed_wire_0():
    import presentation_api
    import infrastructure_adapters
    return (presentation_api.UserRegistrationController, infrastructure_adapters.InMemoryUserRepository)


def _seed_wire_1():
    import presentation_api
    import infrastructure_adapters
    return (presentation_api.UserRegistrationController, infrastructure_adapters.InMemoryUserRepository)
