from presentation_api import RegistrationController
from application_service import UserRegistrationService
from infrastructure_adapters import InMemoryUserRepository, EmailNotificationGateway


def create_controller() -> RegistrationController:
    """Composition-root factory function wiring concrete infrastructure
    adapters into the application service and presentation controller.

    This module holds only factory functions, no behavioural classes.
    """
    repository = InMemoryUserRepository()
    gateway = EmailNotificationGateway()
    service = UserRegistrationService(repository, gateway)
    return RegistrationController(service)


if __name__ == "__main__":
    controller = create_controller()
    result = controller.handle_register(
        {"email": "user@example.com", "password": "secret123"}
    )
    print(result)