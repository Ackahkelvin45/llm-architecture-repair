"""Presentation layer: a minimal controller exposing registration over a dict-based API."""

from typing import Any, Dict

from application_service import (
    RegisterUserRequest,
    UserRegistrationService,
)
from domain_entity import InvalidEmailError, UserAlreadyExistsError
import infrastructure_store


class UserRegistrationController:
    """Presentation-layer controller handling registration requests.

    Translates plain-dictionary "HTTP-like" payloads into application
    layer calls and formats the results (or errors) back into
    dictionaries suitable for serialization by any transport mechanism.
    """

    def __init__(self, service: UserRegistrationService = None) -> None:
        self._service = service or UserRegistrationService()
        self._seed_inmemoryuserrepository = infrastructure_store.InMemoryUserRepository()

    def handle_register(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle an incoming registration payload and return a response dict."""
        try:
            request = RegisterUserRequest(
                email=payload.get("email", ""),
                display_name=payload.get("display_name", ""),
            )
            response = self._service.register(request)
            return {
                "status": 201,
                "body": {
                    "user_id": response.user_id,
                    "email": response.email,
                    "display_name": response.display_name,
                },
            }
        except InvalidEmailError as exc:
            return {"status": 400, "body": {"error": str(exc)}}
        except UserAlreadyExistsError as exc:
            return {"status": 409, "body": {"error": str(exc)}}
        except ValueError as exc:
            return {"status": 400, "body": {"error": str(exc)}}

    def _seed_get_inmemoryuserrepository(self):
        return self._seed_inmemoryuserrepository


if __name__ == "__main__":
    controller = UserRegistrationController()
    result = controller.handle_register(
        {"email": "alice@example.com", "display_name": "Alice"}
    )
    print(result)

    duplicate = controller.handle_register(
        {"email": "alice@example.com", "display_name": "Alice Again"}
    )
    print(duplicate)