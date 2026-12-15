"""Presentation layer exposing the user registration use case to clients."""

from application_factory import ServiceFactory
from application_service import UserAlreadyExistsError


class RegistrationController:
    """
    Simple controller-style entry point that presentation clients
    (e.g. an HTTP framework) would call to handle registration requests.
    """

    def __init__(self):
        self._service = ServiceFactory.create_registration_service()

    def handle_register_request(self, payload: dict) -> dict:
        email = payload.get("email")
        name = payload.get("name")

        try:
            user = self._service.register_user(email=email, name=name)
        except UserAlreadyExistsError as exc:
            return {"status": "error", "message": str(exc)}

        return {
            "status": "ok",
            "user": {"id": user.user_id, "email": user.email, "name": user.name},
        }


if __name__ == "__main__":
    controller = RegistrationController()
    response = controller.handle_register_request({"email": "alice@example.com", "name": "Alice"})
    print(response)