"""Composition root wiring infrastructure into the application and API."""

from application_service import RegistrationService
from infrastructure_store import InMemoryUserRepository
from presentation_api import RegistrationController


def build_controller() -> RegistrationController:
    """Wire dependencies and return a ready-to-use controller."""
    repository = InMemoryUserRepository()
    counter = {"n": 0}

    def next_id() -> str:
        counter["n"] += 1
        return f"user-{counter['n']}"

    service = RegistrationService(repository=repository, id_generator=next_id)
    return RegistrationController(service=service)


if __name__ == "__main__":
    controller = build_controller()
    print(controller.handle_register({"email": "a@b.com", "name": "Alice"}))
    print(controller.handle_register({"email": "a@b.com", "name": "Alice Again"}))
    print(controller.handle_register({"email": "bad-email", "name": "Bob"}))