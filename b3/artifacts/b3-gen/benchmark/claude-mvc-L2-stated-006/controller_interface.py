"""controller_interface.py"""
from abc import ABC, abstractmethod


class SessionCheckerInterface(ABC):
    """Abstract contract the view layer uses to check session state
    without depending on the concrete controller implementation.
    """

    @abstractmethod
    def is_authenticated(self, session_token):
        raise NotImplementedError

    @abstractmethod
    def get_username(self, session_token):
        raise NotImplementedError