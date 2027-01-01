from application_service import RegistrationService


class RegistrationController:
    """Presentation layer controller handling incoming registration requests.

    Translates raw request data into application service calls and
    formats the resulting domain data into a response payload.
    """

    def __init__(self, registration_service: RegistrationService):
        self._registration_service = registration_service

    def handle_register(self, request):
        username = request.get("username")
        email = request.get("email")

        user = self._registration_service.register_user(username, email)

        return {
            "status": "ok",
            "user_id": user.user_id,
            "username": user.username,
            "email": user.email,
        }