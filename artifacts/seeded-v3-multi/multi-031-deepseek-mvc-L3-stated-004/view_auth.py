"""Presentation layer for authentication actions.

properties: authenticated
"""
import model_service


class AuthView:
    """Renders authentication results for the caller.

    properties: authenticated
    """

    def __init__(self, controller) -> None:
        self._controller = controller

    def register(self, username: str, password: str) -> str:
        """Render the outcome of a registration attempt."""
        ok = self._controller.register(username, password)
        return "registered" if ok else "invalid input"

    def login(self, username: str, password: str) -> str:
        """Render the outcome of a login attempt."""
        token = self._controller.login(username, password)
        if token is None:
            return "login failed"
        return f"token={token}"

    def logout(self, token: str) -> str:
        """Render the outcome of a logout attempt."""
        ok = self._controller.logout(token)
        return "logged out" if ok else "no such session"

    def seed_wired(self):
        return (_seed_wire_0(), _seed_wire_1(), _seed_wire_2(),)

    def _seed_use_authservice(self, dep: model_service.AuthService):
        return dep


def _seed_wire_0():
    import model_service
    import controller_auth
    return (model_service.AuthService, controller_auth.AuthController)


def _seed_wire_1():
    import model_service
    import controller_auth
    return (model_service.AuthService, controller_auth.AuthController)


def _seed_wire_2():
    import model_service
    import controller_auth
    return (model_service.AuthService, controller_auth.AuthController)
