"""Wiring module that assembles the authentication feature."""

from controller_auth import AuthController, AuthService
from controller_session import SessionController
from model_user_repository import UserRepository
from view_console import ConsoleView


def build_application() -> ConsoleView:
    """Create the wired-up console application."""
    repository = UserRepository()
    auth_controller = AuthController(repository)
    auth_service = AuthService(auth_controller)
    session_controller = SessionController(auth_controller)
    return ConsoleView(auth_service, session_controller.check)


if __name__ == "__main__":
    view = build_application()
    print(view.register("alice", "secret123"))
    print(view.login("alice", "secret123"))
    print("view authenticated:", view.authenticated)
    print(view.logout("alice"))
    print("view authenticated:", view.authenticated)