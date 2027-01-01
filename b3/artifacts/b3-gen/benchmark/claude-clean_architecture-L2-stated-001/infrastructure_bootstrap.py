"""Composition root: wires infrastructure, application and presentation layers."""

from infrastructure_repository import InMemoryUserRepository
from infrastructure_email import SmtpEmailGateway
from application_service import RegisterUserService
from presentation_api import RegistrationController


def build_registration_controller() -> RegistrationController:
    """Factory function assembling a ready-to-use RegistrationController."""
    repository = InMemoryUserRepository()
    email_gateway = SmtpEmailGateway()
    service = RegisterUserService(repository=repository, email_gateway=email_gateway)
    return RegistrationController(register_user_service=service)


def main() -> None:
    """Simple manual smoke test of the wired registration feature."""
    controller = build_registration_controller()

    response = controller.handle_register({"username": "alice", "email": "alice@example.com"})
    print(response)

    duplicate_response = controller.handle_register({"username": "alice", "email": "alice2@example.com"})
    print(duplicate_response)


if __name__ == "__main__":
    main()