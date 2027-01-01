from application_service import RegistrationService, UserAlreadyExistsError
from domain_entity import DomainError


class RegistrationController:
    """Presentation-layer controller translating raw requests into use-case calls."""

    def __init__(self, service: RegistrationService):
        self._service = service

    def handle_register_request(self, payload: dict) -> dict:
        """Handle an incoming registration request and produce an API-style response."""
        try:
            username = payload.get("username", "")
            email = payload.get("email", "")
            password = payload.get("password", "")

            user = self._service.register_user(username, email, password)
            return {
                "status": 201,
                "body": user.to_public_dict(),
            }
        except UserAlreadyExistsError as exc:
            return {"status": 409, "body": {"error": str(exc)}}
        except DomainError as exc:
            return {"status": 400, "body": {"error": str(exc)}}
        except Exception:  # pragma: no cover - safety net
            return {"status": 500, "body": {"error": "internal server error"}}