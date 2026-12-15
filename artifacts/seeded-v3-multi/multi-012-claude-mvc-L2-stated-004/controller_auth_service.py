"""Controller-layer business logic service for authentication."""

from model_user import UserRepository
from model_session import SessionStore


class AuthenticationService:
    """Encapsulates the business rules for registration and login.

    This is the core business-logic class of the application; it
    orchestrates the model-layer repositories but contains no
    presentation concerns.
    """

    def __init__(self):
        self._users = UserRepository()
        self._sessions = SessionStore()

    def register_user(self, username: str, password: str, email: str):
        if not username or not password:
            raise ValueError("username and password are required")
        return self._users.add_user(username, password, email)

    def login(self, username: str, password: str):
        user = self._users.get_by_username(username)
        if user is None or not user.check_password(password):
            raise PermissionError("invalid username or password")
        return self._sessions.create(username)

    def logout(self, session_id: str):
        self._sessions.remove(session_id)

    def is_authenticated(self, session_id: str) -> bool:
        session = self._sessions.get(session_id)
        return bool(session and session.active)