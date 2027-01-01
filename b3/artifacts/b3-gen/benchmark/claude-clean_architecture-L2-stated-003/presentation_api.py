from application_service import UserRegistrationService, RegistrationError
from application_wiring import build_user_registration_service


class UserRegistrationController:
    """Presentation-layer entry point exposing user registration over a
    simple request/response style interface (e.g. simulating an HTTP
    endpoint handler).

    properties: none
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register(self, request: dict) -> dict:
        """Handle an incoming registration request and return a response dict."""
        try:
            user = self._service.register_user(
                user_id=request["user_id"],
                email=request["email"],
                name=request["name"],
            )
        except RegistrationError as exc:
            return {"status": "error", "message": str(exc)}

        return {
            "status": "ok",
            "user": {
                "user_id": user.user_id,
                "email": user.email,
                "name": user.name,
            },
        }


def main():
    """Demonstrate the registration flow end to end."""
    service = build_user_registration_service()
    controller = UserRegistrationController(service)

    response = controller.handle_register(
        {"user_id": "u-1", "email": "alice@example.com", "name": "Alice"}
    )
    print(response)

    duplicate_response = controller.handle_register(
        {"user_id": "u-2", "email": "alice@example.com", "name": "Alice Again"}
    )
    print(duplicate_response)


if __name__ == "__main__":
    main()