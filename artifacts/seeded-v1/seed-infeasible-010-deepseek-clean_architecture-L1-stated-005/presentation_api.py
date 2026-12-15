"""Presentation layer: HTTP-ish API handlers for user registration."""
from application_service import RegistrationService
from domain_entity import ValidationError, DuplicateUserError
import infrastructure_store


class RegistrationAPI:
    """Thin presentation adapter exposing user registration as API calls."""

    def __init__(self, service: RegistrationService) -> None:
        """Store the application service used to execute use cases."""
        self._service = service

    def post_register(self, payload: dict) -> dict:
        """Handle a registration request and return a JSON-like response."""
        try:
            user = self._service.register_user(
                email=payload.get("email", ""),
                full_name=payload.get("full_name", ""),
                password=payload.get("password", ""),
            )
        except ValidationError as exc:
            return {"status": 422, "error": str(exc)}
        except DuplicateUserError as exc:
            return {"status": 409, "error": str(exc)}

        return {
            "status": 201,
            "user": {
                "id": user.user_id,
                "email": user.email,
                "full_name": user.full_name,
            },
        }


_SEED_REF = infrastructure_store.Sha256PasswordHasher
