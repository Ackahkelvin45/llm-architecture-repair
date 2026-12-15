"""Application layer: use-case orchestration for user registration."""

from domain_entity import User, UserRepository, UserAlreadyExistsError, validate_email


class UserRegistrationService:
    """Coordinates the user registration use case.

    Depends only on the domain layer's repository abstraction, following
    the dependency inversion principle central to Clean Architecture.
    """

    def __init__(self, user_repository: UserRepository):
        self._user_repository = user_repository

    def register_user(self, username: str, email: str) -> User:
        """Register a new user, enforcing domain rules and uniqueness."""
        validate_email(email)

        existing = self._user_repository.get_by_username(username)
        if existing is not None:
            raise UserAlreadyExistsError(f"Username {username!r} is already taken")

        new_id = self._user_repository.next_id()
        user = User(user_id=new_id, username=username, email=email)
        self._user_repository.add(user)
        return user


class RegistrationResult:
    """Simple DTO describing the outcome of a registration attempt."""

    def __init__(self, success: bool, message: str, user: User = None):
        self.success = success
        self.message = message
        self.user = user