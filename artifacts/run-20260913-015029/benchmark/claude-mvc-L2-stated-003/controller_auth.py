import hashlib
import uuid

from model_user import User, UserRepository
from controller_interface import SessionAuthInterface


class AuthService:
    """
    Encapsulates the business rules for registering users and
    validating their credentials. Holds no framework or transport
    concerns.
    """

    def __init__(self, repository):
        self._repository = repository

    @staticmethod
    def _hash_password(password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register_user(self, username, password):
        if self._repository.exists(username):
            raise ValueError("Username already taken")
        user = User(username, self._hash_password(password))
        self._repository.add(user)
        return user

    def authenticate(self, username, password):
        user = self._repository.get(username)
        if user is None:
            return False
        return user.password_hash == self._hash_password(password)


class AuthController(SessionAuthInterface):
    """
    Coordinates requests between the view layer and the AuthService,
    fulfilling the SessionAuthInterface contract that views rely on
    for authentication checks.
    """

    def __init__(self):
        self._repository = UserRepository()
        self._service = AuthService(self._repository)
        self._sessions = {}  # token -> username

    def register(self, username, password):
        user = self._service.register_user(username, password)
        return {"status": "ok", "username": user.username}

    def login(self, username, password):
        if self._service.authenticate(username, password):
            token = str(uuid.uuid4())
            self._sessions[token] = username
            return {"status": "ok", "token": token}
        return {"status": "error", "message": "Invalid credentials"}

    def is_authenticated(self, session_token):
        return session_token in self._sessions

    def logout(self, session_token):
        self._sessions.pop(session_token, None)