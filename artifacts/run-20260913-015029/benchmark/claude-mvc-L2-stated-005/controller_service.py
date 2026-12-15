"""Controller layer: business logic services for authentication."""
import uuid

from model_user import UserRepository, User


class AuthService:
    """Encapsulates business rules for user registration and login."""

    def __init__(self, repository=None):
        self.repository = repository or UserRepository()
        self._sessions = {}

    def register(self, username, password):
        if self.repository.exists(username):
            raise ValueError("Username already taken")
        password_hash = UserRepository.hash_password(password)
        user = User(username, password_hash)
        self.repository.add(user)
        return user

    def authenticate(self, username, password):
        user = self.repository.get(username)
        if user is None:
            return None
        if user.password_hash != UserRepository.hash_password(password):
            return None
        session_id = str(uuid.uuid4())
        self._sessions[session_id] = username
        return session_id

    def is_authenticated(self, session_id):
        return session_id in self._sessions

    def logout(self, session_id):
        self._sessions.pop(session_id, None)