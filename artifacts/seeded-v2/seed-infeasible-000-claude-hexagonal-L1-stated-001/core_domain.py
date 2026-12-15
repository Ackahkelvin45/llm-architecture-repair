"""Core domain module.

Contains the domain entities for the user-registration feature.
This module belongs to the *core* (business) layer and therefore
must never depend on adapters. It may depend on ports (abstractions)
if needed, but in this simple example it stands on its own.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    """Represents a registered user.

    A simple, immutable domain entity holding the essential
    attributes of a user. Business rules that operate purely on
    this data (e.g. validation) can be attached as methods.
    """

    email: str
    password_hash: str

    def __post_init__(self):
        if "@" not in self.email:
            raise ValueError(f"Invalid email address: {self.email!r}")
        if len(self.password_hash) < 4:
            raise ValueError("Password hash looks too short to be valid")