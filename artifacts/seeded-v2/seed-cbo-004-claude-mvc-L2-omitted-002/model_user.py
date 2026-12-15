"""Model layer: domain entity, in-memory repository and business service
for the user registration feature."""

from model_validation import UserValidator, ValidationError


class User:
    """Represents a registered user in the system.

    A plain domain entity holding the data that matters to the business,
    independent of how it is displayed or how requests reach it.
    """

    _id_counter = 1

    def __init__(self, username: str, email: str, password: str):
        self.id = User._id_counter
        User._id_counter += 1
        self.username = username
        self.email = email
        self.password = password  # NOTE: plaintext for demo purposes only

    def to_public_dict(self) -> dict:
        """Return a representation of the user without sensitive fields."""
        return {"id": self.id, "username": self.username, "email": self.email}


class UserRepository:
    """In-memory storage for User entities.

    Acts as the persistence boundary of the Model layer. A real
    implementation could swap this out for a database-backed store
    without touching the service or controller code.
    """

    def __init__(self):
        self._users_by_id = {}
        self._users_by_email = {}

    def add(self, user: User) -> None:
        self._users_by_id[user.id] = user
        self._users_by_email[user.email] = user

    def get_by_email(self, email: str):
        return self._users_by_email.get(email)

    def get_by_id(self, user_id: int):
        return self._users_by_id.get(user_id)

    def all(self):
        return list(self._users_by_id.values())


class UserService:
    """Holds the business logic for registering and retrieving users.

    This is the Service class required by the MVC pattern: it coordinates
    validation and persistence, keeping business rules out of the
    Controller and View layers.
    """

    def __init__(self, repository: UserRepository = None):
        self.repository = repository or UserRepository()

    def register_user(self, username: str, email: str, password: str) -> User:
        """Validate input, enforce uniqueness, and persist a new user."""
        UserValidator.validate_all(username, email, password)

        if self.repository.get_by_email(email) is not None:
            raise ValidationError(f"A user with email '{email}' already exists.")

        user = User(username=username, email=email, password=password)
        self.repository.add(user)
        return user

    def get_user(self, user_id: int) -> User:
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise ValidationError(f"No user found with id {user_id}.")
        return user

    def list_users(self):
        return self.repository.all()