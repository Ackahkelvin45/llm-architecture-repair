"""Session model for the application.

This module is part of the model layer and must not import the controller
or view layers.
"""

from model_user import User


class Session:
    """A login session tied to a user.

    properties: authenticated
    """

    def __init__(self, user: User) -> None:
        self.user = user
        self._active = True

    def is_authenticated(self) -> bool:
        """Return True when the session holds an active user."""
        return self._active and self.user is not None

    def invalidate(self) -> None:
        """Mark the session as inactive."""
        self._active = False