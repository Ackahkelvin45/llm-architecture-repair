"""Composition root wiring the model, controller and view together."""

from controller_http import RegistrationController
from controller_service import RegistrationService
from model_entity import UserValidator
from model_hasher import PasswordHasher
from model_repository import InMemoryUserRepository
from view_cli import CliView


def build_view() -> CliView:
    """Construct the fully wired view for the registration feature."""
    repository = InMemoryUserRepository()
    service = RegistrationService(
        repository=repository,
        validator=UserValidator(),
        hasher=PasswordHasher(),
    )
    controller = RegistrationController(service)
    return CliView(controller)


if __name__ == "__main__":
    view = build_view()
    view.run({"username": "alice", "email": "alice@example.com", "password": "s3cretpass"})
    view.run({"username": "alice", "email": "other@example.com", "password": "s3cretpass"})