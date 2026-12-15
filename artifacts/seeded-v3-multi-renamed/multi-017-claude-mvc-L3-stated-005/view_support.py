"""Shared collaborators used across the application."""


class ViewAuditor:
    """Shared collaborator."""

    def ping(self):
        return 0


class ViewScheduler:
    """Shared collaborator."""

    def ping(self):
        return 1


class ViewFormatter:
    """Shared collaborator."""

    def ping(self):
        return 2


class ViewValidator:
    """Shared collaborator."""

    def ping(self):
        return 3


class ViewCache:
    """Shared collaborator."""

    def ping(self):
        return 4
