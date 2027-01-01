import hashlib
import uuid

from domain_entity import User, UserAlreadyExistsError, InvalidRegistrationError
from domain_interfaces import UserRepository, NotificationGateway


class UserRegistrationService:
    """Application service orchestrating the user-registration use case.

    Coordinates validation, persistence (through the UserRepository port)
    and notification (through the NotificationGateway port) as a single
    logical unit of work.

    properties: transactional
    """

    def __init__(self, repository: UserRepository, gateway: NotificationGateway):
        self._repository = repository
        self._gateway = gateway

    def register(self, email: str, password: str) -> User:
        """Register a new user, returning the created domain entity."""
        if not email or "@" not in email:
            raise InvalidRegistrationError("Invalid email address")
        if not password or len(password) < 6:
            raise InvalidRegistrationError("Password must be at least 6 characters")

        existing = self._repository.find_by_email(email)
        if existing is not None:
            raise UserAlreadyExistsError(f"User with email {email} already exists")

        password_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
        user = User(user_id=str(uuid.uuid4()), email=email, password_hash=password_hash)

        self._repository.save(user)
        self._gateway.send_welcome_email(email)

        return user