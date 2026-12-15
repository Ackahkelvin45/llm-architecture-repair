"""Driving adapter exposing the user registration use case as an API.

The adapter translates primitive request payloads into calls on the
inbound port and turns domain errors into error responses.
"""

from core_user import UserValidationError
from ports_user import UserRegistrationUseCase


class RegistrationApi:
    """A thin API facade around the registration use case."""

    def __init__(self, use_case: UserRegistrationUseCase) -> None:
        self._use_case = use_case

    def handle_register(self, payload: dict) -> dict:
        """Handle a registration request.

        Returns a response payload with a status code and either the new
        user data or an error message.
        """
        email = payload.get("email")
        password = payload.get("password")

        try:
            data = self._use_case.register(email, password)
        except UserValidationError as error:
            return {"status": 422, "error": str(error)}

        return {"status": 201, "data": data}