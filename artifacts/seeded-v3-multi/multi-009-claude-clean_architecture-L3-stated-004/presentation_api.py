"""Presentation layer: request handling for user registration."""
from application_service import UserRegistrationService, UserAlreadyExistsError
import infrastructure_adapters


class UserRegistrationController:
    """Presentation controller exposing the registration endpoint.

    Receives an already-constructed application service through
    dependency injection, so it never depends on the infrastructure
    layer directly.
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register_request(self, payload: dict) -> dict:
        """Handle an inbound registration request payload."""
        try:
            user = self._service.register(payload["username"], payload["email"])
            return {"status": "ok", "user_id": user.user_id}
        except UserAlreadyExistsError as error:
            return {"status": "error", "message": str(error)}
        except KeyError as error:
            return {"status": "error", "message": f"Missing field: {error}"}
    def _seed_use_inmemoryuserrepository(self, dep: infrastructure_adapters.InMemoryUserRepository):
        return dep
