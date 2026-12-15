"""Application core implementing the user registration use case.

The service depends only on the domain objects and on the ports. It does
not import any adapter module.
"""

from core_user import User, UserPolicy, UserValidationError
from ports_user import (
    NotificationSender,
    PasswordHasher,
    UserRegistrationUseCase,
    UserRepository,
)


class UserRegistrationService(UserRegistrationUseCase):
    """Coordinates domain rules and outbound ports to register users.

    This is the piece of business logic that decides how a user comes
    into existence, which collaborators it notifies and which errors it
    surfaces.
    """

    def __init__(
        self,
        repository: UserRepository,
        hasher: PasswordHasher,
        notifier: NotificationSender,
        policy: UserPolicy = None,
    ) -> None:
        self._repository = repository
        self._hasher = hasher
        self._notifier = notifier
        self._policy = policy or UserPolicy()

    def register(self, email: str, raw_password: str) -> dict:
        """Register a new user.

        Validates the input, enforces uniqueness, persists the new user
        and sends a welcome notification.
        """
        normalised_email = self._policy.validate_email(email)
        validated_password = self._policy.validate_password(raw_password)

        if self._repository.find_by_email(normalised_email) is not None:
            raise UserValidationError("Email is already registered")

        user_id = self._repository.next_id()
        password_hash = self._hasher.hash(validated_password)
        user = User(user_id, normalised_email, password_hash)

        self._repository.save(user)
        self._notifier.send_welcome(user.email)

        return {"user_id": user.user_id, "email": user.email, "active": user.active}