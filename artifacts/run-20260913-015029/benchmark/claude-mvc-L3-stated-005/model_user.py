class User:
    """
    Represents a registered user in the system.

    properties: username
    properties: email
    """
    def __init__(self, user_id, username, password_hash, email):
        self.user_id = user_id
        self.username = username
        self.password_hash = password_hash
        self.email = email

    def check_password(self, password_hash):
        return self.password_hash == password_hash