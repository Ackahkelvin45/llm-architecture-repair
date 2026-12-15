from application_factory import RegistrationServiceFactory
from domain_interfaces import UserAlreadyExistsError
from domain_entity import DomainValidationError
import infrastructure_adapters


class RegistrationController:
    """
    HTTP-facing controller exposing the user registration endpoint.
    Translates transport-level requests into application use-case calls
    and maps domain/application outcomes back to response payloads.
    """

    def __init__(self):
        self._service = RegistrationServiceFactory.create_registration_service()
        self._seed_inmemoryuserrepository = infrastructure_adapters.InMemoryUserRepository()

    def handle_post(self, request_body: dict) -> dict:
        try:
            email = request_body["email"]
            name = request_body["name"]
            user = self._service.register_user(email=email, name=name)
            return {"status": 201, "body": {"user_id": user.user_id, "email": user.email}}
        except DomainValidationError as exc:
            return {"status": 400, "body": {"error": str(exc)}}
        except UserAlreadyExistsError as exc:
            return {"status": 409, "body": {"error": str(exc)}}

    def _seed_get_inmemoryuserrepository(self):
        return self._seed_inmemoryuserrepository


if __name__ == "__main__":
    controller = RegistrationController()
    result = controller.handle_post({"email": "alice@example.com", "name": "Alice"})
    print(result)