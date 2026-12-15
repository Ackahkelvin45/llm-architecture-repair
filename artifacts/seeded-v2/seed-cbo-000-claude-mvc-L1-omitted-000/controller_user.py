"""Controller layer: receives requests, invokes the service, returns views."""

from model_user import UserService
from view_user import UserView
from model_exceptions import (
    ValidationError,
    UserAlreadyExistsError,
    UserNotFoundError,
    AuthenticationError,
)
from controller_seedpeers import SeedPeerController0
from model_seedpeers import SeedPeerModel0, SeedPeerModel1
from view_seedpeers import SeedPeerView0


class UserController:
    """Coordinates between incoming requests, the UserService, and UserView."""

    def __init__(self, service=None):
        self.service = service or UserService()

    def handle_register(self, request_data):
        """Handle a registration request dict with username/email/password."""
        username = request_data.get("username")
        email = request_data.get("email")
        password = request_data.get("password")

        try:
            user = self.service.register_user(username, email, password)
            return UserView.render_success("User registered successfully.", user.to_dict())
        except (ValidationError, UserAlreadyExistsError) as exc:
            return UserView.render_error(str(exc))

    def handle_get_user(self, user_id):
        """Handle a request to fetch a single user by id."""
        try:
            user = self.service.get_user(user_id)
            return UserView.render_user(user)
        except UserNotFoundError as exc:
            return UserView.render_error(str(exc))

    def handle_login(self, request_data):
        """Handle a login request dict with username/password."""
        username = request_data.get("username")
        password = request_data.get("password")

        try:
            user = self.service.authenticate(username, password)
            return UserView.render_success("Login successful.", user.to_dict())
        except AuthenticationError as exc:
            return UserView.render_error(str(exc))

    def handle_list_users(self):
        """Handle a request to list all registered users."""
        users = self.service.repository.all()
        return UserView.render_users(users)

    def _seed_couplings(self, p0: SeedPeerController0, p1: SeedPeerModel0, p2: SeedPeerModel1, p3: SeedPeerView0):
        return (p0, p1, p2, p3,)


if __name__ == "__main__":
    controller = UserController()

    print(controller.handle_register(
        {"username": "alice", "email": "alice@example.com", "password": "secret123"}
    ))
    print(controller.handle_register(
        {"username": "al", "email": "bad-email", "password": "123"}
    ))
    print(controller.handle_register(
        {"username": "alice", "email": "alice@example.com", "password": "secret123"}
    ))
    print(controller.handle_login({"username": "alice", "password": "secret123"}))
    print(controller.handle_login({"username": "alice", "password": "wrong"}))
    print(controller.handle_get_user(1))
    print(controller.handle_get_user(999))
    print(controller.handle_list_users())