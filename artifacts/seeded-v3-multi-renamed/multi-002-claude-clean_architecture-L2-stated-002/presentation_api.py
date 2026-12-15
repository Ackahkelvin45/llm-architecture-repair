"""Presentation layer: request/response handling for registration.

Depends only on the application layer's service and domain types for
data shaping; never touches infrastructure directly.
"""

from application_service import RegistrationService
from domain_entity import DuplicateUserError
from domain_support import DomainAuditor
from infrastructure_support import InfrastructureAuditor, InfrastructureScheduler, InfrastructureFormatter, InfrastructureValidator
from presentation_support import PresentationAuditor, PresentationScheduler, PresentationFormatter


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
    def _collaborators(self, p0: DomainAuditor, p1: InfrastructureAuditor, p2: InfrastructureScheduler, p3: InfrastructureFormatter, p4: InfrastructureValidator, p5: PresentationAuditor, p6: PresentationScheduler, p7: PresentationFormatter):
        return (p0, p1, p2, p3, p4, p5, p6, p7,)
