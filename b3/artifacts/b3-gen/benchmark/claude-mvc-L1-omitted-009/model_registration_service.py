import hashlib

from model_repository import UserRepository


class RegistrationError(Exception):
    """Raised when a registration or lookup request violates business rules."""
    pass


class RegistrationService:
    """Encapsulates the business logic required to register and retrieve users."""

    def __init__(self, repository: UserRepository):
        self._repository = repository

    def _hash_password(self, password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register(self, username, email, password):
        if not username or not email or not password:
            raise RegistrationError("Username, email and password are required.")
        if len(password) < 6:
            raise RegistrationError("Password must be at least 6 characters long.")
        if self._repository.find_by_username(username):
            raise RegistrationError(f"Username '{username}' is already taken.")
        if self._repository.find_by_email(email):
            raise RegistrationError(f"Email '{email}' is already registered.")

        password_hash = self._hash_password(password)
        user = self._repository.save(username, email, password_hash)
        return user

    def get_user(self, user_id):
        user = self._repository.get_by_id(user_id)
        if user is None:
            raise RegistrationError(f"No user found with id {user_id}.")
        return user

    def list_users(self):
        return self._repository.all_users()