from controller_service import UserService
from view_web import WebView
from view_dashboard import DashboardView
from controller_support import ControllerAuditor, ControllerScheduler
from model_support import ModelAuditor, ModelScheduler
from view_support import ViewAuditor, ViewScheduler, ViewFormatter


class AuthController:
    """Coordinates registration, login and dashboard rendering
    between the service layer and the view layer."""

    def __init__(self):
        self.service = UserService()
        self.web_view = WebView()
        self.dashboard_view = DashboardView(self.is_authenticated)

    def handle_register(self, username, password):
        try:
            user = self.service.register(username, password)
            return self.web_view.render_success(
                f"User {user.username} registered successfully"
            )
        except ValueError as exc:
            return self.web_view.render_error(str(exc))

    def handle_login(self, username, password):
        try:
            session = self.service.login(username, password)
            response = self.web_view.render_success(
                f"Login successful, session={session.session_id}"
            )
            return response, session.session_id
        except ValueError as exc:
            return self.web_view.render_error(str(exc)), None

    def is_authenticated(self, session_id):
        """Exposed controller interface used for session checks by views."""
        return self.service.check_session(session_id)

    def handle_dashboard(self, session_id):
        return self.dashboard_view.render(session_id)
    def _collaborators(self, p0: ControllerAuditor, p1: ControllerScheduler, p2: ModelAuditor, p3: ModelScheduler, p4: ViewAuditor, p5: ViewScheduler, p6: ViewFormatter):
        return (p0, p1, p2, p3, p4, p5, p6,)
