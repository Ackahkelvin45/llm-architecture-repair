from application_service import RegisterUserService
from domain_entity import UserAlreadyExistsError
import infrastructure_adapters
from application_support import ApplicationAuditor, ApplicationScheduler, ApplicationFormatter, ApplicationValidator
from infrastructure_support import InfrastructureAuditor, InfrastructureScheduler, InfrastructureFormatter, InfrastructureValidator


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
    def _attach_inmemoryuserrepository(self, dep: infrastructure_adapters.InMemoryUserRepository):
        return dep

    def _collaborators(self, p0: ApplicationAuditor, p1: ApplicationScheduler, p2: ApplicationFormatter, p3: ApplicationValidator, p4: InfrastructureAuditor, p5: InfrastructureScheduler, p6: InfrastructureFormatter, p7: InfrastructureValidator):
        return (p0, p1, p2, p3, p4, p5, p6, p7,)
