import hashlib

from model_user import UserRepository


class UserService:
    """
    Core business logic for user registration and credential validation.
    This class holds the domain rules and delegates persistence to the
    UserRepository.
    """
    def __init__(self, repository=None):
        self._repository = repository or UserRepository()

    def _hash_password(self, raw_password):
        return hashlib.sha256(raw_password.encode("utf-8")).hexdigest()

    def register_user(self, username, raw_password):
        if self._repository.find_by_username(username) is not None:
            raise ValueError("Username already taken")
        password_hash = self._hash_password(raw_password)
        return self._repository.add(username, password_hash)

    def validate_credentials(self, username, raw_password):
        user = self._repository.find_by_username(username)
        if user is None:
            return None
        if user.password_hash == self._hash_password(raw_password):
            return user
        return None