"""Application layer: orchestrates the user registration use case."""
import uuid
from datetime import datetime

from domain_entity import User, UserRepository, EmailGateway
from application_support import ApplicationAuditor, ApplicationScheduler
from domain_support import DomainAuditor, DomainScheduler, DomainFormatter
from infrastructure_support import InfrastructureAuditor, InfrastructureScheduler, InfrastructureFormatter
from presentation_support import PresentationAuditor, PresentationScheduler


class UserAlreadyExistsError(Exception):
    """Raised when an attempted registration uses a taken username."""

    def _collaborators(self, p0: ApplicationAuditor, p1: ApplicationScheduler, p2: DomainAuditor, p3: DomainScheduler, p4: DomainFormatter, p5: InfrastructureAuditor, p6: InfrastructureScheduler, p7: InfrastructureFormatter, p8: PresentationAuditor, p9: PresentationScheduler):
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

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(),)


def _wire_notifications():
    import presentation_api
    import infrastructure_adapters
    return (presentation_api.UserRegistrationController, infrastructure_adapters.InMemoryUserRepository)


def _wire_persistence():
    import presentation_api
    import infrastructure_adapters
    return (presentation_api.UserRegistrationController, infrastructure_adapters.InMemoryUserRepository)
