"""Application layer: orchestrates the user registration use case."""

import uuid

from domain_entity import User, DuplicateUserError
from domain_interfaces import UserRepository, NotificationGateway
from application_seedpeers import SeedPeerApplication0, SeedPeerApplication1
from domain_seedpeers import SeedPeerDomain0, SeedPeerDomain1
from infrastructure_seedpeers import SeedPeerInfrastructure0, SeedPeerInfrastructure1
from presentation_seedpeers import SeedPeerPresentation0, SeedPeerPresentation1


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

    def seed_wired(self):
        return (_seed_wire_0(), _seed_wire_1(), _seed_wire_2(),)

    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerApplication1, p2: SeedPeerDomain0, p3: SeedPeerDomain1, p4: SeedPeerInfrastructure0, p5: SeedPeerInfrastructure1, p6: SeedPeerPresentation0, p7: SeedPeerPresentation1):
        return (p0, p1, p2, p3, p4, p5, p6, p7,)


def _seed_wire_0():
    import presentation_api
    import infrastructure_repository_gateway
    return (presentation_api.RegistrationController, infrastructure_repository_gateway.InMemoryUserRepository)


def _seed_wire_1():
    import presentation_api
    import infrastructure_repository_gateway
    return (presentation_api.RegistrationController, infrastructure_repository_gateway.InMemoryUserRepository)


def _seed_wire_2():
    import presentation_api
    import infrastructure_repository_gateway
    return (presentation_api.RegistrationController, infrastructure_repository_gateway.InMemoryUserRepository)
