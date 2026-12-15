"""Domain layer: core entities and business rules, free of outer concerns."""
import uuid


class ValidationError(Exception):
    """Raised when domain invariants about user input are violated."""


class DuplicateUserError(Exception):
    """Raised when attempting to register an email that already exists."""


class User:
    """A registered user of the system."""

    def __init__(
        self,
        user_id: str,
        email: str,
        full_name: str,
        password_hash: str,
    ) -> None:
        """Create a user, enforcing core invariants."""
        if not user_id:
            raise ValidationError("user_id is required.")
        if "@" not in email:
            raise ValidationError("A valid email address is required.")
        if not full_name.strip():
            raise ValidationError("Full name is required.")
        if not password_hash:
            raise ValidationError("password_hash is required.")

        self.user_id = user_id
        self.email = email
        self.full_name = full_name
        self._password_hash = password_hash

    @staticmethod
    def new_id() -> str:
        """Generate a fresh unique identifier for a user."""
        return uuid.uuid4().hex

    def verify_password(self, provided_hash: str) -> bool:
        """Check a supplied password hash against the stored one."""
        return provided_hash == self._password_hash

    def __repr__(self) -> str:
        """Developer-friendly representation without secrets."""
        return f"<User id={self.user_id!r} email={self.email!r}>"