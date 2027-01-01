from domain_interfaces import UserRepository


class InMemoryUserRepository(UserRepository):
    """Concrete in-memory adapter implementing the UserRepository port.

    properties: persistence
    """

    def __init__(self):
        self._by_email = {}

    def find_by_email(self, email):
        return self._by_email.get(email)

    def save(self, user):
        self._by_email[user.email] = user