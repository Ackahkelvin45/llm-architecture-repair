"""Controller layer: coordinates model objects and exposes operations to
the view layer."""

import hashlib

from model_user import User, UserRepository
from model_session import SessionStore
from controller_interface import SessionChecker


class AuthenticationService:
    """Business logic for registering and authenticating users."""

    def __init__(self, user_repository):
        self._user_repository = user_repository

    def _hash(self, password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register(self, username, password):
        if self._user_repository.exists(username):
            raise ValueError("username already taken")
        user = User(username, self._hash(password))
        self._user_repository.add(user)
        return user

    def verify_credentials(self, username, password):
        user = self._user_repository.get(username)
        if user is None:
            return False
        return user.password_hash == self._hash(password)


class AuthController(SessionChecker):
    """Coordinates authentication requests for the view layer and
    implements the SessionChecker interface used by authenticated views."""

    def __init__(self, auth_service, session_store):
        self._auth_service = auth_service
        self._session_store = session_store

    def register_user(self, username, password):
        user = self._auth_service.register(username, password)
        return user.username

    def login(self, username, password):
        if not self._auth_service.verify_credentials(username, password):
            return None
        session = self._session_store.create(username)
        return session.session_id

    def logout(self, session_id):
        self._session_store.invalidate(session_id)

    def is_authenticated(self, session_id):
        return self._session_store.get(session_id) is not None

    def current_username(self, session_id):
        session = self._session_store.get(session_id)
        return session.username if session else None