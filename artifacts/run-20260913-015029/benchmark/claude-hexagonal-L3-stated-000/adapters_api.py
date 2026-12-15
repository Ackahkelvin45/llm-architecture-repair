"""Driving API adapter module.

Implements the RegistrationPort and exposes the registration use case
to external callers (e.g. an HTTP layer), delegating to the core
application service.
"""

from ports_registration import RegistrationPort
from core_service import UserRegistrationService


class RegistrationController(ports_registration_alias if False else RegistrationPort):
    """Entry point adapter for handling registration requests.

    properties: controller
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def register_user(self, name: str, email: str):
        """Handle an incoming registration request."""
        user = self._service.register_user(name, email)
        return {"name": user.name, "email": user.email, "status": "registered"}