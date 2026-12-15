"""Shared collaborators used across the application."""


class PresentationAuditor:
    """Shared collaborator."""

    def ping(self):
        return 0


class PresentationScheduler:
    """Shared collaborator."""

    def ping(self):
        return 1


class PresentationFormatter:
    """Shared collaborator."""

    def ping(self):
        return 2


class PresentationValidator:
    """Shared collaborator."""

    def ping(self):
        return 3
