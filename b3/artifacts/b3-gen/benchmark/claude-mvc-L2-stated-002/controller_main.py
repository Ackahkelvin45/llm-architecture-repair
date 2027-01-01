from model_user import UserRepository
from model_service import AuthService
from controller_auth import AuthController
from view_console import ConsoleView


def build_view():
    """Factory function that wires together model, controller and view layers."""
    repository = UserRepository()
    service = AuthService(repository)
    controller = AuthController(service)
    view = ConsoleView(controller)
    return view


if __name__ == "__main__":
    view = build_view()
    view.register("alice", "secret123")
    view.login("alice", "wrong-password")
    view.login("alice", "secret123")
    view.show_status()
    view.logout()
    view.show_status()