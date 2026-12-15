"""Composition root: wires adapters, services, and controller together."""

import uuid

from application_service import RegistrationService, RegistrationStatusService
from domain_entity import UserRegistrationPolicy
from infrastructure_store import InMemoryUserRepository
from infrastructure_notify import ConsoleNotificationGateway
from presentation_api import RegistrationController


def build_controller() -> RegistrationController:
    """Assemble the object graph and return a ready-to-use controller."""
    repository = InMemoryUserRepository()
    notifier = ConsoleNotificationGateway()
    policy = UserRegistrationPolicy()

    registration_service = RegistrationService(
        repository=repository,
        notifier=notifier,
        policy=policy,
        id_generator=lambda: str(uuid.uuid4()),
    )
    status_service = RegistrationStatusService(repository)
    return RegistrationController(registration_service, status_service)


if __name__ == "__main__":
    controller = build_controller()
    print(controller.handle_register({"email": "ada@math.org", "display_name": "Ada"}))
    print(controller.handle_status("ada@math.org"))
    print(controller.handle_register({"email": "ada@math.org", "display_name": "Ada"}))