"""Composition root: wires domain, application, infrastructure and
presentation components together. This module intentionally sits outside
the strict inward-dependency rules since its sole purpose is assembly."""

from infrastructure_adapters import InMemoryUserRepository, ConsoleEmailGateway
from application_service import RegistrationService
from presentation_api import RegistrationController


class RegistrationCompositionRoot:
    """Factory that assembles a ready-to-use RegistrationController.

    Holds only factory logic, no business behaviour of its own.
    """

    @staticmethod
    def build_controller() -> RegistrationController:
        """Create and wire all collaborators for the registration feature."""
        repository = InMemoryUserRepository()
        notifier = ConsoleEmailGateway()
        service = RegistrationService(repository, notifier)
        return RegistrationController(service)


if __name__ == "__main__":
    controller = RegistrationCompositionRoot.build_controller()
    response = controller.handle_register({"email": "a@b.com", "name": "Ada"})
    print(response)
    duplicate_response = controller.handle_register({"email": "a@b.com", "name": "Ada"})
    print(duplicate_response)