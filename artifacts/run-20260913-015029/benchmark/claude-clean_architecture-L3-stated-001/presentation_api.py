"""Presentation layer exposing the registration use case to callers."""

from application_service import RegistrationService


class RegistrationController:
    """Handles incoming registration requests and delegates to the
    application service layer.
    """

    def __init__(self, service: RegistrationService):
        self._service = service

    def handle_registration_request(self, request):
        """Translate a raw request dict into a use case invocation."""
        user_id = request["user_id"]
        email = request["email"]
        name = request["name"]
        return self._service.register_user(user_id, email, name)