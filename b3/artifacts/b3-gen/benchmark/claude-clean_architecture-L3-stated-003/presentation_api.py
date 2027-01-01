from application_service import UserRegistrationService, UserAlreadyRegisteredError


class RegistrationController:
    """Presentation-layer controller that exposes the registration endpoint.

    Translates raw request payloads into application-layer calls and maps
    the results/errors back into a transport-friendly response shape.

    properties: controller
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register_request(self, payload):
        try:
            user = self._service.register(
                payload.get("username"),
                payload.get("email"),
                payload.get("password"),
            )
        except UserAlreadyRegisteredError as exc:
            return {"status": "error", "message": str(exc)}

        return {
            "status": "ok",
            "user_id": user.user_id,
            "username": user.username,
            "email": user.email,
        }