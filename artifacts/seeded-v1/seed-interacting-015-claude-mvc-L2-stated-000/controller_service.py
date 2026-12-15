
import hashlib

from model_user import User, UserRepository
from model_session import Session, SessionRepository


class UserService:
    """Holds the core business logic for registration and authentication.

    properties: none
    """

    def __init__(self, user_repo: UserRepository, session_repo: SessionRepository):
        self._user_repo = user_repo
        self._session_repo = session_repo

    @staticmethod
    def _hash_password(password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register(self, username, password):
        if self._user_repo.exists(username):
            raise ValueError("Username already taken")
        user = User(username, self._hash_password(password))
        self._user_repo.add(user)
        return user

    def authenticate(self, username, password):
        user = self._user_repo.get(username)
        if user is None:
            return None
        if user.password_hash != self._hash_password(password):
            return None
        session = Session(username)
        self._session_repo.add(session)
        return session

    def is_session_valid(self, session_id):
        session = self._session_repo.get(session_id)
        return session is not None and session.authenticated

    def logout(self, session_id):
        self._session_repo.remove(session_id)