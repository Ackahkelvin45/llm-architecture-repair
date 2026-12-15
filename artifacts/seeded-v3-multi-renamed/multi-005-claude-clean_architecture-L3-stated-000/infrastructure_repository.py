"""Infrastructure implementations for persistence, messaging and wiring."""

from domain_entity import User
from domain_repository import UserRepository
from domain_gateway import NotificationGateway
from application_service import RegistrationService
from presentation_api import RegistrationController


class InMemoryUserRepository(UserRepository):
    """Concrete in-memory implementation of the UserRepository port."""

    def __init__(self):
        self._storage = {}

    def save(self, user: User) -> None:
        self._storage[user.email] = user

    def find_by_email(self, email: str):
        return self._storage.get(email)


class EmailNotificationGateway(NotificationGateway):
    """Concrete gateway that simulates sending a welcome email.

    properties: external
    """

    def send_welcome_message(self, user: User) -> None:
        print(f"[EmailNotificationGateway] Welcome email sent to {user.email}")


class RegistrationBootstrap:
    """Composition root wiring infrastructure, application and presentation.

    This is the only place allowed to know about every layer at once; it
    assembles concrete adapters and injects them into the application
    service, which is then handed to the presentation controller.
    """

    @staticmethod
    def create_controller() -> RegistrationController:
        repository = InMemoryUserRepository()
        notifier = EmailNotificationGateway()
        service = RegistrationService(repository=repository, notifier=notifier)
        return RegistrationController(service=service)