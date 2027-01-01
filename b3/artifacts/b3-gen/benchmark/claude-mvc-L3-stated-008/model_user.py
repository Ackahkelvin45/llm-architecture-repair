class User:
    """Represents a registered user entity.

    properties: username
    """

    def __init__(self, username, password_hash):
        self.username = username
        self.password_hash = password_hash