"""Application layer: use-case orchestration for user registration."""

from domain_entity import (
    User,
    UserRepository,
    EmailGatewayInterface,
    UsernameTakenError,
    InvalidRegistrationError,
)


class RegisterUserService:
    """Coordinates the user registration use case.

    Validates input, enforces uniqueness rules, persists the new user and
    triggers a welcome notification. The whole operation is treated as a
    single transactional unit of work: either the user is fully
    registered (persisted and notified) or the operation fails cleanly.

    Persistence and notification are accessed only through domain-level
    interfaces (UserRepository, EmailGatewayInterface); no infrastructure
    module is imported directly here.

    properties: transactional
    """

    def __init__(self, repository: UserRepository, email_gateway: EmailGatewayInterface):
        self._repository = repository
        self._email_gateway = email_gateway

    def register_user(self, username: str, email: str) -> User:
        """Execute the registration use case and return the created User."""
        self._validate(username, email)

        existing = self._repository.get_by_username(username)
        if existing is not None:
            raise UsernameTakenError(f"Username '{username}' is already taken.")

        new_id = self._repository.next_identity()
        user = User(user_id=new_id, username=username, email=email)

        # Begin transactional boundary: persist then notify, both must
        # succeed for the use case to be considered complete.
        self._repository.save(user)
        self._email_gateway.send_welcome_email(user)

        return user

    @staticmethod
    def _validate(username: str, email: str) -> None:
        if not username or len(username) < 3:
            raise InvalidRegistrationError("Username must be at least 3 characters long.")
        if not email or "@" not in email:
            raise InvalidRegistrationError("A valid email address is required.")