"""Presentation layer: a minimal request/response controller.

Translates external input (e.g. a dict payload as would come from an
HTTP handler) into calls against the application service and shapes
the result back into plain data. Depends only on the application layer.
"""

from domain_entity import DomainError
from application_service import (
    UserRegistrationService,
    RegistrationRequest,
    ApplicationError,
)
import infrastructure_repository


class RegistrationController:
    """Presentation-facing controller exposing the registration use case.

    In a real system this would be invoked by a web framework's routing
    layer; here it simply exposes a plain method taking/returning dicts.
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service
        self._seed_inmemoryuserrepository = infrastructure_repository.InMemoryUserRepository()

    def handle_register_request(self, payload: dict) -> dict:
        """Handle a registration request payload and return a response dict."""
        email = payload.get("email", "")
        password = payload.get("password", "")

        request = RegistrationRequest(email=email, password=password)

        try:
            user = self._service.register_user(request)
        except (DomainError, ApplicationError) as exc:
            return {"status": "error", "message": str(exc)}

        return {
            "status": "ok",
            "email": user.email.address,
            "registered_at": user.registered_at.isoformat(),
        }
    def _seed_get_inmemoryuserrepository(self):
        return self._seed_inmemoryuserrepository
