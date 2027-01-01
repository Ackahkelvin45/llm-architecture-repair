from model_user import UserRepository
from controller_auth import AuthService, AuthController
from view_console import ConsoleView


def build_application():
    """Composition root: wires model, controller and view layers together."""
    repo = UserRepository()
    service = AuthService(repo)
    controller = AuthController(service)
    view = ConsoleView(controller)
    return view


def main():
    view = build_application()
    view.render_register("alice", "secret123")
    view.render_login("alice", "wrongpass")
    view.render_login("alice", "secret123")
    view.render_session_status()
    print("authenticated property:", view.authenticated)


if __name__ == "__main__":
    main()