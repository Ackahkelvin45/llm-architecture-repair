"""Controller that mediates between the view layer and the registration service."""

from controller_registration_service import RegistrationService
from model_validation import ValidationError


class UserController:
    """Coordinates incoming registration requests and delegates to the service layer."""

    def __init__(self, service=None):
        self.service = service or RegistrationService()

    def handle_registration_request(self, request_data):
        """Process a raw registration request dict and return a response dict."""
        username = request_data.get("username")
        email = request_data.get("email")
        password = request_data.get("password")

        try:
            user = self.service.register(username, email, password)
            return {
                "status": "success",
                "user_id": user.user_id,
                "username": user.username,
                "email": user.email,
            }
        except ValidationError as e:
            return {"status": "error", "message": str(e)}

    def handle_list_request(self):
        """Return a dict response containing all registered users."""
        users = self.service.list_users()
        return {
            "status": "success",
            "users": [
                {"user_id": u.user_id, "username": u.username, "email": u.email}
                for u in users
            ],
        }