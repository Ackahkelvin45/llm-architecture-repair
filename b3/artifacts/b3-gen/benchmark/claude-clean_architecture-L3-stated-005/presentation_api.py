"""Presentation layer: a minimal controller exposing registration over a
request/response style interface (e.g. simulating an HTTP handler)."""

from application_service import RegistrationService
from domain_entity import UserAlreadyExistsError


class RegistrationController:
    """Handles incoming registration requests and shapes responses.

    Depends only on the application service; never touches infrastructure
    directly, keeping this layer decoupled from persistence details.
    """

    def __init__(self, service: RegistrationService):
        self._service = service

    def handle_register(self, request_data: dict) -> dict:
        """Process a registration request dict and return a response dict."""
        email = request_data.get("email")
        name = request_data.get("name")
        try:
            user = self._service.register_user(email, name)
            return {
                "status": 201,
                "body": {"email": user.email, "name": user.name},
            }
        except UserAlreadyExistsError as error:
            return {"status": 409, "body": {"error": str(error)}}