"""PATTERN: Chain of Responsibility (behavioral).

Every check is a separate handler. The order goes through the chain and
stops at the first handler that finds a problem:

    CartNotEmpty -> Contacts -> Address -> Channels -> Stock -> Prescription -> MinAmount
"""
import re
from abc import ABC, abstractmethod

from i18n import money


class ValidationError(Exception):
    def __init__(self, code, **params):
        super().__init__(code)
        self.code = code  # translation key, e.g. "error.stock"
        self.params = params


class Validator(ABC):
    def __init__(self):
        self._next = None

    def set_next(self, handler):
        self._next = handler
        return handler  # allows a.set_next(b).set_next(c)

    def handle(self, order):
        self.check(order)
        if self._next:
            self._next.handle(order)

    @abstractmethod
    def check(self, order):
        ...


class CartNotEmptyValidator(Validator):
    def check(self, order):
        if not order.items:
            raise ValidationError("error.empty")


class ContactsValidator(Validator):
    def check(self, order):
        digits = re.sub(r"\D", "", order.phone)
        if len(order.customer_name) < 2 or len(digits) < 10 or "@" not in order.email:
            raise ValidationError("error.contacts")


class AddressValidator(Validator):
    def check(self, order):
        if order.delivery.key != "pickup" and len(order.address) < 5:
            raise ValidationError("error.address")


class ChannelsValidator(Validator):
    def check(self, order):
        if not order.channels:
            raise ValidationError("error.channels")


class StockValidator(Validator):
    def check(self, order):
        for item in order.items:
            if item.qty > item.product.stock:
                raise ValidationError("error.stock", product=item.product.title(order.lang))


class PrescriptionValidator(Validator):
    PATTERN = re.compile(r"^RX-\d{6}$")

    def check(self, order):
        if order.needs_prescription and not self.PATTERN.match(order.prescription):
            raise ValidationError("error.prescription")


class MinAmountValidator(Validator):
    MIN_AMOUNT = 1500

    def check(self, order):
        if order.subtotal < self.MIN_AMOUNT:
            raise ValidationError("error.min_amount", min=money(self.MIN_AMOUNT))


def build_validation_chain() -> Validator:
    head = CartNotEmptyValidator()
    (head.set_next(ContactsValidator())
         .set_next(AddressValidator())
         .set_next(ChannelsValidator())
         .set_next(StockValidator())
         .set_next(PrescriptionValidator())
         .set_next(MinAmountValidator()))
    return head
