"""Application layer: orchestrates the user registration use case."""
from domain_entity import User, ValidationError, DuplicateUserError


class UserRepository:
    """Abstract persistence gateway for users (dependency inversion port).

    The application layer depends only on this abstraction; concrete
    implementations live in the infrastructure layer.
    """

    def find_by_email(self, email: str) -> User | None:
        """Return an existing user with the given email, else None."""
        raise NotImplementedError

    def save(self, user: User) -> None:
        """Persist a new user."""
        raise NotImplementedError


class PasswordHasher:
    """Abstract password hashing port."""

    def hash(self, raw_password: str) -> str:
        """Return a non-reversible hash of the raw password."""
        raise NotImplementedError


class RegistrationService:
    """Business logic for registering a new user."""

    MIN_PASSWORD_LENGTH = 8

    def __init__(self, repository: UserRepository, hasher: PasswordHasher) -> None:
        """Inject the persistence and hashing ports."""
        self._repository = repository
        self._hasher = hasher

    def register_user(self, email: str, full_name: str, password: str) -> User:
        """Validate input, enforce uniqueness, and persist a new user."""
        normalized_email = email.strip().lower()
        normalized_name = full_name.strip()

        if "@" not in normalized_email:
            raise ValidationError("A valid email address is required.")
        if not normalized_name:
            raise ValidationError("Full name is required.")
        if len(password) < self.MIN_PASSWORD_LENGTH:
            raise ValidationError(
                f"Password must be at least {self.MIN_PASSWORD_LENGTH} characters."
            )

        if self._repository.find_by_email(normalized_email) is not None:
            raise DuplicateUserError(f"User with email {normalized_email} exists.")

        user = User(
            user_id=User.new_id(),
            email=normalized_email,
            full_name=normalized_name,
            password_hash=self._hasher.hash(password),
        )
        self._repository.save(user)
        return user