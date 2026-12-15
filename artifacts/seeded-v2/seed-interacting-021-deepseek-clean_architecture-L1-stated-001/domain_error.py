"""Domain-level error types, defined with no outward dependencies."""
import application_port
import infrastructure_store


class RegistrationError(ValueError):
    """Raised when registration input violates a business rule."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message
    def _seed_use_passwordhasher(self, dep: application_port.PasswordHasher):
        return dep

    def _seed_use_sha256passwordhasher(self, dep: infrastructure_store.Sha256PasswordHasher):
        return dep
