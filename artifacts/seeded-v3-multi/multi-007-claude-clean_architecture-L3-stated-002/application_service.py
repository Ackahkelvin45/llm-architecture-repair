from domain_entity import User
from domain_interfaces import UserRepository, NotificationGateway, UserAlreadyExistsError
from application_seedpeers import SeedPeerApplication0, SeedPeerApplication1, SeedPeerApplication2
from domain_seedpeers import SeedPeerDomain0
from infrastructure_seedpeers import SeedPeerInfrastructure0
from presentation_seedpeers import SeedPeerPresentation0, SeedPeerPresentation1, SeedPeerPresentation2


class UserRegistrationService:
    """
    Coordinates the user registration use case: validates input,
    persists the new user and triggers a welcome notification as a
    single logical unit of work.

    properties: transactional
    """

    def __init__(self, repository: UserRepository, notifier: NotificationGateway):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, email: str, name: str) -> User:
        existing = self._safe_find(email)
        if existing is not None:
            raise UserAlreadyExistsError(f"User with email {email} already exists")

        user = User.create(email=email, name=name)
        self._repository.save(user)
        self._notifier.send_welcome_email(user)
        return user

    def _safe_find(self, email: str):
        try:
            return self._repository.find_by_email(email)
        except KeyError:
            return None

    def seed_wired(self):
        return (_seed_wire_0(), _seed_wire_1(),)

    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerApplication1, p2: SeedPeerApplication2, p3: SeedPeerDomain0, p4: SeedPeerInfrastructure0, p5: SeedPeerPresentation0, p6: SeedPeerPresentation1, p7: SeedPeerPresentation2):
        return (p0, p1, p2, p3, p4, p5, p6, p7,)


def _seed_wire_0():
    import presentation_api
    import infrastructure_adapters
    return (presentation_api.RegistrationController, infrastructure_adapters.EmailNotifier)


def _seed_wire_1():
    import presentation_api
    import infrastructure_adapters
    return (presentation_api.RegistrationController, infrastructure_adapters.EmailNotifier)
