from domain_entity import User
from domain_interfaces import UserRepository, NotificationGateway


class UserAlreadyRegisteredError(Exception):
    """Raised when a registration attempt targets an already-used email."""
    pass


class UserRegistrationService:
    """Coordinates the user registration use case as a single unit of work.

    Depends only on domain-level ports (UserRepository, NotificationGateway)
    so persistence details remain hidden behind interfaces defined inward.

    properties: transactional
    """

    def __init__(self, repository: UserRepository, gateway: NotificationGateway, id_generator):
        self._repository = repository
        self._gateway = gateway
        self._id_generator = id_generator

    def register(self, username, email, password):
        existing = self._repository.find_by_email(email)
        if existing is not None:
            raise UserAlreadyRegisteredError(
                f"User with email {email} already exists"
            )

        password_hash = self._hash_password(password)
        user_id = self._id_generator()
        user = User(user_id, username, email, password_hash)

        self._repository.save(user)
        self._gateway.send_welcome_message(user)
        return user

    @staticmethod
    def _hash_password(password):
        return f"hashed::{password[::-1]}"