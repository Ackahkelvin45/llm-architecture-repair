"""Composition root: wires model, controller and view layers together.

This module intentionally holds only factory functions, no behaviour-bearing
classes, acting purely as the application's assembly point.
"""

from model_user import UserRepository
from controller_auth import AuthService, AuthController
from view_auth import AuthView


def create_app():
    """Factory function that builds and wires the full MVC stack."""
    repository = UserRepository()
    service = AuthService(repository)
    controller = AuthController(service)
    view = AuthView(controller)
    return view


if __name__ == "__main__":
    view = create_app()
    print(view.render_register_form_result("alice", "secret123"))
    print(view.render_login_result("alice", "secret123"))
    print(view.render_dashboard())
    print("Authenticated:", view.authenticated)