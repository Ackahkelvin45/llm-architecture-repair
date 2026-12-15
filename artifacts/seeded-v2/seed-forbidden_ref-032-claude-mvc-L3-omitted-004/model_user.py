import view_user
class User:
    """Represents a registered user entity in the system."""

    def __init__(self, user_id, username, email, password_hash):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self._seed_userview = view_user.UserView()

    def to_dict(self):
        """Return a plain-dict representation suitable for presentation layers."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }

    def _seed_get_userview(self):
        return self._seed_userview


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a user whose username/email already exists."""
    pass


class UserRepository:
    """In-memory persistence layer for User entities (the 'Model' data store)."""

    def __init__(self):
        self._users = {}
        self._next_id = 1

    def add(self, username, email, password_hash):
        for user in self._users.values():
            if user.username == username or user.email == email:
                raise UserAlreadyExistsError(
                    f"User with username '{username}' or email '{email}' already exists."
                )
        user = User(self._next_id, username, email, password_hash)
        self._users[self._next_id] = user
        self._next_id += 1
        return user

    def get_by_id(self, user_id):
        return self._users.get(user_id)

    def get_by_username(self, username):
        for user in self._users.values():
            if user.username == username:
                return user
        return None

    def all(self):
        return list(self._users.values())