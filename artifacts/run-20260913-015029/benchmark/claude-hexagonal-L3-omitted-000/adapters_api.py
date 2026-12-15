"""Adapters module: driving (primary) adapter exposing the use case.

This module simulates an inbound adapter (e.g., a REST API controller)
that receives external requests and translates them into calls against
the application core service. It wires together concrete adapters and
the core service, illustrating dependency injection at the edges of the
hexagon.
"""

from core_domain import DomainError
from core_service import UserRegistrationService, UserAlreadyExistsError
from adapters_infrastructure import InMemoryUserRepository, ConsoleNotificationAdapter


class RegistrationController:
    """A driving adapter that exposes user registration to the outside world.

    This class plays the role of a thin controller (e.g., backing an HTTP
    endpoint) that adapts external input into calls on the core service.
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register_request(self, payload: dict) -> dict:
        """Handle an incoming registration request.

        Args:
            payload: A dict-like request body containing 'email' and
                'display_name'.

        Returns:
            A dict representing the HTTP-style response.
        """
        email = payload.get("email", "")
        display_name = payload.get("display_name", "")

        try:
            user = self._service.register_user(email, display_name)
            return {
                "status": 201,
                "body": {
                    "user_id": user.user_id,
                    "email": user.email,
                    "display_name": user.display_name,
                },
            }
        except DomainError as exc:
            return {"status": 400, "body": {"error": str(exc)}}
        except UserAlreadyExistsError as exc:
            return {"status": 409, "body": {"error": str(exc)}}


def main():
    """Wire the hexagon together and demonstrate the registration flow."""
    repository = InMemoryUserRepository()
    notifier = ConsoleNotificationAdapter()
    service = UserRegistrationService(repository, notifier)
    controller = RegistrationController(service)

    response = controller.handle_register_request(
        {"email": "alice@example.com", "display_name": "Alice"}
    )
    print(response)

    duplicate_response = controller.handle_register_request(
        {"email": "alice@example.com", "display_name": "Alice Again"}
    )
    print(duplicate_response)

    invalid_response = controller.handle_register_request(
        {"email": "not-an-email", "display_name": "Bob"}
    )
    print(invalid_response)


if __name__ == "__main__":
    main()