
from model_user import UserRepository
from model_session import SessionRepository
from controller_service import UserService
from controller_auth import AuthController
from view_console import AuthView


class ApplicationRouter:
    """Composition root that wires the model, controller and view layers
    together and drives a small demo of the registration/login feature.
    """

    def __init__(self):
        user_repo = UserRepository()
        session_repo = SessionRepository()
        service = UserService(user_repo, session_repo)
        self.controller = AuthController(service)
        self.view = AuthView(self.controller)

    def run_demo(self):
        self.view.register("alice", "secret123")
        self.view.login("alice", "wrongpass")
        self.view.login("alice", "secret123")
        self.view.show_status()
        self.view.logout()
        self.view.show_status()


if __name__ == "__main__":
    app = ApplicationRouter()
    app.run_demo()