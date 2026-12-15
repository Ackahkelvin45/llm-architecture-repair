"""View layer: presents session/authentication status without touching the model or concrete controller."""
from controller_interface import SessionInterface


class SessionView:
    """Renders authentication status for a client session.

    properties: authenticated
    """

    def __init__(self, session_interface: SessionInterface):
        self._session_interface = session_interface

    def render_status(self, session_id):
        authenticated = self._session_interface.is_authenticated(session_id)
        if authenticated:
            return "Status: authenticated"
        return "Status: not authenticated"