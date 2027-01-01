from controller_interface import AuthInterface


class SessionView:
    """Displays session-protected content based on authentication state.

    properties: authenticated

    This view must rely solely on the AuthInterface abstraction for
    session checks; it does not import the controller implementation
    or the model layer directly.
    """

    def __init__(self, auth: AuthInterface):
        self._auth = auth

    def render_dashboard(self, token):
        if self._auth.is_authenticated(token):
            print("[SessionView] Welcome! You are authenticated. Showing dashboard.")
        else:
            print("[SessionView] Access denied. Invalid or missing session token.")