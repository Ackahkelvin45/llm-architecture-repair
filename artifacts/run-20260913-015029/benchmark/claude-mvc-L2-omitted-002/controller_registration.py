"""Controller layer: receives request-like inputs, delegates business
logic to the Model's service, and hands results to a View for
rendering."""

from model_user import UserService
from model_validation import ValidationError
from view_response import ResponseView


class RegistrationController:
    """Coordinates the user registration use case.

    The controller has no business logic of its own; it validates the
    shape of incoming requests, calls into UserService, and formats the
    outcome through ResponseView.
    """

    def __init__(self, service: UserService = None, response_view: ResponseView = None):
        self.service = service or UserService()
        self.response_view = response_view or ResponseView()

    def handle_register_request(self, request: dict) -> dict:
        """Handle a registration request shaped like:
        {"username": str, "email": str, "password": str}
        """
        try:
            username = request.get("username")
            email = request.get("email")
            password = request.get("password")

            user = self.service.register_user(username, email, password)

            return self.response_view.success(
                data=user.to_public_dict(),
                message="User registered successfully.",
            )
        except ValidationError as exc:
            return self.response_view.error(str(exc))
        except Exception as exc:  # pragma: no cover - defensive fallback
            return self.response_view.error(f"Unexpected error: {exc}")

    def handle_get_user_request(self, request: dict) -> dict:
        """Handle a lookup request shaped like: {"user_id": int}"""
        try:
            user_id = request.get("user_id")
            user = self.service.get_user(user_id)
            return self.response_view.success(data=user.to_public_dict())
        except ValidationError as exc:
            return self.response_view.error(str(exc))
        except Exception as exc:  # pragma: no cover - defensive fallback
            return self.response_view.error(f"Unexpected error: {exc}")