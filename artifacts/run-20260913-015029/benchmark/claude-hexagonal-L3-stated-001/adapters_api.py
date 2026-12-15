from ports_api import RegistrationRequest, RegistrationResponse
from core_service import UserRegistrationService
from adapters_repository import InMemoryUserRepository
from core_domain import RegistrationError


class RegistrationController:
    """Presentation adapter exposing the registration use case over a
    dict-based request/response contract (e.g. for an HTTP framework).

    properties: entrypoint
    """

    def __init__(self, service: UserRegistrationService = None):
        self._service = service or UserRegistrationService(InMemoryUserRepository())

    def handle_register(self, payload: dict) -> dict:
        request = RegistrationRequest(
            email=payload.get("email", ""),
            username=payload.get("username", ""),
        )
        try:
            response: RegistrationResponse = self._service.register(request)
            return {
                "status": "ok",
                "user_id": response.user_id,
                "email": response.email,
                "username": response.username,
            }
        except RegistrationError as e:
            return {"status": "error", "message": str(e)}