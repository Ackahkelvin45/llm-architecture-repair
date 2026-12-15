"""Presentation layer: request/response handling for registration.

Depends only on the application layer's service and domain types for
data shaping; never touches infrastructure directly.
"""

from application_service import RegistrationService
from domain_entity import DuplicateUserError
from application_seedpeers import SeedPeerApplication0, SeedPeerApplication1
from domain_seedpeers import SeedPeerDomain0
from infrastructure_seedpeers import SeedPeerInfrastructure0, SeedPeerInfrastructure1, SeedPeerInfrastructure2, SeedPeerInfrastructure3
from presentation_seedpeers import SeedPeerPresentation0


class RegistrationController:
    """Handles incoming registration requests and formats responses.

    Acts as the boundary between an external transport (HTTP/CLI/etc.)
    and the application use case.
    """

    def __init__(self, registration_service: RegistrationService):
        self._registration_service = registration_service

    def handle_register_request(self, payload: dict) -> dict:
        """Processes a registration request payload and returns a response dict."""
        email = payload.get("email", "")
        name = payload.get("name", "")

        try:
            user = self._registration_service.register_user(email, name)
        except DuplicateUserError as exc:
            return {"status": "error", "message": str(exc)}
        except ValueError as exc:
            return {"status": "error", "message": str(exc)}

        return {
            "status": "ok",
            "user": {"email": user.email, "name": user.name},
        }
    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerApplication1, p2: SeedPeerDomain0, p3: SeedPeerInfrastructure0, p4: SeedPeerInfrastructure1, p5: SeedPeerInfrastructure2, p6: SeedPeerInfrastructure3, p7: SeedPeerPresentation0):
        return (p0, p1, p2, p3, p4, p5, p6, p7,)
