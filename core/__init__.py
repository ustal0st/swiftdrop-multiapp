"""SwiftDrop core: domain logic + 10 design patterns.

Creational : Singleton (event_bus.py), Factory Method (notifications.py), Builder (builder.py)
Structural : Adapter (payments.py), Decorator (notifications.py), Facade (facade.py)
Behavioral : Observer (event_bus.py + services.py), Strategy (pricing.py),
             State (order_state.py), Chain of Responsibility (validation.py)
"""
