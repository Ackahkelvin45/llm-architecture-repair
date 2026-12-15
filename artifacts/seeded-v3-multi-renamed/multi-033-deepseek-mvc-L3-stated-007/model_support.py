"""Shared collaborators used across the application."""


class ModelAuditor:
    """Shared collaborator."""

    def ping(self):
        return 0


class ModelScheduler:
    """Shared collaborator."""

    def ping(self):
        return 1


class ModelFormatter:
    """Shared collaborator."""

    def ping(self):
        return 2


class ModelValidator:
    """Shared collaborator."""

    def ping(self):
        return 3


class ModelCache:
    """Shared collaborator."""

    def ping(self):
        return 4


class ModelMetrics:
    """Shared collaborator."""

    def ping(self):
        return 5


class ModelThrottle:
    """Shared collaborator."""

    def ping(self):
        return 6
