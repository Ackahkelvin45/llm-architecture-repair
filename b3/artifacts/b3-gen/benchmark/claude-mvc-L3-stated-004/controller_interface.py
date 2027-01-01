"""Abstraction that views use to check session validity without depending
on the concrete controller implementation module."""


class SessionChecker:
    """Interface for checking whether a session is authenticated.

    Concrete controllers implement this so that views carrying the
    'authenticated' property can query session state without importing
    the controller implementation module directly.
    """

    def is_authenticated(self, session_id):
        raise NotImplementedError

    def current_username(self, session_id):
        raise NotImplementedError