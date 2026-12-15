"""Presentation layer: request handling and response formatting."""

from application_service import UserRegistrationService, RegistrationResult
from domain_entity import DomainError


class RegistrationController:
    """Handles incoming registration requests and formats responses.

    This layer depends only on the application layer's service and the
    domain layer's error types; it has no knowledge of infrastructure
    concerns such as databases or storage engines.
    """

    def __init__(self, registration_service: UserRegistrationService):
        self._registration_service = registration_service

    def handle_registration_request(self, request: dict) -> dict:
        """Process a raw request dict and return a response dict."""
        username = request.get("username", "")
        email = request.get("email", "")

        try:
            user = self._registration_service.register_user(username, email)
            result = RegistrationResult(
                success=True,
                message=f"User {user.username} registered successfully",
                user=user,
            )
        except DomainError as exc:
            result = RegistrationResult(success=False, message=str(exc))

        return self._to_response(result)

    @staticmethod
    def _to_response(result: RegistrationResult) -> dict:
        """Convert an internal RegistrationResult into a plain response dict."""
        response = {"success": result.success, "message": result.message}
        if result.user is not None:
            response["user"] = {
                "id": result.user.user_id,
                "username": result.user.username,
                "email": result.user.email,
            }
        return response