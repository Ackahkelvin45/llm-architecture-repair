"""Adapter layer: primary (driving) adapter exposing the use case via a
simple in-process API. In a real deployment this could be replaced by a
REST controller, CLI, or message consumer, without touching the core.
"""

from core_service import UserRegistrationService, RegistrationError
from adapters_persistence import InMemoryUserRepository
from adapters_notification import ConsoleNotifier


class RegistrationApiController:
    """A minimal 'driving' adapter that simulates an HTTP API endpoint
    for user registration requests.

    It wires together the concrete secondary adapters (repository,
    notifier) and injects them into the core UserRegistrationService,
    fully assembling the hexagon at the composition root.
    """

    def __init__(self):
        repository = InMemoryUserRepository()
        notifier = ConsoleNotifier()
        self._service = UserRegistrationService(repository=repository, notifier=notifier)

    def handle_register_request(self, payload: dict) -> dict:
        """Simulate handling an incoming HTTP POST /register request.

        `payload` is expected to contain 'username', 'email', 'password'.
        Returns a dict resembling a JSON HTTP response.
        """
        try:
            user = self._service.register_user(
                username=payload.get("username"),
                email=payload.get("email"),
                raw_password=payload.get("password"),
            )
            return {
                "status": 201,
                "body": {
                    "user_id": user.user_id,
                    "username": user.username,
                    "email": user.email,
                },
            }
        except RegistrationError as exc:
            return {"status": 400, "body": {"error": str(exc)}}


if __name__ == "__main__":
    controller = RegistrationApiController()

    response1 = controller.handle_register_request({
        "username": "alice",
        "email": "alice@example.com",
        "password": "s3cr3t!",
    })
    print("Response 1:", response1)

    response2 = controller.handle_register_request({
        "username": "alice",
        "email": "alice2@example.com",
        "password": "another1",
    })
    print("Response 2:", response2)