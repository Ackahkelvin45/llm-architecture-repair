"""Controller layer: authentication and session orchestration."""

from __future__ import annotations

from typing import Dict, Optional

from model_user import User, UserRepository


class AuthService:
    """Business logic for registration, login, and session state."""

    def __init__(self, repository: UserRepository) -> None:
        self._repository = repository
        self._sessions: Dict[str, str] = {}

    def register(self, username: str, password: str) -> User:
        """Register a new user, rejecting duplicates and weak input."""
        if not username or not password:
            raise ValueError("username and password are required")
        if len(password) < 6:
            raise ValueError("password must be at least 6 characters")
        if self._repository.find(username) is not None:
            raise ValueError(f"user '{username}' already exists")
        return self._repository.add(username, password)

    def login(self, username: str, password: str) -> str:
        """Authenticate a user and return a session token."""
        user = self._repository.find(username)
        if user is None or not user.verify_password(password):
            raise PermissionError("invalid credentials")
        token = f"session-{username}-{id(user)}"
        user.mark_authenticated()
        self._sessions[token] = username
        return token

    def logout(self, token: str) -> bool:
        """Drop a session token, clearing the user's authenticated flag."""
        username = self._sessions.pop(token, None)
        if username is None:
            return False
        user = self._repository.find(username)
        if user is not None:
            user.clear_authentication()
        return True

    def current_user(self, token: str) -> Optional[User]:
        """Resolve the user bound to a session token."""
        username = self._sessions.get(token)
        if username is None:
            return None
        return self._repository.find(username)

    def is_authenticated(self, token: str) -> bool:
        """Report whether a token maps to an authenticated session."""
        user = self.current_user(token)
        return user is not None and user.is_authenticated


class AuthController:
    """Thin controller bridging views and the AuthService."""

    def __init__(self, service: AuthService) -> None:
        self._service = service

    def handle_register(self, username: str, password: str) -> dict:
        """Process a registration request into a response payload."""
        try:
            user = self._service.register(username, password)
            return {"ok": True, "username": user.username}
        except ValueError as exc:
            return {"ok": False, "error": str(exc)}

    def handle_login(self, username: str, password: str) -> dict:
        """Process a login request into a response payload."""
        try:
            token = self._service.login(username, password)
            return {"ok": True, "token": token}
        except PermissionError as exc:
            return {"ok": False, "error": str(exc)}

    def handle_logout(self, token: str) -> dict:
        """Process a logout request into a response payload."""
        return {"ok": self._service.logout(token)}

    def handle_whoami(self, token: str) -> dict:
        """Report the authenticated identity for a token."""
        if not self._service.is_authenticated(token):
            return {"ok": False, "error": "not authenticated"}
        user = self._service.current_user(token)
        return {"ok": True, "username": user.username if user else None}

    def check_session(self, token: str) -> bool:
        """Controller-owned session check exposed to view code."""
        return self._service.is_authenticated(token)