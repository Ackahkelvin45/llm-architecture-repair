"""Composition root bridging the controller into the view's interface.

This wiring module holds only factory functions; it contains no business
behaviour of its own.
"""

from controller_auth import AuthenticationController
from controller_interface import AuthControllerInterface
from model_password import PasswordHasher
from model_user import UserRepository
from view_console import ConsoleAuthView


def build_repository() -> UserRepository:
    """Create the in-memory user repository."""
    return UserRepository()


def build_hasher() -> PasswordHasher:
    """Create the password hasher."""
    return PasswordHasher()


def build_view(controller: AuthControllerInterface) -> ConsoleAuthView:
    """Create the view bound to the supplied controller interface."""
    return ConsoleAuthView(controller)


def build_application() -> tuple[ConsoleAuthView, AuthenticationController]:
    """Wire the model, controller, and view together."""
    repository = build_repository()
    hasher = build_hasher()
    service = __import__("controller_auth").AuthenticationService(repository, hasher)
    controller = AuthenticationController(service)
    view = build_view(controller)
    return view, controller


if __name__ == "__main__":
    view, controller = build_application()
    view.show_register("alice", "secret123")
    view.show_login("alice", "secret123")
    view.show_session()
    view.show_logout()
    view.show_session()