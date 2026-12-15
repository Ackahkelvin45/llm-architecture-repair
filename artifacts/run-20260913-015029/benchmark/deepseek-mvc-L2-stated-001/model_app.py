"""Composition root: wires model, controller and view together."""

from controller_api import AuthController
from controller_auth import AuthenticationService
from model_session import SessionFactory
from model_store import InMemoryUserStore
from view_console import ConsoleAuthView


def build_application():
    """Construct the wired application objects."""
    store = InMemoryUserStore()
    sessions = SessionFactory()
    service = AuthenticationService(store, sessions)
    controller = AuthController(service)
    view = ConsoleAuthView(controller)
    return view, controller, service


def main() -> None:
    """Run a small demonstration of the wired system."""
    view, controller, _service = build_application()

    print(view.render_register("ada@example.com", "supersecret1"))
    print(view.render_login("ada@example.com", "supersecret1"))
    print("View reports authenticated:", view.authenticated)
    print(view.render_logout())
    print("View reports authenticated:", view.authenticated)


if __name__ == "__main__":
    main()