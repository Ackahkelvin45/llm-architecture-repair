"""Controller layer: translates external requests into service calls
and formats results for the view layer.

Controllers may depend on the model layer, but the model layer must never
depend back on controllers.
"""

from model_user import UserValidationError
from model_service import UserRegistrationService


class RegistrationController:
    """Coordinates incoming registration requests with the model service.

    Exposes a single entry point that accepts plain data (as a dict) and
    returns plain data (as a dict), keeping the view decoupled from model
    classes entirely.
    """

    def __init__(self, registration_service: UserRegistrationService):
        self._registration_service = registration_service

    def handle_registration(self, request: dict) -> dict:
        """Process a registration request dict and return a response dict.

        Expected request keys: 'username', 'email', 'password'.
        Response always contains 'success' and either 'user' or 'error'.
        """
        username = request.get("username", "")
        email = request.get("email", "")
        password = request.get("password", "")

        try:
            user = self._registration_service.register_user(
                username=username, email=email, password=password
            )
        except UserValidationError as exc:
            return {"success": False, "error": str(exc)}

        return {"success": True, "user": user.to_dict()}