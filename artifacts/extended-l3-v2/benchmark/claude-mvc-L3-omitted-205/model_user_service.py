import hashlib

from model_repository import UserRepository
from model_validators import UserRegistrationValidator
from model_exceptions import ValidationError


class UserService:
    """Holds the business logic for registering and retrieving users."""

    def __init__(self, user_repository: UserRepository, validator: UserRegistrationValidator = None):
        self._repo = user_repository
        self._validator = validator or UserRegistrationValidator()

    def register_user(self, username, email, password):
        self._validator.validate(username, email, password)
        if self._repo.find_by_email(email) is not None:
            raise ValidationError(f"Email {email} is already registered")
        password_hash = self._hash_password(password)
        return self._repo.add(username, email, password_hash)

    def get_user(self, user_id):
        return self._repo.get(user_id)

    @staticmethod
    def _hash_password(password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()