"""Domain models. Order is the *Context* of the State pattern."""
from dataclasses import dataclass
from datetime import datetime

from .event_bus import EventBus
from .order_state import NewState


@dataclass
class Product:
    id: str
    category: str  # "food" | "pharmacy"
    emoji: str
    price: int  # tenge
    name: dict  # {"en": ..., "ru": ...}
    desc: dict
    needs_prescription: bool = False
    stock: int = 50

    def title(self, lang):
        return self.name.get(lang, self.name["en"])

    def description(self, lang):
        return self.desc.get(lang, self.desc["en"])


@dataclass
class OrderItem:
    product: Product
    qty: int

    @property
    def subtotal(self):
        return self.product.price * self.qty


class Order:
    def __init__(self, order_id, customer_name, phone, email, address, items,
                 delivery, payment_method, channels, prescription, lang):
        self.id = order_id
        self.customer_name = customer_name
        self.phone = phone
        self.email = email
        self.address = address
        self.items = items
        self.delivery = delivery  # a DeliveryStrategy object (Strategy pattern)
        self.payment_method = payment_method
        self.channels = channels
        self.prescription = prescription
        self.lang = lang
        self.created_at = datetime.now()
        self.delivery_fee = delivery.calculate(self.subtotal)

        self.state = NewState()
        self.history = [(self.created_at, "new")]
        self.notifications = []  # filled by LoggingDecorator
        self.payment_attempts = []
        self.events = []  # filled by AuditLogger (observer)

    # ---- computed values
    @property
    def subtotal(self):
        return sum(item.subtotal for item in self.items)

    @property
    def total(self):
        return self.subtotal + self.delivery_fee

    @property
    def status(self):
        return self.state.key

    @property
    def actions(self):
        return self.state.actions

    @property
    def needs_prescription(self):
        return any(item.product.needs_prescription for item in self.items)

    # ---- State pattern: the order delegates actions to its current state
    def set_state(self, new_state):
        old = self.state
        self.state = new_state
        self.history.append((datetime.now(), new_state.key))
        EventBus().publish("order.status_changed", self, old=old.key, new=new_state.key)

    def pay(self):
        self.state.pay(self)

    def prepare(self):
        self.state.prepare(self)

    def ship(self):
        self.state.ship(self)

    def deliver(self):
        self.state.deliver(self)

    def cancel(self):
        self.state.cancel(self)
