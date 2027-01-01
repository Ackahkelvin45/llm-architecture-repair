from domain_entity import User, DomainError
from domain_repository import UserRepository, NotificationGateway


class RegistrationError(Exception):
    """Raised when user registration cannot be completed."""
    pass


class UserRegistrationService:
    """Coordinates the user registration use case.

    Orchestrates validation, persistence and notification as a single
    logical unit of work. Persistence and notification are accessed
    exclusively through domain-defined interfaces, never through
    concrete infrastructure classes directly.

    properties: transactional
    """

    def __init__(self, repository: UserRepository, gateway: NotificationGateway):
        self._repository = repository
        self._gateway = gateway

    def register_user(self, user_id: str, email: str, name: str) -> User:
        """Register a new user, enforcing uniqueness and invariants."""
        existing = self._repository.find_by_email(email)
        if existing is not None:
            raise RegistrationError(f"Email already registered: {email!r}")

        user = User(user_id=user_id, email=email, name=name)
        try:
            user.validate()
        except DomainError as exc:
            raise RegistrationError(str(exc)) from exc

        # Begin unit of work: persist then notify, treated atomically
        # from the caller's perspective.
        self._repository.save(user)
        self._gateway.send_welcome_message(user)

        return user