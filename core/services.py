"""PATTERN: Observer (behavioral, the "Observer" side).

Three independent services subscribe to the EventBus. The Order does not
know they exist - this is loose coupling of the event-driven architecture.
"""
from i18n import money, translate

from .notifications import NotifierFactory


class NotificationService:
    """Observer #1: turns order events into messages for the customer's channels."""

    EVENT_MESSAGES = {
        "order.created": "notif.created",
        "payment.failed": "notif.payment_failed",
        "payment.refunded": "notif.refunded",
    }

    def __init__(self, bus):
        for event_type in ("order.created", "order.status_changed", "payment.failed", "payment.refunded"):
            bus.subscribe(event_type, self.on_event)

    def on_event(self, event, order):
        if event.type == "order.status_changed":
            key = f"notif.{event.data['new']}"
        else:
            key = self.EVENT_MESSAGES[event.type]
        message = translate(order.lang, key, id=order.id, total=money(order.total), eta=order.delivery.eta)
        for channel in order.channels:
            NotifierFactory.create(channel).send(order, message)  # Factory Method + Decorators


class AnalyticsService:
    """Observer #2: counts money and payments for the dashboard."""

    def __init__(self, bus):
        self.revenue = 0
        self.payments_ok = 0
        self.payments_failed = 0
        self.refunds = 0
        bus.subscribe("payment.succeeded", self.on_paid)
        bus.subscribe("payment.failed", self.on_failed)
        bus.subscribe("payment.refunded", self.on_refund)

    def on_paid(self, event, order):
        self.revenue += order.total
        self.payments_ok += 1

    def on_failed(self, event, order):
        self.payments_failed += 1

    def on_refund(self, event, order):
        self.revenue -= order.total
        self.refunds += 1


class AuditLogger:
    """Observer #3: subscribed to ALL events ("*"), keeps a per-order journal."""

    def __init__(self, bus):
        bus.subscribe("*", self.on_any)

    def on_any(self, event, order):
        order.events.append(event)
