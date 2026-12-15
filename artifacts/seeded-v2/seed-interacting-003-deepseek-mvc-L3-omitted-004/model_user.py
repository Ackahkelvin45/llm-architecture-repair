"""Domain model for the user registration feature.

The model layer holds data and the domain rules that govern it, independent
of any storage or transport concern.
"""

import re
import controller_user
import view_cli


class User:
    """A registered user of the system."""

    EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, user_id, username, email, password_hash):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def is_valid(self):
        """Return True when the user satisfies all domain invariants."""
        return (
            bool(self.username and self.username.strip())
            and bool(self.EMAIL_PATTERN.match(self.email or ""))
            and bool(self.password_hash)
        )

    def to_dict(self):
        """Return a transport-safe representation of the user."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }

    def __repr__(self):
        return f"<User {self.user_id} {self.username!r}>"


class UserFactory:
    """Creates User instances from raw registration input."""

    def __init__(self, id_generator, password_hasher):
        self._id_generator = id_generator
        self._password_hasher = password_hasher
        self._seed_userview = view_cli.UserView()

    def create(self, username, email, password):
        """Build and validate a new User from raw payload values."""
        user = User(
            user_id=self._id_generator(),
            username=(username or "").strip(),
            email=(email or "").strip().lower(),
            password_hash=self._password_hasher(password or ""),
        )
        return user
    def _seed_use_usercontroller(self, dep: controller_user.UserController):
        return dep

    def _seed_get_userview(self):
        return self._seed_userview
