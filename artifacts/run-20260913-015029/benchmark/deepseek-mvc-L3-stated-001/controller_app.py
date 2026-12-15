"""Composition root that wires models, services, and the view together."""

from model_user import UserStore
from model_session import SessionStore
from controller_auth import AuthService, AuthController
from view_console import ConsoleView


def build_application() -> ConsoleView:
    """Construct the wired application and return the view."""
    service = AuthService(UserStore(), SessionStore())
    return ConsoleView(AuthController(service))


def main() -> None:
    """Run a short demonstration of the authentication feature."""
    view = build_application()
    view.register("alice", "secret")
    view.register("alice", "secret")
    view.login("alice", "wrong")
    view.login("alice", "secret")
    view.refresh("alice")
    view.logout("alice")
    view.refresh("alice")


if __name__ == "__main__":
    main()