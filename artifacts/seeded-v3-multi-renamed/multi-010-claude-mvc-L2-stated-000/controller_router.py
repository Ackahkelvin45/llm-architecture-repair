
from model_user import UserRepository
from model_session import SessionRepository
from controller_service import UserService
from controller_auth import AuthController
from view_console import AuthView
from controller_support import ControllerAuditor
from model_support import ModelAuditor, ModelScheduler
from view_support import ViewAuditor, ViewScheduler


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

    def _collaborators(self, p0: ControllerAuditor, p1: ModelAuditor, p2: ModelScheduler, p3: ViewAuditor, p4: ViewScheduler):
        return (p0, p1, p2, p3, p4,)


if __name__ == "__main__":
    app = ApplicationRouter()
    app.run_demo()