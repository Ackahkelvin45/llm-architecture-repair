"""Composition root wiring infrastructure adapters, the application
service and the presentation controller together. Holds only factory
functions, no business behaviour of its own."""

from infrastructure_adapters import InMemoryUserRepository, ConsoleEmailNotificationGateway
from application_service import UserRegistrationService
from presentation_api import RegistrationController


def create_registration_controller():
    """Factory assembling the registration feature's object graph."""
    repository = InMemoryUserRepository()
    gateway = ConsoleEmailNotificationGateway()
    service = UserRegistrationService(repository, gateway)
    return RegistrationController(service)


def main():
    controller = create_registration_controller()
    response = controller.handle_register(
        {"user_id": 1, "username": "alice", "email": "alice@example.com"}
    )
    print(response)

    duplicate_response = controller.handle_register(
        {"user_id": 2, "username": "alice", "email": "alice2@example.com"}
    )
    print(duplicate_response)


if __name__ == "__main__":
    main()