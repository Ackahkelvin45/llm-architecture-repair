"""Business logic for user registration.

This is the *model* layer's service. It orchestrates domain rules and
uses the repository abstraction. It must not import the controller or
the view.
"""

from model_entities import RegistrationResult, User
from model_repository import UserRepository


class RegistrationService:
    """Handles the business rules for registering a new user.

    The service validates uniqueness constraints, hashes the password
    (using a trivial, dependency-free scheme) and activates the user.
    """

    def __init__(self, repository: UserRepository):
        self._repository = repository

    @staticmethod
    def _hash_password(password):
        if not isinstance(password, str) or len(password) < 6:
            raise ValueError("password must be at least 6 characters")
        # Educational, non-cryptographic hash. Plain Python only.
        return "h:" + str(sum(ord(c) * (i + 1) for i, c in enumerate(password)))

    def register(self, username, email, password):
        """Register a user and return a :class:`RegistrationResult`."""
        try:
            user = User(username=username, email=email)
        except ValueError as exc:
            return RegistrationResult(False, message=str(exc))

        if self._repository.find_by_username(user.username):
            return RegistrationResult(False, message="username already taken")
        if self._repository.find_by_email(user.email):
            return RegistrationResult(False, message="email already registered")

        try:
            user.password_hash = self._hash_password(password)
        except ValueError as exc:
            return RegistrationResult(False, message=str(exc))

        user.activate()
        self._repository.save(user)
        return RegistrationResult(True, user=user, message="registration successful")