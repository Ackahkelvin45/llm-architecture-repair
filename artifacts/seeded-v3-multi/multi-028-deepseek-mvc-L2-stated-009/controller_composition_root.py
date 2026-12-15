"""Composition root wiring the MVC layers together."""

from __future__ import annotations

from controller_auth import AuthController
from model_registration import RegistrationService
from model_user import UserRepository
from view_auth import LoginView, RegistrationView


def build_application() -> tuple[AuthController, RegistrationView, LoginView]:
    """Wire the model, view and controller into a ready-to-use application."""
    repository = UserRepository()
    service = RegistrationService(repository)
    registration_view = RegistrationView()
    login_view = LoginView()
    controller = AuthController(service, registration_view, login_view)
    return controller, registration_view, login_view


if __name__ == "__main__":
    controller, registration_view, login_view = build_application()

    controller.register("alice", "supersecret")
    controller.register("alice", "anothersecret")
    controller.register("bob", "short")

    controller.login("bob", "wrongpass")
    controller.login("alice", "supersecret")

    registration_view.present_with_session(
        controller.register("carol", "verysafepass"), controller
    )
    login_view.present_with_session(controller.login("carol", "verysafepass"), controller)

    print("registration view output:")
    for line in registration_view.output:
        print("  " + line)
    print("login view output:")
    for line in login_view.output:
        print("  " + line)