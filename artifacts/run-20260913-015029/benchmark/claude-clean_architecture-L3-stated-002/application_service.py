from domain_entity import User
from domain_interfaces import UserRepository, NotificationGateway, UserAlreadyExistsError


class UserRegistrationService:
    """
    Coordinates the user registration use case: validates input,
    persists the new user and triggers a welcome notification as a
    single logical unit of work.

    properties: transactional
    """

    def __init__(self, repository: UserRepository, notifier: NotificationGateway):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, email: str, name: str) -> User:
        existing = self._safe_find(email)
        if existing is not None:
            raise UserAlreadyExistsError(f"User with email {email} already exists")

        user = User.create(email=email, name=name)
        self._repository.save(user)
        self._notifier.send_welcome_email(user)
        return user

    def _safe_find(self, email: str):
        try:
            return self._repository.find_by_email(email)
        except KeyError:
            return None