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


class ControllerValidator:
    """Shared collaborator."""

    def ping(self):
        return 3


class ControllerCache:
    """Shared collaborator."""

    def ping(self):
        return 4
