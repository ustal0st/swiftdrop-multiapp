"""PATTERN: Facade (structural).

Placing an order uses the Builder, the validation Chain, stock, payment
Adapters, the State machine and the EventBus. Flask routes do not need to
know any of that - they call 3-4 simple methods of DeliveryFacade.
"""
import threading

from .builder import OrderBuilder
from .event_bus import EventBus
from .order_state import InvalidTransition
from .payments import PAYMENT_METHODS
from .pricing import STRATEGIES
from .services import AnalyticsService, AuditLogger, NotificationService
from .validation import build_validation_chain

MAX_PAYMENT_ATTEMPTS = 3


class DeliveryFacade:
    def __init__(self):
        self.bus = EventBus()  # Singleton - same object everywhere
        self.orders = {}
        self._next_id = 1001
        self._lock = threading.Lock()
        self.validator = build_validation_chain()
        # Observers subscribe themselves to the bus
        self.audit = AuditLogger(self.bus)
        self.notifications = NotificationService(self.bus)
        self.analytics = AnalyticsService(self.bus)

    # ------------------------------------------------------------ commands
    def place_order(self, items, *, name, phone, email, address, delivery,
                    payment, channels, prescription, lang):
        with self._lock:
            builder = (OrderBuilder()
                       .with_id(self._next_id)
                       .for_customer(name, phone, email)
                       .deliver_to(address)
                       .with_delivery(STRATEGIES.get(delivery, STRATEGIES["standard"]))
                       .pay_with(payment if payment in PAYMENT_METHODS else "card")
                       .notify_via(channels)
                       .with_prescription(prescription)
                       .in_language(lang))
            for product, qty in items:
                builder.add_item(product, qty)
            order = builder.build()

            self.validator.handle(order)  # raises ValidationError on the first problem

            self._next_id += 1
            for item in order.items:  # reserve stock
                item.product.stock -= item.qty
            self.orders[order.id] = order

        self.bus.publish("order.created", order, total=order.total, delivery=order.delivery.key)
        self._process_payment(order)
        return order

    def advance(self, order_id, action):
        """Move an order through its life cycle (State pattern does the checks)."""
        order = self.get(order_id)
        if action == "pay":
            if order.status != "new":
                raise InvalidTransition("pay", order.status)
            return self._process_payment(order)
        if action not in ("prepare", "ship", "deliver", "cancel"):
            raise InvalidTransition(action, order.status)

        was_paid = order.status == "paid"
        getattr(order, action)()
        if action == "cancel":
            for item in order.items:  # give stock back
                item.product.stock += item.qty
            if was_paid and order.payment_method != "cash":
                self.bus.publish("payment.refunded", order, amount=order.total)
        return True

    def _process_payment(self, order):
        """Payment with retries; the processor is an Adapter."""
        processor = PAYMENT_METHODS[order.payment_method]()
        result = None
        for attempt in range(1, MAX_PAYMENT_ATTEMPTS + 1):
            result = processor.charge(order.total, order.id)
            order.payment_attempts.append({
                "attempt": len(order.payment_attempts) + 1,
                "method": processor.key,
                "ok": result.ok,
                "message": result.message,
                "txn": result.transaction_id,
            })
            if result.ok:
                self.bus.publish("payment.succeeded", order, txn=result.transaction_id, attempt=attempt)
                order.pay()  # State: new -> paid
                return True
        self.bus.publish("payment.failed", order, reason=result.message, attempts=MAX_PAYMENT_ATTEMPTS)
        return False

    # ------------------------------------------------------------- queries
    def get(self, order_id):
        if order_id not in self.orders:
            raise KeyError(order_id)
        return self.orders[order_id]

    def all_orders(self):
        return sorted(self.orders.values(), key=lambda o: o.id, reverse=True)

    def stats(self):
        notes = [n for o in self.orders.values() for n in o.notifications]
        return {
            "orders": len(self.orders),
            "revenue": self.analytics.revenue,
            "events": len(self.bus.log),
            "notif_ok": sum(1 for n in notes if n["ok"]),
            "notif_failed": sum(1 for n in notes if not n["ok"]),
            "retries": sum(n["attempts"] - 1 for n in notes),
            "payments_failed": self.analytics.payments_failed,
        }

    def recent_events(self, limit=40):
        return list(reversed(self.bus.log[-limit:]))
