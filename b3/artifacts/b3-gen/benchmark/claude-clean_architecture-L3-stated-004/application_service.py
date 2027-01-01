from domain_entity import User, DuplicateUserError
from domain_interfaces import UserRepository, NotificationGateway


class RegistrationService:
    """Application service that orchestrates the user registration use case.

    Coordinates domain entities and outward-facing interfaces (repository
    and notification gateway) to perform registration as a single
    consistent unit of work.

    properties: transactional
    """

    def __init__(self, user_repository: UserRepository,
                 notification_gateway: NotificationGateway,
                 id_generator=None):
        self._user_repository = user_repository
        self._notification_gateway = notification_gateway
        self._id_generator = id_generator or (lambda: 1)

    def register_user(self, username, email):
        existing = self._user_repository.find_by_email(email)
        if existing is not None:
            raise DuplicateUserError(f"User with email {email} already exists")

        new_id = self._id_generator()
        user = User(user_id=new_id, username=username, email=email)

        self._user_repository.save(user)
        self._notification_gateway.send_welcome_email(email, username)

        return user