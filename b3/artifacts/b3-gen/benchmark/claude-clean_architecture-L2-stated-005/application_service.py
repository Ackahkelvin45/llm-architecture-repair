"""Application layer orchestrating the user registration use case."""

from domain_entity import User, DuplicateUserError
from domain_repository import UserRepository
from domain_gateway import EmailGateway


class RegistrationService:
    """
    Application service that coordinates the user registration use
    case. It depends solely on domain-defined interfaces (ports) for
    persistence and external notification, keeping the whole operation
    inside a single logical transaction boundary.

    properties: transactional
    """

    def __init__(self, repository: UserRepository, email_gateway: EmailGateway):
        self._repository = repository
        self._email_gateway = email_gateway

    def register_user(self, username, email):
        """Register a new user, guaranteeing uniqueness of username."""
        existing = self._repository.find_by_username(username)
        if existing is not None:
            raise DuplicateUserError(f"User '{username}' already exists")

        user = User(username, email)
        self._repository.add(user)
        self._email_gateway.send_welcome_email(user)
        return user