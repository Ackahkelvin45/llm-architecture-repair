"""Application core: business logic orchestrating domain and ports.

This module implements the primary use case (user registration) and depends
only on the abstract ports, never on concrete adapters. It represents the
"driving" side entry point of the hexagon (the application service).
"""

import hashlib

from core_domain import User, DuplicateUserError
from ports_repository import UserRepositoryPort
from ports_notifier import NotifierPort


class UserRegistrationService:
    """Core business service responsible for registering new users.

    It coordinates domain rules, persistence (via UserRepositoryPort) and
    notification (via NotifierPort) without knowing their concrete
    implementations, achieving full decoupling as required by the
    Hexagonal Architecture pattern.
    """

    def __init__(self, repository: UserRepositoryPort, notifier: NotifierPort):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, username: str, email: str, plain_password: str) -> User:
        """Register a new user, enforcing uniqueness and notifying them."""
        existing = self._repository.find_by_email(email)
        if existing is not None:
            raise DuplicateUserError(f"User with email {email} already exists")

        password_hash = self._hash_password(plain_password)
        user = User(username=username, email=email, password_hash=password_hash)

        self._repository.save(user)
        self._notifier.notify_registration(email=email, username=username)
        return user

    def list_users(self):
        """Return all registered users."""
        return list(self._repository.all_users())

    @staticmethod
    def _hash_password(plain_password: str) -> str:
        return hashlib.sha256(plain_password.encode("utf-8")).hexdigest()