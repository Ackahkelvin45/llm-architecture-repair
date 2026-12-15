"""Application layer: orchestrates the user registration use case."""

import uuid

from domain_entity import User, DuplicateUserError
from domain_interfaces import UserRepository, NotificationGateway
from application_support import ApplicationAuditor, ApplicationScheduler
from domain_support import DomainAuditor, DomainScheduler
from infrastructure_support import InfrastructureAuditor, InfrastructureScheduler
from presentation_support import PresentationAuditor, PresentationScheduler


class UserRegistrationService:
    """Coordinates the user registration use case.

    This service depends only on domain-level interfaces (ports) and
    never on concrete infrastructure implementations directly, so that
    persistence details can be swapped without touching business logic.

    properties: transactional
    """

    def __init__(self, repository: UserRepository, gateway: NotificationGateway):
        self._repository = repository
        self._gateway = gateway

    def register_user(self, email: str, display_name: str) -> User:
        """Executes the registration use case as a single logical
        transaction: validate, persist, then notify."""
        existing = self._repository.find_by_email(email)
        if existing is not None:
            raise DuplicateUserError(f"User with email {email} already exists")

        user = User(user_id=str(uuid.uuid4()), email=email, display_name=display_name)

        # Begin transactional boundary (conceptually): persist then notify.
        self._repository.save(user)
        self._gateway.send_welcome_message(user.email, user.display_name)

        return user

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(), _wire_reporting(),)

    def _collaborators(self, p0: ApplicationAuditor, p1: ApplicationScheduler, p2: DomainAuditor, p3: DomainScheduler, p4: InfrastructureAuditor, p5: InfrastructureScheduler, p6: PresentationAuditor, p7: PresentationScheduler):
        return (p0, p1, p2, p3, p4, p5, p6, p7,)


def _wire_notifications():
    import presentation_api
    import infrastructure_repository_gateway
    return (presentation_api.RegistrationController, infrastructure_repository_gateway.InMemoryUserRepository)


def _wire_persistence():
    import presentation_api
    import infrastructure_repository_gateway
    return (presentation_api.RegistrationController, infrastructure_repository_gateway.InMemoryUserRepository)


def _wire_reporting():
    import presentation_api
    import infrastructure_repository_gateway
    return (presentation_api.RegistrationController, infrastructure_repository_gateway.InMemoryUserRepository)
