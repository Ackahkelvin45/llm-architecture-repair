from application_service import RegisterUserService
from domain_entity import UserAlreadyExistsError
import infrastructure_adapters
from application_seedpeers import SeedPeerApplication0, SeedPeerApplication1, SeedPeerApplication2, SeedPeerApplication3
from infrastructure_seedpeers import SeedPeerInfrastructure0, SeedPeerInfrastructure1, SeedPeerInfrastructure2, SeedPeerInfrastructure3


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
    def _seed_use_inmemoryuserrepository(self, dep: infrastructure_adapters.InMemoryUserRepository):
        return dep

    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerApplication1, p2: SeedPeerApplication2, p3: SeedPeerApplication3, p4: SeedPeerInfrastructure0, p5: SeedPeerInfrastructure1, p6: SeedPeerInfrastructure2, p7: SeedPeerInfrastructure3):
        return (p0, p1, p2, p3, p4, p5, p6, p7,)
