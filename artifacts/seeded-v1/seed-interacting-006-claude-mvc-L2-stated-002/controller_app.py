"""Controller layer: composition root wiring model, controller, and view together."""
from model_service import AuthService
from controller_auth import AuthController
from view_web import WebView


class Application:
    """Bootstraps the MVC wiring and demonstrates the registration/login flow.

    Only this composition-root module is allowed to know about both the
    controller and the view simultaneously; the view itself never imports
    the controller module directly.

    properties: authenticated
    """

    def __init__(self):
        self.service = AuthService()
        self.controller = AuthController(self.service)
        self.view = WebView(self.controller)
        self.authenticated = False

    def run_demo(self):
        print(self.view.render_registration_result(
            self.controller.handle_register("alice", "s3cret")
        ))

        login_result = self.controller.handle_login("alice", "s3cret")
        print(self.view.render_login_result(login_result))

        session_id = login_result.get("session_id")
        dashboard = self.view.render_dashboard(session_id)
        self.authenticated = self.view.authenticated
        print(dashboard)

        self.controller.handle_logout(session_id)
        dashboard_after_logout = self.view.render_dashboard(session_id)
        self.authenticated = self.view.authenticated
        print(dashboard_after_logout)


if __name__ == "__main__":
    Application().run_demo()