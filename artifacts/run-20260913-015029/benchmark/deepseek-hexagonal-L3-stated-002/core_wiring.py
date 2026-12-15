from core_entity import Order
from adapters_memory_store import InMemoryOrderRepository
from adapters_http import OrderHttpAdapter


def build_app() -> OrderHttpAdapter:
    """Compose adapters and the service into a runnable application."""
    store = InMemoryOrderRepository()
    store.save(Order("o-1", "alice", 19.99))
    return OrderHttpAdapter(store)


if __name__ == "__main__":
    app = build_app()
    print(app.handle_approve("o-1"))
    print(app.handle_approve("missing"))