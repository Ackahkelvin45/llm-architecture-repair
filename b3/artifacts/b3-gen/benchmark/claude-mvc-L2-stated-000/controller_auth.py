import hashlib
import secrets

from model_user import User, UserRepository
from view_console import SessionPort


class AuthService:
    """Holds the core business logic for registering and authenticating users.
    properties: None
    """

    def __init__(self, user_repository: UserRepository):
        self._repo = user_repository

    def _hash_password(self, password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register_user(self, username, password):
        if self._repo.exists(username):
            return {"success": False, "error": "username already exists"}
        user = User(username, self._hash_password(password))
        self._repo.add(user)
        return {"success": True}

    def authenticate(self, username, password):
        user = self._repo.find_by_username(username)
        if user is None:
            return {"success": False, "error": "no such user"}
        if user.password_hash != self._hash_password(password):
            return {"success": False, "error": "invalid credentials"}
        return {"success": True}


class AuthController(SessionPort):
    """Coordinates use-cases between the view and the AuthService, and
    manages simple token-based sessions implementing the SessionPort
    interface expected by views.
    properties: None
    """

    def __init__(self, auth_service: AuthService):
        self._service = auth_service
        self._sessions = {}

    def register(self, username, password):
        return self._service.register_user(username, password)

    def login(self, username, password):
        result = self._service.authenticate(username, password)
        if result.get("success"):
            token = secrets.token_hex(16)
            self._sessions[token] = username
            return {"success": True, "token": token}
        return result

    def is_authenticated(self, token):
        return token in self._sessions