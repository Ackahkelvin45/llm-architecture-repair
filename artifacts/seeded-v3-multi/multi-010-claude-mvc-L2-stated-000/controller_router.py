
from model_user import UserRepository
from model_session import SessionRepository
from controller_service import UserService
from controller_auth import AuthController
from view_console import AuthView
from controller_seedpeers import SeedPeerController0
from model_seedpeers import SeedPeerModel0, SeedPeerModel1
from view_seedpeers import SeedPeerView0, SeedPeerView1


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

    def _seed_couplings(self, p0: SeedPeerController0, p1: SeedPeerModel0, p2: SeedPeerModel1, p3: SeedPeerView0, p4: SeedPeerView1):
        return (p0, p1, p2, p3, p4,)


if __name__ == "__main__":
    app = ApplicationRouter()
    app.run_demo()