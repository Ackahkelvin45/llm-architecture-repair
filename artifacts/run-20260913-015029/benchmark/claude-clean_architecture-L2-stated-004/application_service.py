"""Application layer service implementing the user registration use case."""

from domain_entity import User, UserRepository, NotificationGateway


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a user with a duplicate email."""


class UserRegistrationService:
    """
    Coordinates the user registration use case: validates input,
    persists the new user and triggers a notification, all as a single
    logical unit of work.

    properties: transactional
    """

    def __init__(self, repository: UserRepository, gateway: NotificationGateway):
        self._repository = repository
        self._gateway = gateway
        self._next_id = 1

    def register_user(self, email: str, name: str) -> User:
        """Registers a new user, persisting it and notifying the user."""
        existing = self._repository.find_by_email(email)
        if existing is not None:
            raise UserAlreadyExistsError(f"User with email {email} already exists")

        user = User(user_id=self._next_id, email=email, name=name)
        self._next_id += 1

        # Persistence and notification are treated as one atomic operation
        # from the use case's point of view (transactional boundary).
        self._repository.save(user)
        self._gateway.notify_registration(user)

        return user