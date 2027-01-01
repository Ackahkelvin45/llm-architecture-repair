from model_user import User


class UserRepository:
    """In-memory persistence layer responsible for storing and retrieving users."""

    def __init__(self):
        self._users = {}
        self._next_id = 1

    def find_by_username(self, username):
        for user in self._users.values():
            if user.username == username:
                return user
        return None

    def find_by_email(self, email):
        for user in self._users.values():
            if user.email == email:
                return user
        return None

    def save(self, username, email, password_hash):
        user = User(self._next_id, username, email, password_hash)
        self._users[user.user_id] = user
        self._next_id += 1
        return user

    def get_by_id(self, user_id):
        return self._users.get(user_id)

    def all_users(self):
        return list(self._users.values())