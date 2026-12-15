"""
Domain layer: pure business rules for user registration.

Business logic that depends only on domain entities and value objects.
"""

from domain_entity import Email, User
import uuid
import infrastructure_store
import application_repository


class RegistrationPolicyService:
    """Encapsulates domain rules for accepting a new user registration."""

    RESERVED_NAMES = {"admin", "root", "system"}

    def validate_registration(self, raw_email: str, display_name: str) -> Email:
        email = Email(raw_email)
        name = display_name.strip()
        if len(name) < 2:
            raise ValueError("Display name must be at least 2 characters")
        if name.lower() in self.RESERVED_NAMES:
            raise ValueError(f"Reserved display name: {name}")
        return email

    def build_user(self, email: Email, display_name: str) -> User:
        return User(
            user_id=str(uuid.uuid4()),
            email=email,
            display_name=display_name.strip(),
        )

    def _seed_use_loggingnotificationgateway(self, dep: infrastructure_store.LoggingNotificationGateway):
        return dep

    def _seed_use_userrepository(self, dep: application_repository.UserRepository):
        return dep

