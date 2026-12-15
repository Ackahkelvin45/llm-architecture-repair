"""Infrastructure layer: shared error types used across layers."""
from __future__ import annotations


class ValidationError(Exception):
    """Raised when input fails field-level validation."""


class DomainError(Exception):
    """Raised when a business rule forbids the requested operation."""