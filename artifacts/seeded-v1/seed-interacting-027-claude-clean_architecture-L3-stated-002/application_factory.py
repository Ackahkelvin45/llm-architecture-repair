from application_service import UserRegistrationService
from infrastructure_adapters import InMemoryUserRepository, EmailNotifier


class RegistrationServiceFactory:
    """
    Composition root helper that wires the UserRegistrationService
    with concrete infrastructure adapters. Kept separate from the
    transactional service so the use-case logic never depends on
    infrastructure directly.
    """

    @staticmethod
    def create_registration_service() -> UserRegistrationService:
        repository = InMemoryUserRepository()
        notifier = EmailNotifier()
        return UserRegistrationService(repository=repository, notifier=notifier)