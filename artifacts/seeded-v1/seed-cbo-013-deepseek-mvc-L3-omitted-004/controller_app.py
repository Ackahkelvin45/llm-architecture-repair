"""Composition root: wires model, service, controller and view together."""

import itertools

from model_user import UserFactory
from model_repository import UserRepository
from controller_service import UserService
from controller_user import UserController
from view_cli import UserView


def build_password_hasher():
    """Return a trivial, dependency-free password hasher."""
    import hashlib

    def hasher(password):
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    return hasher


def build_id_generator():
    """Return a sequential, prefixed id generator."""
    counter = itertools.count(1)

    def generator():
        return f"user-{next(counter):04d}"

    return generator


def create_application():
    """Assemble the full MVC application and return its public pieces."""
    repository = UserRepository()
    factory = UserFactory(
        id_generator=build_id_generator(),
        password_hasher=build_password_hasher(),
    )
    service = UserService(user_repository=repository, user_factory=factory)
    controller = UserController(user_service=service)
    view = UserView()
    return controller, view


def main():
    """Run a small demo of the registration flow."""
    controller, view = create_application()

    status, body = controller.register(
        {"username": "alice", "email": "alice@example.com", "password": "secret1"}
    )
    print(view.render_register(status, body))

    status, body = controller.get_user(body["user"]["user_id"])
    print(view.render_get_user(status, body))

    status, body = controller.register(
        {"username": "bob", "email": "alice@example.com", "password": "secret2"}
    )
    print(view.render_register(status, body))


if __name__ == "__main__":
    main()