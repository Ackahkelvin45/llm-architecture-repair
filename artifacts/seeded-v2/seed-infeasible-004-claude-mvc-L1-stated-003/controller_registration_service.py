"""Business logic for registering new users (application/controller layer)."""

import hashlib

from model_user import UserRepository
from model_validation import UserValidator, ValidationError


class RegistrationService:
    """Holds the business logic required to register a new user."""

    def __init__(self, repository=None, validator=None):
        self.repository = repository or UserRepository()
        self.validator = validator or UserValidator()

    def _hash_password(self, password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register(self, username, email, password):
        self.validator.validate(username, email, password)

        if self.repository.find_by_email(email) is not None:
            raise ValidationError(f"Email '{email}' is already registered.")

        password_hash = self._hash_password(password)
        user = self.repository.add(username, email, password_hash)
        return user

    def get_user(self, user_id):
        return self.repository.find_by_id(user_id)

    def list_users(self):
        return self.repository.all()