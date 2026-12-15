import hashlib

from model_user import User
from model_session import SessionStore


class UserService:
    """
    Core business logic for user registration and authentication.
    Coordinates User entities and the SessionStore without any knowledge
    of the view or controller layers.
    """
    def __init__(self):
        self._users_by_username = {}
        self._next_id = 1
        self.session_store = SessionStore()

    @staticmethod
    def _hash_password(password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register_user(self, username, password, email):
        if username in self._users_by_username:
            raise ValueError("Username already taken")
        password_hash = self._hash_password(password)
        user = User(self._next_id, username, password_hash, email)
        self._users_by_username[username] = user
        self._next_id += 1
        return user

    def authenticate(self, username, password):
        user = self._users_by_username.get(username)
        if not user:
            return None
        password_hash = self._hash_password(password)
        if not user.check_password(password_hash):
            return None
        session = self.session_store.create_session(user.user_id)
        return session

    def is_session_valid(self, session_id):
        session = self.session_store.get_session(session_id)
        return session is not None

    def get_user_by_id(self, user_id):
        for user in self._users_by_username.values():
            if user.user_id == user_id:
                return user
        return None