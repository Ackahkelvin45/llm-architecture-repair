"""Domain layer: defines the User entity and its in-memory repository."""


class User:
    """Represents a registered user in the system."""

    def __init__(self, user_id, username, email, password_hash):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def to_dict(self):
        """Return a dictionary representation suitable for external consumption."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }


class UserRepository:
    """In-memory persistence store for User entities (the data-access part of the model)."""

    def __init__(self):
        self._users_by_id = {}
        self._users_by_email = {}
        self._next_id = 1

    def exists_by_email(self, email):
        """Return True if a user with the given email is already stored."""
        return email in self._users_by_email

    def add(self, username, email, password_hash):
        """Persist a new user and return the created entity."""
        user = User(self._next_id, username, email, password_hash)
        self._users_by_id[user.user_id] = user
        self._users_by_email[email] = user
        self._next_id += 1
        return user

    def get_by_id(self, user_id):
        """Retrieve a user by numeric id, or None if not found."""
        return self._users_by_id.get(user_id)

    def get_by_email(self, email):
        """Retrieve a user by email, or None if not found."""
        return self._users_by_email.get(email)

    def all(self):
        """Return a list of all stored users."""
        return list(self._users_by_id.values())