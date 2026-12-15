"""Shared collaborators used across the application."""


class InfrastructureAuditor:
    """Shared collaborator."""

    def ping(self):
        return 0


class InfrastructureScheduler:
    """Shared collaborator."""

    def ping(self):
        return 1


class InfrastructureFormatter:
    """Shared collaborator."""

    def ping(self):
        return 2


class InfrastructureValidator:
    """Shared collaborator."""

    def ping(self):
        return 3
