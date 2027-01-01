class ConsoleView:
    """Console-based view presenting registration/login results to the user.
    Session state is verified only through the controller interface passed
    in at construction time (no direct controller import).

    properties: authenticated
    """

    def __init__(self, controller):
        self._controller = controller
        self._token = None

    @property
    def authenticated(self):
        if self._token is None:
            return False
        return self._controller.check_session(self._token)

    def register(self, username, password):
        result = self._controller.handle_register(username, password)
        print(f"[register] {result.get('message', result)}")
        return result

    def login(self, username, password):
        result = self._controller.handle_login(username, password)
        if result["status"] == "ok":
            self._token = result["token"]
            print("[login] success, session established")
        else:
            print(f"[login] failed: {result['message']}")
        return result

    def logout(self):
        if self._token:
            self._controller.handle_logout(self._token)
            self._token = None
        print("[logout] session ended")

    def show_status(self):
        print(f"Authenticated: {self.authenticated}")