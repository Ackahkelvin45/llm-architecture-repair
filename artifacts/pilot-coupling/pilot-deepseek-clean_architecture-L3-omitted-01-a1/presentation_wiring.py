"""Composition root: builds the object graph for the order feature."""
from application_service import OrderPlacementService
from domain_policy import PricingPolicy
from infrastructure_config import default_pricing_config
from infrastructure_eventbus import LoggingEventBus
from infrastructure_store import InMemoryOrderRepository
from presentation_api import OrderApiController


def build_controller() -> OrderApiController:
    """Wire all layers together and return a ready-to-use controller."""
    config = default_pricing_config()
    repository = InMemoryOrderRepository()
    events = LoggingEventBus()
    pricing = PricingPolicy(tiers=config.tiers)
    service = OrderPlacementService(
        repository=repository,
        pricing=pricing,
        events=events,
    )
    return OrderApiController(service)