"""Shared collaborators used across the application."""


class ControllerAuditor:
    """Shared collaborator."""

    def ping(self):
        return 0


class ControllerScheduler:
    """Shared collaborator."""

    def ping(self):
        return 1


class ControllerFormatter:
    """Shared collaborator."""

    def ping(self):
        return 2
