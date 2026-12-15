"""Domain-level error hierarchy.

Raises pure business-rule violations; no dependency on outer layers.
"""


class DomainError(Exception):
    """Base class for all domain rule violations."""


class InvalidEmailError(DomainError):
    """Raised when an email address does not satisfy domain rules."""


class DuplicateEmailError(DomainError):
    """Raised when a registration uses an email that already exists."""