"""Driving adapter exposing the registration use case plus composition root."""

from core_service import UserRegistrationService
from core_domain import UserAlreadyExistsError, InvalidRegistrationDataError
from adapters_persistence import InMemoryUserRepository
from adapters_notification import ConsoleNotificationAdapter


class RegistrationApi:
    """Simulated HTTP-facing adapter that drives the application core."""

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register_request(self, payload: dict) -> dict:
        """Translate an incoming request payload into a core invocation."""
        try:
            user = self._service.register_user(
                username=payload.get("username", ""),
                email=payload.get("email", ""),
            )
            return {
                "status": 201,
                "body": {"username": user.username, "email": user.email},
            }
        except UserAlreadyExistsError as exc:
            return {"status": 409, "body": {"error": str(exc)}}
        except InvalidRegistrationDataError as exc:
            return {"status": 400, "body": {"error": str(exc)}}


def build_registration_api() -> RegistrationApi:
    """Factory wiring adapters and core service together (composition root)."""
    repository = InMemoryUserRepository()
    notifier = ConsoleNotificationAdapter()
    service = UserRegistrationService(repository=repository, notifier=notifier)
    return RegistrationApi(service)


if __name__ == "__main__":
    api = build_registration_api()
    print(api.handle_register_request({"username": "alice", "email": "alice@example.com"}))
    print(api.handle_register_request({"username": "alice", "email": "alice@example.com"}))
    print(api.handle_register_request({"username": "", "email": "bad"}))