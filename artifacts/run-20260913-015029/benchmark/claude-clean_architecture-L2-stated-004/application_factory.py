"""Application layer composition root that wires concrete infrastructure
implementations behind domain-defined interfaces for use by presentation."""

from application_service import UserRegistrationService
from infrastructure_persistence import InMemoryUserRepository
from infrastructure_notification import EmailNotificationGateway


class ServiceFactory:
    """
    Builds fully-wired application services by binding domain interfaces
    to concrete infrastructure adapters. This factory is the only
    application-layer element permitted to reference infrastructure
    directly; the transactional UserRegistrationService itself only
    depends on domain interfaces.
    """

    _repository = InMemoryUserRepository()
    _gateway = EmailNotificationGateway()

    @classmethod
    def create_registration_service(cls) -> UserRegistrationService:
        return UserRegistrationService(repository=cls._repository, gateway=cls._gateway)