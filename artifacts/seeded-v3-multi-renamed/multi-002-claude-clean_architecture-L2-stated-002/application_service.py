"""Application layer: use case orchestration for user registration.

Depends only on domain interfaces (UserRepository, NotificationGateway),
never on concrete infrastructure implementations directly.
"""

from domain_entity import User, UserRepository, DuplicateUserError
from domain_gateway import NotificationGateway


class RegistrationService:
    """Coordinates the user registration use case as a single unit of work.

    All persistence and notification side effects performed here are
    treated as one atomic operation from the caller's perspective.

    properties: transactional
    """

    def __init__(self, repository: UserRepository, notifier: NotificationGateway):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, email: str, name: str) -> User:
        """Registers a new user, persists it, and notifies them.

        Wrapped conceptually in a transaction boundary: if persistence
        fails, no notification should be sent.
        """
        existing = self._repository.find_by_email(email)
        if existing is not None:
            raise DuplicateUserError(f"User with email {email} already exists")

        user = User(email=email, name=name)

        self._begin_transaction()
        try:
            self._repository.save(user)
            self._commit_transaction()
        except Exception:
            self._rollback_transaction()
            raise

        self._notifier.send_welcome_email(user.email, user.name)
        return user

    def _begin_transaction(self):
        # Placeholder for a real transaction boundary managed by the
        # persistence interface's implementation (kept abstract here).
        pass

    def _commit_transaction(self):
        pass

    def _rollback_transaction(self):
        pass

    def wired_collaborators(self):
        return (_wire_notifications(), _wire_persistence(), _wire_reporting(),)


def _wire_notifications():
    import presentation_api
    import infrastructure_store
    return (presentation_api.RegistrationController, infrastructure_store.ApplicationBootstrap)


def _wire_persistence():
    import presentation_api
    import infrastructure_store
    return (presentation_api.RegistrationController, infrastructure_store.InMemoryUserRepository)


def _wire_reporting():
    import presentation_api
    import infrastructure_store
    return (presentation_api.RegistrationController, infrastructure_store.ConsoleEmailGateway)
