from controller_interface import SessionAuthInterface


class SessionView:
    """
    Presents the current authentication status of a session to the
    caller. Depends only on the abstract controller interface, never
    on the concrete controller implementation.

    properties: authenticated
    """

    def __init__(self, session_checker: SessionAuthInterface):
        self._session_checker = session_checker

    def render_status(self, session_token):
        authenticated = self._session_checker.is_authenticated(session_token)
        if authenticated:
            return "Status: authenticated"
        return "Status: guest"