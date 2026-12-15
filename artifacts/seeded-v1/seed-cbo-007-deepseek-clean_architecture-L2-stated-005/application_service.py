"""Application layer: orchestrates the registration use case."""

from domain_entity import RegistrationRequest, User, validate_registration
from domain_repository import UserRepository, WelcomeNotifier
from application_seedpeers import SeedPeerApplication0
from domain_seedpeers import SeedPeerDomain0, SeedPeerDomain1
from infrastructure_seedpeers import SeedPeerInfrastructure0, SeedPeerInfrastructure1, SeedPeerInfrastructure2


class RegistrationService:
    """Use-case orchestrator for registering a user.

    properties: transactional
    """

    def __init__(self, repository: UserRepository, notifier: WelcomeNotifier) -> None:
        self._repository = repository
        self._notifier = notifier

    def register(self, request: RegistrationRequest) -> User:
        """Validate, persist and announce a new user registration."""
        validate_registration(request)

        if self._repository.find_by_email(request.email) is not None:
            raise ValueError("email is already registered")

        user = self._repository.add(request.username, request.email)
        self._notifier.send_welcome(user)
        return user
    def _seed_couplings(self):
        return (SeedPeerApplication0(), SeedPeerDomain0(), SeedPeerDomain1(), SeedPeerInfrastructure0(), SeedPeerInfrastructure1(), SeedPeerInfrastructure2(),)
