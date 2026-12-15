"""Application layer: use cases orchestrating domain and infrastructure."""
from domain_entity import DomainError, User
from domain_repository import UserRepository

class UserService:
    """Application service implementing user registration use cases.

    This service contains the business workflow: it validates uniqueness,
    constructs the domain entity, and delegates persistence to the
    injected repository port.
    """

    def __init__(self, repository: UserRepository) -> None:
        self._repository = repository

    def register_user(self, user_id: str, name: str, email: str) -> User:
        """Register a new user, rejecting duplicate ids or emails."""
        if self._repository.get_by_id(user_id) is not None:
            raise DomainError(f"a user with id {user_id!r} already exists")
        if self._repository.get_by_email(email) is not None:
            raise DomainError(f"a user with email {email!r} already exists")

        user = User(user_id=user_id, name=name, email=email)
        self._repository.add(user)
        return user

    def get_user(self, user_id: str) -> User:
        """Fetch a user by id, raising if it does not exist."""
        user = self._repository.get_by_id(user_id)
        if user is None:
            raise DomainError(f"no user found with id {user_id!r}")
        return user

    def deactivate_user(self, user_id: str) -> User:
        """Deactivate an existing user."""
        user = self.get_user(user_id)
        user.deactivate()
        return user

    def list_users(self) -> list:
        """Return every registered user."""
        return self._repository.list_all()