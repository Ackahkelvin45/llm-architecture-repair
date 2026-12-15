"""Application layer orchestrating the user registration use case."""

from domain_entity import User, UserRepository, RegistrationError
from domain_gateway import NotificationGateway


class RegistrationService:
    """Coordinates the user registration use case end-to-end.

    Depends only on domain-defined interfaces (UserRepository,
    NotificationGateway); persistence and external calls are reached
    through those interfaces rather than concrete infrastructure.

    properties: transactional
    """

    def __init__(self, repository: UserRepository, gateway: NotificationGateway):
        self._repository = repository
        self._gateway = gateway

    def register_user(self, user_id, email, name):
        """Register a new user, persist it, and notify them."""
        existing = self._repository.find_by_email(email)
        if existing is not None:
            raise RegistrationError(
                "Email already registered: {}".format(email)
            )

        user = User(user_id, email, name)
        user.validate()

        self._repository.save(user)
        self._gateway.send_welcome_message(user)
        return user