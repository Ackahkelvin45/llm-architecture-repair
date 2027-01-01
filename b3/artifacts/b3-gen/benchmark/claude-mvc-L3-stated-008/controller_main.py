from model_service import UserService
from controller_auth import AuthController
from view_auth import AuthView


def compose():
    """Factory function that wires together the model, view and
    controller layers for the user-registration feature.
    """
    service = UserService()
    controller = AuthController(service)
    view = AuthView(controller)
    return controller, view


def main():
    controller, view = compose()

    print(controller.handle_register(view, "alice", "secret123"))
    print(controller.handle_register(view, "alice", "secret123"))

    message, token = controller.handle_login(view, "alice", "secret123")
    print(message)

    print(controller.handle_protected_request(view, token))
    print(controller.handle_protected_request(view, "invalid-token"))


if __name__ == "__main__":
    main()