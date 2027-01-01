"""Controller layer: business logic service for authentication."""

import uuid

from model_user import UserRepository


class AuthService:
    """Holds the business logic for registering and authenticating users.

    properties: none
    """

    def __init__(self, repository: UserRepository):
        self._repository = repository
        self._sessions = {}

    def register(self, username, password):
        try:
            self._repository.add_user(username, password)
            return {"success": True, "message": "User registered successfully."}
        except ValueError as exc:
            return {"success": False, "message": str(exc)}

    def login(self, username, password):
        user = self._repository.get_user(username)
        if user is None or not user.verify_password(password):
            return {"success": False, "message": "Invalid credentials."}
        token = str(uuid.uuid4())
        self._sessions[token] = username
        return {"success": True, "token": token, "message": "Login successful."}

    def is_authenticated(self, token):
        return token in self._sessions