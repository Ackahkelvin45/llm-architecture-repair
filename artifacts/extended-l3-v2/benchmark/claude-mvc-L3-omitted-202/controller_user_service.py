"""Business logic layer for user registration and lookup."""

from model_validators import RegistrationValidator
from model_exceptions import ValidationError


class UserService:
    """Holds the business logic for registering and retrieving users."""

    def __init__(self, user_repository, validator=None):
        self._repo = user_repository
        self._validator = validator or RegistrationValidator()

    def register(self, username, email):
        self._validator.validate(username, email)
        existing = self._repo.find_by_username(username)
        if existing:
            raise ValidationError(f"username '{username}' already taken")
        return self._repo.add(username, email)

    def get_user(self, user_id):
        return self._repo.get(user_id)