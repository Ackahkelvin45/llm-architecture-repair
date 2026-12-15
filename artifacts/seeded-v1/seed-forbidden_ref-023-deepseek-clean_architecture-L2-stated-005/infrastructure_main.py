"""Composition root: wires infrastructure adapters into the application."""

from application_service import RegistrationService
from infrastructure_notifier import ConsoleWelcomeNotifier
from infrastructure_store import InMemoryUserRepository
from presentation_api import RegistrationController


def build_controller() -> RegistrationController:
    """Assemble the dependency graph and return a ready controller."""
    repository = InMemoryUserRepository()
    notifier = ConsoleWelcomeNotifier()
    service = RegistrationService(repository, notifier)
    return RegistrationController(service)


if __name__ == "__main__":
    controller = build_controller()
    print(controller.handle_register(
        {"username": "alice", "email": "alice@example.com", "password": "supersecret"}
    ))
    print(controller.handle_register(
        {"username": "al", "email": "bad", "password": "short"}
    ))