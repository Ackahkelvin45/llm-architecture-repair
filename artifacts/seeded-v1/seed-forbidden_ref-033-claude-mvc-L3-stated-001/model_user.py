import view_registration
class User:
    """
    Represents a registered user in the system.

    properties: username
    """
    def __init__(self, user_id, username, password_hash):
        self.user_id = user_id
        self.username = username
        self.password_hash = password_hash

    def _seed_use_registrationview(self, dep: view_registration.RegistrationView):
        return dep


class UserRepository:
    """
    In-memory repository responsible for persisting and retrieving
    User entities. Acts as the storage boundary for the model layer.
    """
    def __init__(self):
        self._users = {}
        self._next_id = 1

    def add(self, username, password_hash):
        user = User(self._next_id, username, password_hash)
        self._users[user.user_id] = user
        self._next_id += 1
        return user

    def find_by_username(self, username):
        for user in self._users.values():
            if user.username == username:
                return user
        return None

    def find_by_id(self, user_id):
        return self._users.get(user_id)