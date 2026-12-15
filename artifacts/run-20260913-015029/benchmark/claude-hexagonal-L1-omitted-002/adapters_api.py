"""Driving adapter: simulated REST API entry point invoking the core service."""

from core_domain import DomainError
from core_service import UserRegistrationService
from adapters_repository import InMemoryUserRepository
from adapters_notification import ConsoleNotificationAdapter


class RegistrationController:
    """Simulated HTTP controller acting as a driving adapter.

    Translates incoming 'requests' into calls on the application core
    through the inbound port (UserRegistrationService).
    """

    def __init__(self, service: UserRegistrationService) -> None:
        self._service = service

    def handle_post_register(self, payload: dict) -> dict:
        """Handle a simulated POST /register request."""
        try:
            user = self._service.register_user(
                username=payload.get("username", ""),
                email=payload.get("email", ""),
            )
        except DomainError as exc:
            return {"status": 400, "error": str(exc)}

        return {
            "status": 201,
            "data": {
                "user_id": user.user_id,
                "username": user.username,
                "email": user.email,
            },
        }


def build_application() -> RegistrationController:
    """Wire adapters and core together (composition root)."""
    repository = InMemoryUserRepository()
    notifier = ConsoleNotificationAdapter()
    service = UserRegistrationService(repository, notifier)
    return RegistrationController(service)


if __name__ == "__main__":
    controller = build_application()

    response1 = controller.handle_post_register(
        {"username": "alice", "email": "alice@example.com"}
    )
    print(response1)

    response2 = controller.handle_post_register(
        {"username": "alice", "email": "alice@example.com"}
    )
    print(response2)

    response3 = controller.handle_post_register(
        {"username": "", "email": "bad-email"}
    )
    print(response3)