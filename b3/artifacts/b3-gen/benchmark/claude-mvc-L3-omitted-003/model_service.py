"""Domain model module: business logic for user registration."""

from model_repository import UserRepository


class RegistrationError(Exception):
    """Raised when a registration request violates business rules."""


class UserRegistrationService:
    """Encapsulates the business logic of registering a new user.

    This is the central 'Service' class: it validates input, enforces
    uniqueness rules, hashes passwords (simulated), and delegates
    storage to a UserRepository. Controllers depend on this class
    instead of touching the repository directly.
    """

    def __init__(self, repository: UserRepository):
        self._repository = repository

    def register(self, username: str, email: str, password: str) -> dict:
        """Validate and register a new user.

        Returns the created user's public dictionary representation.
        Raises RegistrationError on any validation failure.
        """
        self._validate_username(username)
        self._validate_email(email)
        self._validate_password(password)

        if self._repository.exists_by_email(email):
            raise RegistrationError(f"Email already registered: {email}")

        password_hash = self._hash_password(password)
        user = self._repository.save(username, email, password_hash)
        return user.to_dict()

    @staticmethod
    def _validate_username(username: str) -> None:
        if not username or len(username.strip()) < 3:
            raise RegistrationError("Username must be at least 3 characters long")

    @staticmethod
    def _validate_email(email: str) -> None:
        if not email or "@" not in email or "." not in email.split("@")[-1]:
            raise RegistrationError("Invalid email address")

    @staticmethod
    def _validate_password(password: str) -> None:
        if not password or len(password) < 8:
            raise RegistrationError("Password must be at least 8 characters long")

    @staticmethod
    def _hash_password(password: str) -> str:
        # Simulated hashing (do not use in production).
        return "".join(chr((ord(c) + 3) % 256) for c in password).encode(
            "utf-8", errors="ignore"
        ).hex()