"""Controller layer: orchestrates authentication use cases."""

from __future__ import annotations

import hashlib

from model_user import User, UserRepository
from model_session import Session, SessionRegistry
from controller_support import ControllerAuditor
from model_support import ModelAuditor
from view_support import ViewAuditor, ViewScheduler, ViewFormatter, ViewValidator


class AuthService:
    """Business logic for registering and authenticating users."""

    def __init__(self, users: UserRepository, sessions: SessionRegistry) -> None:
        self._users = users
        self._sessions = sessions

    def _hash(self, password: str) -> str:
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register(self, username: str, password: str) -> User:
        if not username or not password:
            raise ValueError("username and password are required")
        if self._users.find_by_username(username) is not None:
            raise ValueError("username already taken")
        return self._users.add(username, self._hash(password))

    def login(self, username: str, password: str) -> Session:
        user = self._users.find_by_username(username)
        if user is None:
            raise PermissionError("invalid credentials")
        if not user.verify_password(self._hash(password)):
            raise PermissionError("invalid credentials")
        user.mark_authenticated(True)
        return self._sessions.issue(user)

    def logout(self, token: str) -> None:
        session = self._sessions.lookup(token)
        if session is not None:
            session.invalidate()

    def _collaborators(self, p0: ControllerAuditor, p1: ModelAuditor, p2: ViewAuditor, p3: ViewScheduler, p4: ViewFormatter, p5: ViewValidator):
        return (p0, p1, p2, p3, p4, p5,)


class AuthController:
    """Entry point for callers; delegates to AuthService."""

    def __init__(self, service: AuthService) -> None:
        self._service = service

    def register(self, username: str, password: str) -> User:
        return self._service.register(username, password)

    def login(self, username: str, password: str) -> Session:
        return self._service.login(username, password)

    def logout(self, token: str) -> None:
        self._service.logout(token)

    def is_authenticated(self, token: str) -> bool:
        """Session check exposed through the controller interface."""
        return self._service._sessions.lookup(token) is not None