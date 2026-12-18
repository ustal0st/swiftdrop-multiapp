"""PATTERNS: Factory Method (creational) + Decorator (structural).

Topic 10 - Multi-Channel Notification Platform:
email, SMS, push and Telegram with failure handling (retries).
"""
import random
from abc import ABC, abstractmethod
from datetime import datetime


class DeliveryFailed(Exception):
    """A channel gateway did not accept the message."""


# ---------------------------------------------------------------- products
class Notifier(ABC):
    """Common interface of every notification channel."""

    channel = ""
    failure_rate = 0.0  # chance that the (simulated) gateway fails

    @abstractmethod
    def send(self, order, message) -> dict:
        ...

    def _simulate_gateway(self):
        if random.random() < self.failure_rate:
            raise DeliveryFailed(f"{self.channel} gateway timeout")


class EmailNotifier(Notifier):
    channel = "email"
    failure_rate = 0.05

    def send(self, order, message):
        self._simulate_gateway()
        return {"ok": True, "to": order.email, "detail": "SMTP 250 OK"}


class SMSNotifier(Notifier):
    channel = "sms"
    failure_rate = 0.35  # SMS gateways are the least reliable

    def send(self, order, message):
        self._simulate_gateway()
        return {"ok": True, "to": order.phone, "detail": "SMS gateway: delivered"}


class PushNotifier(Notifier):
    channel = "push"
    failure_rate = 0.10

    def send(self, order, message):
        self._simulate_gateway()
        return {"ok": True, "to": f"app:{order.customer_name}", "detail": "Push service: sent"}


class TelegramNotifier(Notifier):
    channel = "telegram"
    failure_rate = 0.20

    def send(self, order, message):
        self._simulate_gateway()
        return {"ok": True, "to": order.phone, "detail": "Bot API: message sent"}


# --------------------------------------------------------------- DECORATOR
class NotifierDecorator(Notifier):
    """Base decorator: has the same interface and wraps another Notifier."""

    def __init__(self, wrapped: Notifier):
        self._wrapped = wrapped
        self.channel = wrapped.channel

    def send(self, order, message):
        return self._wrapped.send(order, message)


class RetryDecorator(NotifierDecorator):
    """Adds retries: an unreliable channel gets several attempts."""

    def __init__(self, wrapped, max_attempts=3):
        super().__init__(wrapped)
        self.max_attempts = max_attempts

    def send(self, order, message):
        error = None
        for attempt in range(1, self.max_attempts + 1):
            try:
                result = self._wrapped.send(order, message)
                result["attempts"] = attempt
                return result
            except DeliveryFailed as exc:
                error = exc
        return {"ok": False, "to": "-", "detail": str(error), "attempts": self.max_attempts}


class LoggingDecorator(NotifierDecorator):
    """Adds logging: every result is saved into the order's notification log."""

    def send(self, order, message):
        result = self._wrapped.send(order, message)
        order.notifications.append(
            {"time": datetime.now(), "channel": self.channel, "message": message, **result}
        )
        return result


# ---------------------------------------------------------- FACTORY METHOD
class NotifierFactory:
    """Creates a ready-to-use notifier by channel name.

    The caller never writes `SMSNotifier()` itself - it asks the factory,
    and gets the product already wrapped: Logging(Retry(SMSNotifier)).
    Adding a new channel = one new class + one line in _registry.
    """

    _registry = {
        "email": EmailNotifier,
        "sms": SMSNotifier,
        "push": PushNotifier,
        "telegram": TelegramNotifier,
    }

    @classmethod
    def create(cls, channel, retries=3) -> Notifier:
        if channel not in cls._registry:
            raise ValueError(f"Unknown channel: {channel}")
        notifier = cls._registry[channel]()
        return LoggingDecorator(RetryDecorator(notifier, max_attempts=retries))

    @classmethod
    def channels(cls):
        return list(cls._registry)


CHANNEL_ICONS = {"email": "✉️", "sms": "💬", "push": "🔔", "telegram": "✈️"}
