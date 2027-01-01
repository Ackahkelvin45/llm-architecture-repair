from application_service import UserRegistrationService
from domain_entity import DuplicateUserError


class UserRegistrationController:
    """Presentation-layer controller that translates incoming registration
    requests into calls on the application service and formats the
    response payload.

    properties: none
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register(self, request: dict) -> dict:
        try:
            user = self._service.register(request["username"], request["email"])
        except DuplicateUserError as exc:
            return {"status": "error", "message": str(exc)}

        return {
            "status": "ok",
            "user_id": user.user_id,
            "username": user.username,
            "email": user.email,
        }