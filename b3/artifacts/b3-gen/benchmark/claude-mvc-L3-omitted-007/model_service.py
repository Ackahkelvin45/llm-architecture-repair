"""Business logic module implementing the user registration use case."""

from model_entity import User
from model_repository import UserRepository


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a username that is already taken."""


class InvalidRegistrationDataError(Exception):
    """Raised when the supplied registration data fails validation rules."""


class UserRegistrationService:
    """Encapsulates the business rules required to register a new user."""

    MIN_PASSWORD_LENGTH = 6

    def __init__(self, repository: UserRepository):
        self._repository = repository

    def register(self, username: str, email: str, raw_password: str) -> User:
        """Validate input, enforce uniqueness, and persist a new User."""
        self._validate(username, email, raw_password)

        if self._repository.exists(username):
            raise UserAlreadyExistsError(
                f"Username '{username}' is already registered."
            )

        user = User.create(username, email, raw_password)
        self._repository.add(user)
        return user

    def authenticate(self, username: str, raw_password: str) -> bool:
        """Return True if the given credentials match a stored user."""
        user = self._repository.get_by_username(username)
        if user is None:
            return False
        return user.verify_password(raw_password)

    def _validate(self, username: str, email: str, raw_password: str) -> None:
        """Internal helper enforcing basic field validation rules."""
        if not username or not username.strip():
            raise InvalidRegistrationDataError("Username must not be empty.")
        if not email or "@" not in email:
            raise InvalidRegistrationDataError("A valid email address is required.")
        if not raw_password or len(raw_password) < self.MIN_PASSWORD_LENGTH:
            raise InvalidRegistrationDataError(
                f"Password must be at least {self.MIN_PASSWORD_LENGTH} characters."
            )