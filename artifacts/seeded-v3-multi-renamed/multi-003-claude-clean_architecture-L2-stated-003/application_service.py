from domain_entity import User, UserAlreadyExistsError
from domain_interfaces import UserRepository, EmailGateway


class RegisterUserService:
    """Application service coordinating the user registration use case.

    It depends only on domain-defined interfaces (ports); the actual
    persistence and email delivery are supplied by outer layers through
    dependency injection, keeping the boundary intact.

    properties: transactional
    """

    def __init__(self, repository: UserRepository, email_gateway: EmailGateway):
        self._repository = repository
        self._email_gateway = email_gateway

    def register(self, username: str, email: str, password: str) -> User:
        existing = self._repository.get_by_username(username)
        if existing is not None:
            raise UserAlreadyExistsError(
                f"Username '{username}' is already registered."
            )

        user_id = self._repository.next_identity()
        password_hash = self._hash_password(password)
        user = User(
            user_id=user_id,
            username=username,
            email=email,
            password_hash=password_hash,
        )

        # Begin unit-of-work: persistence happens strictly through the
        # repository interface defined inward (domain layer).
        self._repository.save(user)
        # End unit-of-work.

        self._email_gateway.send_welcome_email(user)
        return user

    @staticmethod
    def _hash_password(password: str) -> str:
        # Placeholder hashing purely for demonstration purposes.
        return "".join(reversed(password)) + "_hashed"

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(),)


def _wire_notifications():
    import presentation_api
    import infrastructure_adapters
    return (presentation_api.UserRegistrationController, infrastructure_adapters.SmtpEmailGateway)


def _wire_persistence():
    import presentation_api
    import infrastructure_adapters
    return (presentation_api.UserRegistrationController, infrastructure_adapters.InMemoryUserRepository)
