"""PATTERN: Strategy (behavioral) - interchangeable delivery pricing algorithms."""
from abc import ABC, abstractmethod


class DeliveryStrategy(ABC):
    """Common interface: every tariff knows how to calculate its fee."""

    key = ""
    icon = ""
    eta = 0  # minutes

    @abstractmethod
    def calculate(self, subtotal: int) -> int:
        ...


class StandardDelivery(DeliveryStrategy):
    key, icon, eta = "standard", "🛵", 45
    FEE = 690
    FREE_FROM = 10000

    def calculate(self, subtotal):
        return 0 if subtotal >= self.FREE_FROM else self.FEE


class ExpressDelivery(DeliveryStrategy):
    key, icon, eta = "express", "🚀", 20

    def calculate(self, subtotal):
        return 990 + round(subtotal * 0.05)  # base + 5% of the order


class NightDelivery(DeliveryStrategy):
    key, icon, eta = "night", "🌙", 60

    def calculate(self, subtotal):
        return 1490


class PickupDelivery(DeliveryStrategy):
    key, icon, eta = "pickup", "🏪", 15

    def calculate(self, subtotal):
        return 0


STRATEGIES = {s.key: s for s in (StandardDelivery(), ExpressDelivery(), NightDelivery(), PickupDelivery())}
