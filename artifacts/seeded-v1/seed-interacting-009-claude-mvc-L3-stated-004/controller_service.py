import hashlib

from model_user import UserRepository
from model_session import SessionStore


class UserService:
    """Holds the core business logic for registration and authentication."""

    def __init__(self):
        self.user_repo = UserRepository()
        self.session_store = SessionStore()

    def register(self, username, password):
        if self.user_repo.find_by_username(username):
            raise ValueError("Username already exists")
        password_hash = self._hash(password)
        user = self.user_repo.add(username, password_hash)
        return user

    def login(self, username, password):
        user = self.user_repo.find_by_username(username)
        if not user or user.password_hash != self._hash(password):
            raise ValueError("Invalid credentials")
        session = self.session_store.create(user.user_id)
        return session

    def check_session(self, session_id):
        return self.session_store.is_valid(session_id)

    @staticmethod
    def _hash(password):
        return hashlib.sha256(password.encode()).hexdigest()