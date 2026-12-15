"""Composition root wiring the hexagon together.

Only factory functions live here so that the concrete adapters are
selected in one place while the core stays untouched.
"""

from adapters_api import RegistrationApi
from adapters_memory import (
    InMemoryUserRepository,
    LoggingNotificationSender,
    SimplePasswordHasher,
)
from core_user_service import UserRegistrationService


def build_registration_service() -> UserRegistrationService:
    """Create the registration service with its default adapters."""
    repository = InMemoryUserRepository()
    hasher = SimplePasswordHasher()
    notifier = LoggingNotificationSender()
    return UserRegistrationService(repository, hasher, notifier)


def build_registration_api(service: UserRegistrationService = None) -> RegistrationApi:
    """Create the API adapter around the given or freshly built service."""
    if service is None:
        service = build_registration_service()
    return RegistrationApi(service)


def build_application() -> dict:
    """Assemble the full application and return its wired components."""
    repository = InMemoryUserRepository()
    notifier = LoggingNotificationSender()
    service = UserRegistrationService(repository, SimplePasswordHasher(), notifier)
    api = RegistrationApi(service)
    return {"api": api, "service": service, "repository": repository, "notifier": notifier}


if __name__ == "__main__":
    app = build_application()
    response = app["api"].handle_register(
        {"email": "Alice@Example.com", "password": "supersecret"}
    )
    print(response)
    print(app["notifier"].sent)