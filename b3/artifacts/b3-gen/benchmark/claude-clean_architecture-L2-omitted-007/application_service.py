"""Application layer: use-case orchestration and business logic.

The RegistrationService coordinates domain entities and ports to
implement the "register a new user" use case. It knows nothing about
HTTP, databases, or any concrete technology.
"""

from domain_entity import User, EmailAlreadyUsedError, InvalidUserDataError
from application_ports import UserRepositoryPort, PasswordHasherPort


class RegistrationResult:
    """Simple value object describing the outcome of a registration attempt."""

    def __init__(self, success, user=None, error_message=None):
        self.success = success
        self.user = user
        self.error_message = error_message


class RegistrationService:
    """Holds the business logic for registering new users.

    Depends only on abstract ports, never on concrete infrastructure
    classes, keeping the use case testable and framework-agnostic.
    """

    def __init__(self, user_repository: UserRepositoryPort, password_hasher: PasswordHasherPort):
        self._user_repository = user_repository
        self._password_hasher = password_hasher

    def register_user(self, username, email, raw_password):
        """Register a new user, enforcing uniqueness and validity rules.

        Returns a RegistrationResult describing success or failure.
        """
        try:
            existing = self._user_repository.find_by_email(email)
            if existing is not None:
                raise EmailAlreadyUsedError(f"Email '{email}' is already registered.")

            password_hash = self._password_hasher.hash(raw_password)
            user_id = self._user_repository.next_id()

            user = User(
                user_id=user_id,
                username=username,
                email=email,
                password_hash=password_hash,
            )
            saved_user = self._user_repository.save(user)
            return RegistrationResult(success=True, user=saved_user)

        except (InvalidUserDataError, EmailAlreadyUsedError) as exc:
            return RegistrationResult(success=False, error_message=str(exc))