"""Presentation layer exposing the registration use case."""

from application_service import RegistrationService


class RegistrationController:
    """
    Presentation-layer controller translating simplified HTTP-like
    requests into calls against the application service, and mapping
    results back into response dictionaries.
    """

    def __init__(self, service: RegistrationService):
        self._service = service

    def handle_register_request(self, request):
        """Handle an incoming registration request payload."""
        username = request.get("username")
        email = request.get("email")
        try:
            user = self._service.register_user(username, email)
        except Exception as exc:
            return {"status": "error", "message": str(exc)}
        return {"status": "ok", "username": user.username, "email": user.email}