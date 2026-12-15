from controller_auth import AuthController
from view_registration import RegistrationView
from view_dashboard import DashboardView


class Application:
    """
    Composition root that wires together the controller, the domain
    service layer, and the views for the user registration and
    authentication feature.
    """
    def __init__(self):
        self.auth_controller = AuthController()
        self.registration_view = RegistrationView(self.auth_controller)
        self.dashboard_view = DashboardView(self.auth_controller)

    def run_demo(self):
        print(self.registration_view.render_registration_form())
        print(self.registration_view.submit_registration("alice", "s3cr3t"))
        token = self.registration_view.submit_login("alice", "s3cr3t")
        print(self.dashboard_view.render(token))
        print(self.dashboard_view.render("bad-token"))


if __name__ == "__main__":
    Application().run_demo()