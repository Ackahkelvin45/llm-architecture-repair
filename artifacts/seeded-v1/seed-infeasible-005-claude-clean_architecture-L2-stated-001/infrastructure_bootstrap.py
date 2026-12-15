"""Infrastructure composition root: wires concrete adapters, the application
service, and the presentation controller together.

Wiring lives here (rather than in the presentation layer) so that the
presentation module never has to import infrastructure directly.
"""

from application_service import UserRegistrationService
from infrastructure_persistence import InMemoryUserRepository, EmailNotificationGateway
from presentation_api import UserRegistrationController


class ApplicationBootstrapper:
    """Assembles the full dependency graph for the registration feature.

    properties: composition_root
    """

    @staticmethod
    def build_controller() -> UserRegistrationController:
        repository = InMemoryUserRepository()
        notifier = EmailNotificationGateway()
        service = UserRegistrationService(repository, notifier)
        return UserRegistrationController(service)


if __name__ == "__main__":
    controller = ApplicationBootstrapper.build_controller()
    response = controller.handle_register(
        {"email": "alice@example.com", "username": "alice"}
    )
    print(response)

    duplicate_response = controller.handle_register(
        {"email": "alice@example.com", "username": "alice2"}
    )
    print(duplicate_response)