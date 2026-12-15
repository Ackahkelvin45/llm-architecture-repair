"""Domain entities for the user registration feature."""

import re
from controller_seedpeers import SeedPeerController0, SeedPeerController1
from model_seedpeers import SeedPeerModel0, SeedPeerModel1, SeedPeerModel2, SeedPeerModel3, SeedPeerModel4
from view_seedpeers import SeedPeerView0, SeedPeerView1, SeedPeerView2


class UserValidationError(Exception):
    """Raised when user data fails validation rules."""
    pass

    def _seed_couplings(self, p0: SeedPeerController0, p1: SeedPeerController1, p2: SeedPeerModel0, p3: SeedPeerModel1, p4: SeedPeerModel2, p5: SeedPeerModel3, p6: SeedPeerModel4, p7: SeedPeerView0, p8: SeedPeerView1, p9: SeedPeerView2):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8, p9,)


class User:
    """Represents a registered user in the system.

    This is a plain domain entity holding user attributes only;
    it contains no persistence or business-rule logic itself.
    """

    _EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    def __init__(self, user_id, username, email, password_hash):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    @classmethod
    def is_valid_email(cls, email):
        """Return True if the given email has a plausible format."""
        return bool(cls._EMAIL_PATTERN.match(email))

    def to_dict(self):
        """Return a serializable dict representation (no password)."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }

    def __repr__(self):
        return f"User(user_id={self.user_id!r}, username={self.username!r})"