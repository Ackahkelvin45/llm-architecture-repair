"""Application core: the user registration service holding business logic."""

from typing import Optional

from core_models import RegistrationError, User
from ports_repository import UserRepository
from ports_notifier import WelcomeNotifier


class UserRegistrationService:
    """Business logic for registering new users.

    Depends only on abstract ports, never on concrete adapters.
    """

    def __init__(self, repository: UserRepository, notifier: WelcomeNotifier) -> None:
        self._repository = repository
        self._notifier = notifier

    def register(self, email: str, name: str) -> User:
        """Validate input, persist a new user and send a welcome message."""
        email = (email or "").strip().lower()
        name = (name or "").strip()

        self._validate(email, name)

        if self._repository.find_by_email(email) is not None:
            raise RegistrationError(f"Email {email} is already registered")

        user = User(user_id=self._repository.next_id(), email=email, name=name)
        saved = self._repository.save(user)
        self._notifier.send_welcome(saved)
        return saved

    def _validate(self, email: str, name: str) -> None:
        """Check that email and name satisfy basic invariants."""
        if not email or "@" not in email:
            raise RegistrationError("A valid email address is required")
        if not name:
            raise RegistrationError("A name is required")

    def find_user(self, email: str) -> Optional[User]:
        """Return a registered user by email, or None if absent."""
        return self._repository.find_by_email((email or "").strip().lower())