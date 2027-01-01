"""Controller layer: composition root wiring model, controller and view."""

from model_user import UserRepository
from controller_service import AuthService
from controller_auth import AuthController
from view_auth import AuthView


class ApplicationFactory:
    """Assembles the MVC components into a working application.

    properties: none
    """

    @staticmethod
    def create_view():
        repository = UserRepository()
        service = AuthService(repository)
        controller = AuthController(service)
        return AuthView(controller)


if __name__ == "__main__":
    view = ApplicationFactory.create_view()
    print(view.handle_register("alice", "secret123"))
    print(view.handle_login("alice", "secret123"))
    print("Authenticated:", view.authenticated)
    print(view.handle_login("alice", "wrongpassword"))