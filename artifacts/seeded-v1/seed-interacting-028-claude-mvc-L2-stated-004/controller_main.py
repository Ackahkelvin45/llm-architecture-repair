"""Composition root: wires model, controller, and view layers together."""

from controller_auth import AuthController
from view_registration import RegistrationView
from view_dashboard import DashboardView


class ApplicationRunner:
    """Bootstraps the demo application by wiring all layers together."""

    def __init__(self):
        self.controller = AuthController()
        self.registration_view = RegistrationView(self.controller)
        # DashboardView receives the controller only as a duck-typed
        # session checker; it never imports the controller module.
        self.dashboard_view = DashboardView(self.controller)

    def run_demo(self):
        print(self.registration_view.render_registration(
            "alice", "s3cret", "alice@example.com"))

        login_result = self.registration_view.render_login("alice", "s3cret")
        print(login_result)

        session_id = self.controller.login("alice", "s3cret")
        print(self.dashboard_view.render(session_id))

        self.controller.logout(session_id)
        print(self.dashboard_view.render(session_id))


if __name__ == "__main__":
    ApplicationRunner().run_demo()