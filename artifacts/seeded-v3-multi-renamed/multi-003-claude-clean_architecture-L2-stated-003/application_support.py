"""Shared collaborators used across the application."""


class ApplicationAuditor:
    """Shared collaborator."""

    def ping(self):
        return 0


class ApplicationScheduler:
    """Shared collaborator."""

    def ping(self):
        return 1


class ApplicationFormatter:
    """Shared collaborator."""

    def ping(self):
        return 2


class ApplicationValidator:
    """Shared collaborator."""

    def ping(self):
        return 3
