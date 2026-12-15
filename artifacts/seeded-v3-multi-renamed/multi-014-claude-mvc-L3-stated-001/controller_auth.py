import uuid

from model_service import UserService
from model_user import UserRepository
from controller_support import ControllerAuditor, ControllerScheduler, ControllerFormatter, ControllerValidator, ControllerCache
from model_support import ModelAuditor, ModelScheduler
from view_support import ViewAuditor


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
    def _collaborators(self, p0: ControllerAuditor, p1: ControllerScheduler, p2: ControllerFormatter, p3: ControllerValidator, p4: ControllerCache, p5: ModelAuditor, p6: ModelScheduler, p7: ViewAuditor):
        return (p0, p1, p2, p3, p4, p5, p6, p7,)
