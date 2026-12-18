"""PATTERN: Builder (creational).

Instead of Order(id, name, phone, email, address, items, delivery, payment,
channels, prescription, lang) we assemble the order step by step:

    order = (OrderBuilder()
             .with_id(1001)
             .for_customer("Aidar", "+7 701 000 00 00", "a@mail.kz")
             .deliver_to("Almaty, Abay 10")
             .add_item(pizza, 2)
             .with_delivery(ExpressDelivery())
             .pay_with("card")
             .notify_via(["email", "sms"])
             .build())
"""
from .models import Order, OrderItem


class OrderBuilder:
    def __init__(self):
        self._id = None
        self._name = self._phone = self._email = ""
        self._address = ""
        self._items = []
        self._delivery = None
        self._payment = "card"
        self._channels = []
        self._prescription = ""
        self._lang = "en"

    def with_id(self, order_id):
        self._id = order_id
        return self

    def for_customer(self, name, phone, email):
        self._name, self._phone, self._email = name.strip(), phone.strip(), email.strip()
        return self

    def deliver_to(self, address):
        self._address = address.strip()
        return self

    def add_item(self, product, qty):
        if qty > 0:
            self._items.append(OrderItem(product, qty))
        return self

    def with_delivery(self, strategy):
        self._delivery = strategy
        return self

    def pay_with(self, method):
        self._payment = method
        return self

    def notify_via(self, channels):
        self._channels = list(channels)
        return self

    def with_prescription(self, code):
        self._prescription = (code or "").strip().upper()
        return self

    def in_language(self, lang):
        self._lang = lang
        return self

    def build(self) -> Order:
        if self._id is None or self._delivery is None:
            raise ValueError("Order id and delivery strategy are required")
        return Order(self._id, self._name, self._phone, self._email, self._address,
                     self._items, self._delivery, self._payment, self._channels,
                     self._prescription, self._lang)
