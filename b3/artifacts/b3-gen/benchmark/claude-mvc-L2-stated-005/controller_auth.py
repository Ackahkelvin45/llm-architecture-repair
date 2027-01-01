import secrets

from model_user import User, UserRepository, hash_password
from controller_interface import AuthControllerInterface


class AuthService:
    """Holds the business logic for user registration and authentication."""

    def __init__(self, repository: UserRepository):
        self._repository = repository
        self._sessions = {}

    def register_user(self, username, password):
        if self._repository.exists(username):
            raise ValueError("Username already exists")
        user = User(username, hash_password(password))
        self._repository.add(user)
        return user

    def authenticate(self, username, password):
        user = self._repository.find_by_username(username)
        if user and user.password_hash == hash_password(password):
            token = secrets.token_hex(16)
            self._sessions[token] = username
            return token
        return None

    def validate_session(self, token):
        return token in self._sessions


class AuthController(AuthControllerInterface):
    """Coordinates requests from the view layer to the AuthService."""

    def __init__(self, service: AuthService):
        self._service = service

    def register(self, username, password):
        try:
            user = self._service.register_user(username, password)
            return {"status": "ok", "username": user.username}
        except ValueError as exc:
            return {"status": "error", "message": str(exc)}

    def login(self, username, password):
        token = self._service.authenticate(username, password)
        if token:
            return {"status": "ok", "token": token}
        return {"status": "error", "message": "invalid credentials"}

    def is_authenticated(self, session_token):
        return self._service.validate_session(session_token)