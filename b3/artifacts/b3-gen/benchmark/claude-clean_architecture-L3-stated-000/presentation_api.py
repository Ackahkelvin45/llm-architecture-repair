from application_service import UserRegistrationService
from domain_entity import UserAlreadyExistsError, InvalidRegistrationError


class RegistrationController:
    """Presentation layer controller exposing the registration use case
    to an external transport (e.g. HTTP).

    properties: none
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register(self, request: dict) -> dict:
        """Handle an incoming registration request payload."""
        email = request.get("email", "")
        password = request.get("password", "")
        try:
            user = self._service.register(email, password)
            return {"status": 201, "user_id": user.user_id, "email": user.email}
        except InvalidRegistrationError as exc:
            return {"status": 400, "error": str(exc)}
        except UserAlreadyExistsError as exc:
            return {"status": 409, "error": str(exc)}