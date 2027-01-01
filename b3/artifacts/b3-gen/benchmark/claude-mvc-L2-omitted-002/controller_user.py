"""Controller layer: receives requests, orchestrates model and view."""

from model_user import (
    UserRepository,
    UserRegistrationService,
    DuplicateEmailError,
    InvalidRegistrationDataError,
)
from view_user import UserView


class UserController:
    """Coordinates incoming registration requests between model and view."""

    def __init__(self, service, view):
        self._service = service
        self._view = view

    def register_user(self, request_data):
        """Handle a registration request payload and return a view-rendered result.

        request_data is expected to be a dict with keys: name, email, password.
        """
        name = request_data.get("name")
        email = request_data.get("email")
        password = request_data.get("password")

        try:
            user = self._service.register_user(name, email, password)
            return self._view.render_user(user)
        except InvalidRegistrationDataError as exc:
            return self._view.render_error(str(exc), code=422)
        except DuplicateEmailError as exc:
            return self._view.render_error(str(exc), code=409)

    def get_user(self, user_id):
        """Handle a request to fetch a single user by id."""
        user = self._service.get_user(user_id)
        if user is None:
            return self._view.render_not_found(user_id)
        return self._view.render_user(user)

    def list_users(self):
        """Handle a request to list all registered users."""
        users = self._service.list_users()
        return self._view.render_user_list(users)


def build_controller():
    """Composition helper wiring repository, service, view, and controller."""
    repository = UserRepository()
    service = UserRegistrationService(repository)
    view = UserView()
    return UserController(service, view)


if __name__ == "__main__":
    controller = build_controller()

    print(controller.register_user({
        "name": "Ada Lovelace",
        "email": "ada@example.com",
        "password": "supersecret",
    }))

    print(controller.register_user({
        "name": "Ada Duplicate",
        "email": "ada@example.com",
        "password": "anotherpassword",
    }))

    print(controller.register_user({
        "name": "",
        "email": "not-an-email",
        "password": "short",
    }))

    print(controller.get_user(1))
    print(controller.get_user(999))
    print(controller.list_users())