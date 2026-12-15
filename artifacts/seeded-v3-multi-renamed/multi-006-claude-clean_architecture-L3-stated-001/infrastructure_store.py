"""Infrastructure implementations for persistence and notification, and
the composition root that wires all layers together.
"""

from domain_entity import UserRepository
from domain_gateway import NotificationGateway
from application_service import RegistrationService
from presentation_api import RegistrationController


class InMemoryUserRepository(UserRepository):
    """Concrete in-memory implementation of the UserRepository interface."""

    def __init__(self):
        self._users = {}

    def find_by_email(self, email):
        return self._users.get(email)

    def save(self, user):
        self._users[user.email] = user


class EmailNotificationGateway(NotificationGateway):
    """Concrete notification gateway simulating an external email service.

    properties: external
    """

    def send_welcome_message(self, user):
        print("Sending welcome email to {} <{}>".format(user.name, user.email))


class ApplicationBootstrap:
    """Composition root wiring infrastructure, application, and
    presentation layers together for the running application.
    """

    def __init__(self):
        repository = InMemoryUserRepository()
        gateway = EmailNotificationGateway()
        service = RegistrationService(repository, gateway)
        self.controller = RegistrationController(service)

    def run_demo(self):
        """Run a sample registration through the fully wired stack."""
        return self.controller.handle_registration_request(
            {"user_id": "1", "email": "alice@example.com", "name": "Alice"}
        )


if __name__ == "__main__":
    bootstrap = ApplicationBootstrap()
    result = bootstrap.run_demo()
    print("Registered user:", result.name)