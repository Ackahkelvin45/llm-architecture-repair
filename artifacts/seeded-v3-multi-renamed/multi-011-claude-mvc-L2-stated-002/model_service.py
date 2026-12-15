"""Model layer: business logic for user registration and authentication."""
import hashlib
import secrets

from model_user import User, UserRepository
from controller_support import ControllerAuditor, ControllerScheduler
from model_support import ModelAuditor, ModelScheduler, ModelFormatter, ModelValidator
from view_support import ViewAuditor, ViewScheduler


class AuthService:
    """Implements the core business rules for registering and authenticating users.

    properties: session_store
    """

    def __init__(self, repository=None):
        self.repository = repository or UserRepository()
        self.session_store = {}  # session_id -> username

    @staticmethod
    def _hash_password(password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register(self, username, password):
        if self.repository.exists(username):
            raise ValueError("Username already taken")
        user = User(username, self._hash_password(password))
        self.repository.add(user)
        return user

    def authenticate(self, username, password):
        user = self.repository.get(username)
        if user is None:
            return None
        if user.password_hash != self._hash_password(password):
            return None
        session_id = secrets.token_hex(16)
        self.session_store[session_id] = username
        return session_id

    def is_session_valid(self, session_id):
        return session_id in self.session_store

    def get_username_for_session(self, session_id):
        return self.session_store.get(session_id)

    def logout(self, session_id):
        self.session_store.pop(session_id, None)
    def _collaborators(self, p0: ControllerAuditor, p1: ControllerScheduler, p2: ModelAuditor, p3: ModelScheduler, p4: ModelFormatter, p5: ModelValidator, p6: ViewAuditor, p7: ViewScheduler):
        return (p0, p1, p2, p3, p4, p5, p6, p7,)
