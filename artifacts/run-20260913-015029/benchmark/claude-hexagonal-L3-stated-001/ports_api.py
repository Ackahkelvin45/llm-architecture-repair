from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class RegistrationRequest:
    """Data transfer object carrying registration input data."""
    email: str
    username: str


@dataclass
class RegistrationResponse:
    """Data transfer object carrying registration result data."""
    user_id: str
    email: str
    username: str


class RegistrationInputPort(ABC):
    """Inbound port describing the registration use case contract.

    properties: interface
    """

    @abstractmethod
    def register(self, request: RegistrationRequest) -> RegistrationResponse:
        raise NotImplementedError