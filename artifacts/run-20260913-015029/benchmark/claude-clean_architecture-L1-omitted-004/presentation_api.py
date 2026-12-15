from application_service import UserRegistrationService, DuplicateUserError
from domain_entity import DomainValidationError
from infrastructure_store import InMemoryUserRepository


class UserRegistrationAPI:
    """Presentation-layer adapter exposing the registration use case.

    Translates plain dict "requests" (standing in for HTTP JSON payloads)
    into calls against the application service, and converts domain /
    application errors into simple response dictionaries with status codes.
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register_request(self, payload: dict) -> dict:
        try:
            username = payload["username"]
            email = payload["email"]
            password = payload["password"]
        except KeyError as exc:
            return {"status": 400, "error": f"Missing field: {exc}"}

        try:
            user = self._service.register_user(username, email, password)
        except DomainValidationError as exc:
            return {"status": 400, "error": str(exc)}
        except DuplicateUserError as exc:
            return {"status": 409, "error": str(exc)}

        return {
            "status": 201,
            "data": {
                "id": user.user_id,
                "username": user.username,
                "email": user.email.address,
            },
        }


def build_default_api() -> UserRegistrationAPI:
    """Composition root wiring infrastructure, application and presentation layers."""
    repository = InMemoryUserRepository()
    service = UserRegistrationService(repository)
    return UserRegistrationAPI(service)


if __name__ == "__main__":
    api = build_default_api()

    print(api.handle_register_request({
        "username": "alice",
        "email": "alice@example.com",
        "password": "secret123",
    }))

    print(api.handle_register_request({
        "username": "alice",
        "email": "alice2@example.com",
        "password": "secret123",
    }))

    print(api.handle_register_request({
        "username": "bob",
        "email": "not-an-email",
        "password": "secret123",
    }))