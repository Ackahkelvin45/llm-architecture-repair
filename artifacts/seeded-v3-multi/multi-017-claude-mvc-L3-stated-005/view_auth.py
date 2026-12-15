import abc
import model_service
from controller_seedpeers import SeedPeerController0, SeedPeerController1, SeedPeerController2, SeedPeerController3, SeedPeerController4
from view_seedpeers import SeedPeerView0, SeedPeerView1, SeedPeerView2, SeedPeerView3, SeedPeerView4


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

    def seed_wired(self):
        return (_seed_wire_0(), _seed_wire_1(), _seed_wire_2(),)

    def _seed_use_userservice(self, dep: model_service.UserService):
        return dep

    def _seed_couplings(self, p0: SeedPeerController0, p1: SeedPeerController1, p2: SeedPeerController2, p3: SeedPeerController3, p4: SeedPeerController4, p5: SeedPeerView0, p6: SeedPeerView1, p7: SeedPeerView2, p8: SeedPeerView3, p9: SeedPeerView4):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8, p9,)


def _seed_wire_0():
    import model_user
    import controller_auth
    return (model_user.User, controller_auth.AuthController)


def _seed_wire_1():
    import model_user
    import controller_auth
    return (model_user.User, controller_auth.AuthController)


def _seed_wire_2():
    import model_user
    import controller_auth
    return (model_user.User, controller_auth.AuthController)
