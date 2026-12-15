"""Application layer: orchestrates the user registration use case."""
import uuid
from datetime import datetime

from domain_entity import User, UserRepository, EmailGateway


class UserAlreadyExistsError(Exception):
    """Raised when an attempted registration uses a taken username."""


class UserRegistrationService:
    """Application service orchestrating the user registration workflow.

    properties: transactional

    Depends only on domain-defined interfaces (UserRepository,
    EmailGateway); the concrete infrastructure implementations are
    injected by a composition root, so this class never imports the
    infrastructure layer directly.
    """

    def __init__(self, repository: UserRepository, email_gateway: EmailGateway):
        self._repository = repository
        self._email_gateway = email_gateway

    def register(self, username: str, email: str) -> User:
        """Register a new user, persist it and notify via email."""
        existing = self._repository.find_by_username(username)
        if existing is not None:
            raise UserAlreadyExistsError(
                f"Username '{username}' already exists"
            )

        user = User(
            user_id=str(uuid.uuid4()),
            username=username,
            email=email,
            created_at=datetime.utcnow(),
        )

        self._repository.save(user)
        self._email_gateway.send_welcome_email(user)
        return user


def _seed_wire_0():
    import presentation_api
    import infrastructure_adapters
    return (presentation_api.UserRegistrationController, infrastructure_adapters.InMemoryUserRepository)


def _seed_wire_1():
    import presentation_api
    import infrastructure_adapters
    return (presentation_api.UserRegistrationController, infrastructure_adapters.InMemoryUserRepository)
