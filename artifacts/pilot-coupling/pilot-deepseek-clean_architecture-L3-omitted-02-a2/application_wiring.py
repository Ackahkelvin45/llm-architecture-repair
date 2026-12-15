"""Composition root: assembles the object graph for the feature."""

from application_service import PlaceOrderService
from application_usecase import OrderCommandHandler
from domain_service import OrderPricingService
from infrastructure_config import AppConfig
from infrastructure_logger import ConsoleLogger
from infrastructure_store import InMemoryOrderStore
from presentation_api import OrderApiController


def build_pricing_service(config: AppConfig) -> OrderPricingService:
    """Construct the pricing service adjusted to the configured rules."""
    service = OrderPricingService()
    service.TAX_RATE = config.tax_rate
    service.BULK_THRESHOLD = config.bulk_threshold
    return service


def build_controller(config: AppConfig = None, logger: ConsoleLogger = None) -> OrderApiController:
    """Wire together adapters, services and the presentation controller."""
    config = config or AppConfig()
    logger = logger or ConsoleLogger()
    store = InMemoryOrderStore()
    pricing = build_pricing_service(config)
    service = PlaceOrderService(store, pricing)
    handler = OrderCommandHandler(service)
    logger.info(f"order feature initialised: {config.describe()}")
    return OrderApiController(handler)