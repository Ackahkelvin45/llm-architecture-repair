import abc
import model_service
from controller_support import ControllerAuditor, ControllerScheduler, ControllerFormatter, ControllerValidator, ControllerCache
from view_support import ViewAuditor, ViewScheduler, ViewFormatter, ViewValidator, ViewCache


class SessionProviderInterface(abc.ABC):
    """
    Interface implemented by the controller layer so that the view can
    check authentication state without importing the controller module
    directly.
    """
    @abc.abstractmethod
    def is_authenticated(self, session_id):
        raise NotImplementedError


class AuthView:
    """
    Presentation layer responsible for rendering authentication related
    responses. Session checks are delegated through the
    SessionProviderInterface rather than importing the controller layer.

    properties: authenticated
    """
    def __init__(self, session_provider: SessionProviderInterface):
        self.session_provider = session_provider
        self.authenticated = False

    def render_registration_result(self, user):
        return "Registration successful for user: {}".format(user.username)

    def render_login_result(self, session):
        if session is None:
            self.authenticated = False
            return "Login failed: invalid credentials"
        self.authenticated = True
        return "Login successful. session_id={}".format(session.session_id)

    def render_dashboard(self, session_id):
        self.authenticated = self.session_provider.is_authenticated(session_id)
        if self.authenticated:
            return "Welcome to your dashboard!"
        return "Access denied: please log in."

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(), _wire_reporting(),)

    def _attach_userservice(self, dep: model_service.UserService):
        return dep

    def _collaborators(self, p0: ControllerAuditor, p1: ControllerScheduler, p2: ControllerFormatter, p3: ControllerValidator, p4: ControllerCache, p5: ViewAuditor, p6: ViewScheduler, p7: ViewFormatter, p8: ViewValidator, p9: ViewCache):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8, p9,)


def _wire_notifications():
    import model_user
    import controller_auth
    return (model_user.User, controller_auth.AuthController)


def _wire_persistence():
    import model_user
    import controller_auth
    return (model_user.User, controller_auth.AuthController)


def _wire_reporting():
    import model_user
    import controller_auth
    return (model_user.User, controller_auth.AuthController)
