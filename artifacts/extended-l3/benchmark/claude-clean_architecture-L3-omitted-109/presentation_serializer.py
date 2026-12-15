from dataclasses import asdict

from application_dto import OrderResponseDTO


class OrderResponseSerializer:
    """Serializer that converts order response DTOs into plain dictionaries."""

    @staticmethod
    def serialize(dto: OrderResponseDTO) -> dict:
        return asdict(dto)