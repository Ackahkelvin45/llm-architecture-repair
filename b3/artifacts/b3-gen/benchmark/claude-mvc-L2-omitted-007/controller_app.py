"""Composition root: wires model, view, and controller together."""

from model_user import UserRepository, UserService
from view_user import UserView
from controller_user import UserController


def create_controller():
    """Factory function that assembles the MVC components for the user feature."""
    repository = UserRepository()
    service = UserService(repository)
    view = UserView()
    return UserController(service, view)


if __name__ == "__main__":
    controller = create_controller()

    print(controller.register({"username": "alice", "email": "alice@example.com"}))
    print(controller.register({"username": "alice", "email": "alice2@example.com"}))
    print(controller.register({"username": "bob", "email": "bob-at-example.com"}))
    print(controller.get_user({"user_id": 1}))
    print(controller.get_user({"user_id": 99}))
    print(controller.list_users())