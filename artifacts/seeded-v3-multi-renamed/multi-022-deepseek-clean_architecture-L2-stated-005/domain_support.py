"""Shared collaborators used across the application."""


class DomainAuditor:
    """Shared collaborator."""

    def ping(self):
        return 0


class DomainScheduler:
    """Shared collaborator."""

    def ping(self):
        return 1


class DomainFormatter:
    """Shared collaborator."""

    def ping(self):
        return 2
