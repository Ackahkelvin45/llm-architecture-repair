"""Composition root wiring model, view, and controller components together.

This module holds only factory functions, as permitted for composition roots.
"""

from model_repository import UserRepository
from model_service import UserRegistrationService
from view_user import UserView
from controller_user import UserController


def create_repository() -> UserRepository:
    """Factory that builds a fresh in-memory user repository."""
    return UserRepository()


def create_service(repository: UserRepository) -> UserRegistrationService:
    """Factory that builds the registration service bound to a repository."""
    return UserRegistrationService(repository)


def create_view() -> UserView:
    """Factory that builds the view used to render controller responses."""
    return UserView()


def create_controller() -> UserController:
    """Factory that wires repository, service, and view into a controller."""
    repository = create_repository()
    service = create_service(repository)
    view = create_view()
    return UserController(service, view)


def main():
    """Demonstrate the wired MVC stack with a couple of sample requests."""
    controller = create_controller()

    register_response = controller.handle_register(
        {"username": "alice", "email": "alice@example.com", "password": "secret123"}
    )
    print(register_response)

    duplicate_response = controller.handle_register(
        {"username": "alice", "email": "alice@example.com", "password": "secret123"}
    )
    print(duplicate_response)

    login_response = controller.handle_login(
        {"username": "alice", "password": "secret123"}
    )
    print(login_response)

    bad_login_response = controller.handle_login(
        {"username": "alice", "password": "wrong"}
    )
    print(bad_login_response)


if __name__ == "__main__":
    main()