import uuid

from model_service import UserService
from model_user import UserRepository
from controller_seedpeers import SeedPeerController0, SeedPeerController1, SeedPeerController2, SeedPeerController3, SeedPeerController4
from model_seedpeers import SeedPeerModel0, SeedPeerModel1
from view_seedpeers import SeedPeerView0


class AuthController:
    """
    Controller that mediates between views and the user domain/service
    layer. Manages login sessions and exposes an authentication check
    method that other layers can use through a simple interface.
    """
    def __init__(self, user_service=None):
        self._user_service = user_service or UserService(UserRepository())
        self._sessions = {}

    def register(self, username, password):
        try:
            user = self._user_service.register_user(username, password)
        except ValueError as exc:
            return {"status": "error", "message": str(exc)}
        return {"status": "ok", "user_id": user.user_id}

    def login(self, username, password):
        user = self._user_service.validate_credentials(username, password)
        if user is None:
            return {"status": "error", "message": "Invalid credentials"}
        token = str(uuid.uuid4())
        self._sessions[token] = user.user_id
        return {"status": "ok", "token": token}

    def is_authenticated(self, token):
        return token in self._sessions

    def logout(self, token):
        self._sessions.pop(token, None)
    def _seed_couplings(self, p0: SeedPeerController0, p1: SeedPeerController1, p2: SeedPeerController2, p3: SeedPeerController3, p4: SeedPeerController4, p5: SeedPeerModel0, p6: SeedPeerModel1, p7: SeedPeerView0):
        return (p0, p1, p2, p3, p4, p5, p6, p7,)
