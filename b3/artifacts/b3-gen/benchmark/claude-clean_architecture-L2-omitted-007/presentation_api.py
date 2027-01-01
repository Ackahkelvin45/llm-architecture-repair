"""Presentation layer: request handling and composition root.

RegistrationController translates plain dict-based "requests" (a stand-in
for HTTP JSON payloads) into calls against the application service, and
formats the results back into plain dicts ("responses"). The module also
contains simple factory functions that wire the concrete layers together.
"""

from application_service import RegistrationService
from infrastructure_store import InMemoryUserRepository, Sha256PasswordHasher


class RegistrationController:
    """Handles incoming registration requests and produces responses.

    Acts as the thin adapter between the outside world (HTTP, CLI, etc.)
    and the application layer's use case.
    """

    def __init__(self, registration_service: RegistrationService):
        self._registration_service = registration_service

    def handle_register_request(self, request):
        """Process a registration request dict and return a response dict.

        Expected request keys: 'username', 'email', 'password'.
        """
        username = request.get("username")
        email = request.get("email")
        password = request.get("password")

        result = self._registration_service.register_user(username, email, password)

        if result.success:
            return {
                "status": 201,
                "body": {
                    "id": result.user.user_id,
                    "username": result.user.username,
                    "email": result.user.email,
                },
            }
        return {
            "status": 400,
            "body": {"error": result.error_message},
        }


def build_registration_controller():
    """Composition root: wire infrastructure, application, and presentation."""
    user_repository = InMemoryUserRepository()
    password_hasher = Sha256PasswordHasher()
    registration_service = RegistrationService(user_repository, password_hasher)
    return RegistrationController(registration_service)


def main():
    """Demonstrate the wired registration feature end-to-end."""
    controller = build_registration_controller()

    first_request = {
        "username": "alice",
        "email": "alice@example.com",
        "password": "s3cr3t",
    }
    second_request = {
        "username": "alice_dup",
        "email": "alice@example.com",
        "password": "another",
    }

    print(controller.handle_register_request(first_request))
    print(controller.handle_register_request(second_request))


if __name__ == "__main__":
    main()