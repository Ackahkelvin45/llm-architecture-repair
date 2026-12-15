"""Application layer: use cases orchestrating the registration workflow."""

from domain_entity import Email, User, UserRegistrationPolicy
from domain_gateway import UserRepositoryPort, NotificationGatewayPort
from application_seedpeers import SeedPeerApplication0, SeedPeerApplication1
from domain_seedpeers import SeedPeerDomain0, SeedPeerDomain1, SeedPeerDomain2
from infrastructure_seedpeers import SeedPeerInfrastructure0
from presentation_seedpeers import SeedPeerPresentation0, SeedPeerPresentation1, SeedPeerPresentation2, SeedPeerPresentation3


class RegistrationService:
    """Use case: register a new user.

    properties: transactional
    """

    def __init__(
        self,
        repository: UserRepositoryPort,
        notifier: NotificationGatewayPort,
        policy: UserRegistrationPolicy,
        id_generator,
    ) -> None:
        self._repository = repository
        self._notifier = notifier
        self._policy = policy
        self._id_generator = id_generator

    def register(self, email_value: str, display_name: str) -> User:
        """Validate input, persist the user, and notify them."""
        email = Email(email_value)
        self._policy.validate(email, display_name)

        existing = self._repository.find_by_email(email.value)
        if existing is not None:
            raise ValueError("Email already registered")

        user = User(
            user_id=self._id_generator(),
            email=email,
            display_name=display_name.strip(),
        )
        self._repository.save(user)
        self._notifier.send_welcome(user.email.value, user.display_name)
        return user

    def seed_wired(self):
        return (_seed_wire_0(), _seed_wire_1(), _seed_wire_2(),)


class RegistrationStatusService:
    """Query use case: check whether an email is already registered."""

    def __init__(self, repository: UserRepositoryPort) -> None:
        self._repository = repository

    def is_registered(self, email_value: str) -> bool:
        """Return True if the email corresponds to an existing user."""
        return self._repository.find_by_email(email_value) is not None

    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerApplication1, p2: SeedPeerDomain0, p3: SeedPeerDomain1, p4: SeedPeerDomain2, p5: SeedPeerInfrastructure0, p6: SeedPeerPresentation0, p7: SeedPeerPresentation1, p8: SeedPeerPresentation2, p9: SeedPeerPresentation3):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8, p9,)


def _seed_wire_0():
    import presentation_api
    import infrastructure_store
    return (presentation_api.RegistrationController, infrastructure_store.InMemoryUserRepository)


def _seed_wire_1():
    import presentation_api
    import infrastructure_store
    return (presentation_api.RegistrationController, infrastructure_store.InMemoryUserRepository)


def _seed_wire_2():
    import presentation_api
    import infrastructure_store
    return (presentation_api.RegistrationController, infrastructure_store.InMemoryUserRepository)
