from application_service import UserRegistrationService
from domain_entity import InvalidUserError


class RegistrationController:
    """Presentation layer controller handling registration requests.

    Translates transport-level input (e.g. an HTTP request payload)
    into calls against the application service and maps domain errors
    back into response objects.

    properties: controller
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register(self, request):
        try:
            user = self._service.register_user(
                user_id=request.get("user_id"),
                username=request.get("username"),
                email=request.get("email"),
            )
            return {
                "status": 201,
                "body": {"user_id": user.user_id, "username": user.username},
            }
        except InvalidUserError as error:
            return {"status": 400, "body": {"error": str(error)}}