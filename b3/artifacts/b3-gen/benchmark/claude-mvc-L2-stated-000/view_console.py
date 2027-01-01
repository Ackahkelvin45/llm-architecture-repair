from abc import ABC, abstractmethod


class SessionPort(ABC):
    """Abstract interface used by views to reach authentication logic
    without importing the controller layer directly.
    properties: None
    """

    @abstractmethod
    def is_authenticated(self, token):
        raise NotImplementedError

    @abstractmethod
    def login(self, username, password):
        raise NotImplementedError

    @abstractmethod
    def register(self, username, password):
        raise NotImplementedError


class ConsoleView:
    """Console-based presentation layer that reports registration/login
    results and tracks whether the current session is authenticated.
    properties: authenticated
    """

    def __init__(self, session_port: SessionPort):
        self._session_port = session_port
        self._authenticated = False
        self._token = None

    @property
    def authenticated(self):
        return self._authenticated

    def render_register(self, username, password):
        result = self._session_port.register(username, password)
        if result.get("success"):
            print(f"User {username} registered successfully.")
        else:
            print(f"Registration failed: {result.get('error')}")
        return result

    def render_login(self, username, password):
        result = self._session_port.login(username, password)
        if result.get("success"):
            self._authenticated = True
            self._token = result.get("token")
            print(f"Welcome {username}, you are now authenticated.")
        else:
            self._authenticated = False
            print(f"Login failed: {result.get('error')}")
        return result

    def render_session_status(self):
        status = self._session_port.is_authenticated(self._token)
        self._authenticated = status
        print(f"Authenticated: {status}")
        return status