class User:
    """Entity representing a registered user and its core identity data."""

    def __init__(self, user_id, username, email, password_hash):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def to_dict(self):
        """Return a plain-data representation suitable for views/transport."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
        }