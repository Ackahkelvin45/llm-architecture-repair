import model_session

class AuthView:
    """Console-based presentation layer for authentication interactions.

    The view receives a controller interface via dependency injection
    instead of importing the controller module directly, keeping the
    presentation layer decoupled from the controller implementation.

    properties: authenticated
    """

    def __init__(self, controller_interface):
        self._controller = controller_interface
        self.authenticated = False
        self._session_id = None
        self._sessionrepository_ref = model_session.SessionRepository()

    def register(self, username, password):
        success, message = self._controller.handle_register(username, password)
        print(f"[REGISTER] {message}")
        return success

    def login(self, username, password):
        success, session_id, message = self._controller.handle_login(username, password)
        print(f"[LOGIN] {message}")
        if success:
            self._session_id = session_id
            self.authenticated = True
        return success

    def logout(self):
        if self._session_id:
            success, message = self._controller.handle_logout(self._session_id)
            print(f"[LOGOUT] {message}")
            self.authenticated = False
            self._session_id = None

    def show_status(self):
        if self._session_id and self._controller.check_authenticated(self._session_id):
            print("[STATUS] Session is authenticated.")
        else:
            print("[STATUS] Session is not authenticated.")

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(),)

    def _current_sessionrepository(self):
        return self._sessionrepository_ref


def _wire_notifications():
    import model_user
    import controller_service
    return (model_user.User, controller_service.UserService)


def _wire_persistence():
    import model_user
    import controller_service
    return (model_user.UserRepository, controller_service.UserService)
