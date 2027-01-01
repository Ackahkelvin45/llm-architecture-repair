from domain_entity import User, InvalidUserError
from domain_repository import UserRepository, NotificationGateway


class UserRegistrationService:
    """Application service orchestrating the user registration use case.

    Coordinates validation, persistence and notification as a single
    business transaction boundary. It depends only on domain-defined
    ports (interfaces), never on concrete infrastructure classes, so
    persistence concerns stay behind abstractions defined inward.

    properties: transactional
    """

    def __init__(self, user_repository: UserRepository,
                 notification_gateway: NotificationGateway):
        self._user_repository = user_repository
        self._notification_gateway = notification_gateway

    def register_user(self, user_id, username, email):
        self._validate(username, email)

        if self._user_repository.find_by_username(username) is not None:
            raise InvalidUserError("Username already taken")

        user = User(user_id=user_id, username=username, email=email)
        self._user_repository.save(user)
        self._notification_gateway.send_welcome_message(user)
        return user

    def _validate(self, username, email):
        if not username:
            raise InvalidUserError("Username must not be empty")
        if not email or "@" not in email:
            raise InvalidUserError("Email is not valid")