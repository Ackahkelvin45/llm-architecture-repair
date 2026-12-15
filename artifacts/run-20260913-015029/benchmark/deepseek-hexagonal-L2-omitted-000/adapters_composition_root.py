"""Composition root: the only place where the object graph is assembled."""
from adapters_api import RegistrationApi
from adapters_persistence import (
    ConsoleWelcomeNotifier,
    InMemoryUserRepository,
    UuidIdGenerator,
)
from core_service import RegistrationService


def build_registration_service() -> RegistrationService:
    """Wire ports to adapters and return a ready application service."""
    repository = InMemoryUserRepository()
    id_generator = UuidIdGenerator()
    notifier = ConsoleWelcomeNotifier()
    return RegistrationService(repository, id_generator, notifier)


def build_registration_api() -> RegistrationApi:
    """Build the inbound adapter with its fully wired service."""
    return RegistrationApi(build_registration_service())


if __name__ == "__main__":
    api = build_registration_api()

    created = api.handle_register(
        {"email": "ada@example.com", "display_name": "Ada Lovelace"}
    )
    print(created)

    duplicate = api.handle_register(
        {"email": "ada@example.com", "display_name": "Ada Again"}
    )
    print(duplicate)

    user_id = created["data"]["user_id"]
    renamed = api.handle_rename({"user_id": user_id, "display_name": "Ada L."})
    print(renamed)

    missing = api.handle_rename({"user_id": "nope", "display_name": "Ghost"})
    print(missing)