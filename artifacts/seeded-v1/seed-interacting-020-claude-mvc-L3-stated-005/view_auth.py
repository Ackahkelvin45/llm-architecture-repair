import abc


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


def _seed_wire_0():
    import model_service
    import controller_auth
    return (model_service.UserService, controller_auth.AuthController)


def _seed_wire_1():
    import model_service
    import controller_auth
    return (model_service.UserService, controller_auth.AuthController)
