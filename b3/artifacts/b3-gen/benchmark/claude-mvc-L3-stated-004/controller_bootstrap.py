"""Composition root: wires together model, controller and view objects.

This module intentionally contains no business-logic classes, only
factory functions, per the composition-root exception.
"""

from model_user import UserRepository
from model_session import SessionStore
from controller_auth import AuthenticationService, AuthController
from view_web import RegistrationView, DashboardView


def build_application():
    user_repository = UserRepository()
    session_store = SessionStore()
    auth_service = AuthenticationService(user_repository)
    auth_controller = AuthController(auth_service, session_store)

    registration_view = RegistrationView(auth_controller)
    dashboard_view = DashboardView(auth_controller)

    return {
        "auth_controller": auth_controller,
        "registration_view": registration_view,
        "dashboard_view": dashboard_view,
    }


def run_demo():
    app = build_application()
    registration_view = app["registration_view"]
    dashboard_view = app["dashboard_view"]

    print(registration_view.handle_registration("alice", "s3cret"))
    message, session_id = registration_view.handle_login("alice", "s3cret")
    print(message)
    print(dashboard_view.render(session_id))
    print(dashboard_view.render("bogus-session"))


if __name__ == "__main__":
    run_demo()