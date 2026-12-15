"""Business-logic module for user registration.

Contains `UserRegistrationService`, which coordinates validation,
password hashing and persistence through the model layer. This is the
authoritative place for registration business rules.
"""

from model_user import (
    User,
    UserRepository,
    UserValidationError,
    UserAlreadyExistsError,
)


class UserRegistrationService:
    """Encapsulates the business logic required to register a new user.

    This service is the single entry point the controller uses to
    perform registration; it does not know about HTTP, CLI, or any
    presentation concerns.
    """

    MIN_PASSWORD_LENGTH = 8

    def __init__(self, repository: UserRepository):
        self._repository = repository

    def register_user(self, username: str, email: str, password: str) -> User:
        """Validate input, hash the password and persist a new user.

        Args:
            username: Desired username.
            email: User's email address.
            password: Plain-text password (will be hashed).

        Returns:
            The newly created User instance.

        Raises:
            UserValidationError: if any input fails validation.
            UserAlreadyExistsError: if the username is already taken.
        """
        self._validate_username(username)
        self._validate_email(email)
        self._validate_password(password)

        if self._repository.exists(username):
            raise UserAlreadyExistsError(
                f"Username '{username}' is already registered."
            )

        password_hash = User.hash_password(password)
        user = User(username=username, email=email, password_hash=password_hash)
        self._repository.add(user)
        return user

    def _validate_username(self, username: str) -> None:
        if not username or len(username.strip()) < 3:
            raise UserValidationError(
                "Username must be at least 3 characters long."
            )

    def _validate_email(self, email: str) -> None:
        if not User.validate_email(email):
            raise UserValidationError(f"Invalid email address: {email!r}")

    def _validate_password(self, password: str) -> None:
        if not password or len(password) < self.MIN_PASSWORD_LENGTH:
            raise UserValidationError(
                f"Password must be at least {self.MIN_PASSWORD_LENGTH} "
                "characters long."
            )