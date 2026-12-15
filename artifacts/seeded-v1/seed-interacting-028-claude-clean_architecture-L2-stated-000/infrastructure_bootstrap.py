"""Infrastructure composition root: wires concrete adapters into the
application and presentation layers and runs a small demo."""

from infrastructure_repository_gateway import (
    InMemoryUserRepository,
    EmailNotificationGateway,
)
from application_service import UserRegistrationService
from presentation_api import RegistrationController


class ApplicationBootstrapper:
    """Assembles the concrete object graph for the running application.

    properties: composition_root
    """

    def build_controller(self) -> RegistrationController:
        repository = InMemoryUserRepository()
        gateway = EmailNotificationGateway()
        service = UserRegistrationService(repository=repository, gateway=gateway)
        return RegistrationController(registration_service=service)


def main():
    bootstrapper = ApplicationBootstrapper()
    controller = bootstrapper.build_controller()

    response = controller.handle_register_request(
        {"email": "alice@example.com", "display_name": "Alice"}
    )
    print("First registration response:", response)

    duplicate_response = controller.handle_register_request(
        {"email": "alice@example.com", "display_name": "Alice Again"}
    )
    print("Duplicate registration response:", duplicate_response)


if __name__ == "__main__":
    main()