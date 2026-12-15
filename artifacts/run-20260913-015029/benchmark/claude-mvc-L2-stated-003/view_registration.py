from controller_auth import AuthController


class RegistrationView:
    """
    Renders the outcome of registration and login attempts for
    presentation to a client (e.g. CLI, HTTP response, etc.).
    """

    def __init__(self, controller: AuthController):
        self._controller = controller

    def render_registration(self, username, password):
        try:
            result = self._controller.register(username, password)
            return f"User '{result['username']}' registered successfully."
        except ValueError as exc:
            return f"Registration failed: {exc}"

    def render_login(self, username, password):
        result = self._controller.login(username, password)
        if result["status"] == "ok":
            return f"Login successful. Token: {result['token']}"
        return f"Login failed: {result['message']}"


if __name__ == "__main__":
    from view_session import SessionView

    controller = AuthController()
    registration_view = RegistrationView(controller)
    session_view = SessionView(controller)

    print(registration_view.render_registration("alice", "s3cret"))
    login_result = controller.login("alice", "s3cret")
    print(registration_view.render_login("alice", "s3cret"))

    token = login_result.get("token", "")
    print(session_view.render_status(token))
    print(session_view.render_status("bogus-token"))