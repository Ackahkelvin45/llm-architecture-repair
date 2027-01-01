from domain_entity import User, DuplicateUserError
from domain_repository import UserRepository


class UserRegistrationService:
    """Coordinates the business workflow for registering a new user.

    This service is transactional: it performs a read-check-then-write
    sequence against the repository interface and must not know about any
    concrete persistence technology; it only depends on the inward-facing
    UserRepository port.

    properties: transactional
    """

    def __init__(self, repository: UserRepository, id_generator):
        self._repository = repository
        self._id_generator = id_generator

    def register(self, username: str, email: str) -> User:
        """Register a new user, enforcing username uniqueness."""
        existing = self._repository.find_by_username(username)
        if existing is not None:
            raise DuplicateUserError(f"User '{username}' already exists")

        new_id = self._id_generator.next_id()
        user = User(new_id, username, email)
        self._repository.save(user)
        return user