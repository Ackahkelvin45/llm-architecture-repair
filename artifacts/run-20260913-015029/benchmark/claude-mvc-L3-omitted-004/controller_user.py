import hashlib

from model_user import UserRepository, UserAlreadyExistsError
from model_validator import UserValidator, ValidationError
from view_user import UserView


class UserService:
    """Holds the core business logic for user registration and lookup."""

    def __init__(self, repository=None, validator=None):
        self.repository = repository or UserRepository()
        self.validator = validator or UserValidator()

    def _hash_password(self, password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register_user(self, username, email, password):
        """Validate input, hash the password, and persist the new user."""
        self.validator.validate_registration(username, email, password)
        password_hash = self._hash_password(password)
        user = self.repository.add(username, email, password_hash)
        return user

    def find_user(self, username):
        return self.repository.get_by_username(username)

    def list_users(self):
        return self.repository.all()


class UserController:
    """Coordinates incoming requests, delegates to UserService, and renders via UserView."""

    def __init__(self, service=None, view=None):
        self.service = service or UserService()
        self.view = view or UserView()

    def handle_register(self, username, email, password):
        try:
            user = self.service.register_user(username, email, password)
        except (ValidationError, UserAlreadyExistsError) as exc:
            return self.view.render_error(str(exc))
        return self.view.render_user(user)

    def handle_list(self):
        users = self.service.list_users()
        return self.view.render_user_list(users)


if __name__ == "__main__":
    controller = UserController()

    print(controller.handle_register("alice", "alice@example.com", "secret123"))
    print(controller.handle_register("bob", "bob@example.com", "hunter22"))
    print(controller.handle_register("alice", "alice2@example.com", "anotherpass"))
    print(controller.handle_list())