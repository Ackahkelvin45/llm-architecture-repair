"""Business logic module for registering and authenticating users."""

import hashlib

from model_repository import UserRepository
from model_user import User


class AuthenticationService:
    """Holds the business rules for user registration and authentication.

    properties: repository
    """

    def __init__(self, repository=None):
        self.repository = repository or UserRepository()

    def register(self, username, password):
        if self.repository.exists(username):
            raise ValueError(f"User '{username}' already exists")
        password_hash = self._hash(password)
        user = User(username, password_hash)
        self.repository.add(user)
        return user

    def authenticate(self, username, password):
        user = self.repository.get(username)
        if user is None:
            return False
        return user.password_hash == self._hash(password)

    @staticmethod
    def _hash(password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()