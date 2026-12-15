from application_service import RegisterUserService
from domain_entity import UserAlreadyExistsError


class UserRegistrationController:
    """Presentation layer controller exposing a registration endpoint.

    Translates raw request payloads into calls on the application
    service and formats the results as plain response dictionaries.
    """

    def __init__(self, service: RegisterUserService):
        self._service = service

    def handle_register_request(self, payload: dict) -> dict:
        try:
            username = payload["username"]
            email = payload["email"]
            password = payload["password"]
        except KeyError as exc:
            return {"status": 400, "error": f"missing field: {exc.args[0]}"}

        try:
            user = self._service.register(username, email, password)
        except UserAlreadyExistsError as exc:
            return {"status": 409, "error": str(exc)}

        return {
            "status": 201,
            "data": {
                "user_id": user.user_id,
                "username": user.username,
                "email": user.email,
            },
        }