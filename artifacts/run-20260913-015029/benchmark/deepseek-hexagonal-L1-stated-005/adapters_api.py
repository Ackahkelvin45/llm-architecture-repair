"""Driving adapter exposing registration over a callable interface.

This module belongs to the *adapters* layer. It translates external calls
into use-case invocations and maps domain errors to transport errors.
"""

from core_entity import RegistrationError


class RegistrationApiAdapter:
    """Thin adapter that exposes RegistrationService to callers."""

    def __init__(self, service) -> None:
        self._service = service

    def register_user(self, email: str, password: str) -> dict:
        """Handle an external registration request.

        Returns a transport-friendly payload with a status code.
        """
        try:
            result = self._service.register(email, password)
        except RegistrationError as error:
            return {"status": 400, "error": str(error)}
        return {"status": 201, "body": result}