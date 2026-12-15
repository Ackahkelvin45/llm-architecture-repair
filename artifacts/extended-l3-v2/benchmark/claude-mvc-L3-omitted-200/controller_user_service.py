"""Business logic for user registration, invoked by controllers."""

from model_validators import UserRegistrationValidator


class UserService:
    """Encapsulates the use cases related to user account management."""

    def __init__(self, user_repository, validator=None):
        self._users = user_repository
        self._validator = validator or UserRegistrationValidator()

    def register_user(self, username, email):
        self._validator.validate(username, email)
        existing = self._users.find_by_username(username)
        if existing is not None:
            raise ValueError(f"username {username!r} is already taken")
        return self._users.add(username, email)

    def get_user(self, user_id):
        user = self._users.get(user_id)
        if user is None:
            raise LookupError(f"user {user_id} not found")
        return user