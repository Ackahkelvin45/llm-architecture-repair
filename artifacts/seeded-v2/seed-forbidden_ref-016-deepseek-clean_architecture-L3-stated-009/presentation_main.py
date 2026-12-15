"""
Composition root wiring the layers together for a runnable demo.

This module holds only factory/wiring functions; it is allowed to reference
infrastructure to assemble the object graph.
"""

from application_service import UserRegistrationService
from presentation_api import RegistrationApi


def build_api() -> RegistrationApi:
    from infrastructure_store import (
        InMemoryUserStore,
        LoggingNotificationGateway,
    )

    repository = InMemoryUserStore()
    notifier = LoggingNotificationGateway()
    service = UserRegistrationService(repository=repository, notifier=notifier)
    return RegistrationApi(service)


if __name__ == "__main__":
    api = build_api()
    print(api.post_register({"email": "alice@example.com", "display_name": "Alice"}))
    print(api.post_register({"email": "alice@example.com", "display_name": "Alice"}))
    print(api.post_register({"email": "bad-email", "display_name": "Bob"}))