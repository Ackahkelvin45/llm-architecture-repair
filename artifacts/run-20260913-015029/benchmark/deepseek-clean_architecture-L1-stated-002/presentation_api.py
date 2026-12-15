"""Presentation layer exposing the registration use case.

This is the outermost layer. It translates an external request (here a
simple dictionary, as could come from an HTTP endpoint) into application
calls and formats the response. It imports the application layer and the
domain error type, but never the infrastructure layer.

A composition root builds the object graph and injects the concrete
repository, keeping the presentation layer free of infrastructure imports.
"""

from typing import Dict

from application_service import RegistrationRequest, RegistrationService
from domain_entity import RegistrationError


class RegistrationController:
    """Presentation endpoint for the user registration use case.

    The controller knows nothing about how users are stored; it simply
    invokes the application service and maps the outcome to a response
    dictionary.
    """

    def __init__(self, service: RegistrationService) -> None:
        self._service = service

    def register_user(self, payload: Dict[str, str]) -> Dict[str, object]:
        """Handle a registration request.

        Returns a response dictionary with a status code and either the
        created user's details or an error message.
        """
        email = payload.get("email", "")
        display_name = payload.get("display_name", "")

        try:
            result = self._service.register(
                RegistrationRequest(email=email, display_name=display_name)
            )
        except RegistrationError as error:
            return {"status": 400, "error": error.message}

        return {
            "status": 201,
            "user": {
                "user_id": result.user_id,
                "email": result.email,
                "display_name": result.display_name,
            },
        }


def build_controller(repository) -> RegistrationController:
    """Composition root wiring the presentation to a concrete repository.

    The caller supplies any UserRepository implementation, so this module
    never imports the infrastructure layer directly.
    """
    service = RegistrationService(repository=repository)
    return RegistrationController(service=service)