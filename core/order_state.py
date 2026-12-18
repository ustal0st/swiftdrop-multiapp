"""PATTERN: State (behavioral).

Each order status is a separate class. A status decides which actions are
allowed and which status comes next. Invalid actions raise InvalidTransition.

    new -> paid -> preparing -> delivering -> delivered
     \\------\\--> cancelled
"""
from abc import ABC


class InvalidTransition(Exception):
    def __init__(self, action, state):
        super().__init__(f"Action '{action}' is not allowed in state '{state}'")
        self.action = action
        self.state = state


class OrderState(ABC):
    key = ""
    actions = ()  # actions the UI may offer in this state

    # By default every action is forbidden - subclasses allow only valid ones.
    def pay(self, order):
        raise InvalidTransition("pay", self.key)

    def prepare(self, order):
        raise InvalidTransition("prepare", self.key)

    def ship(self, order):
        raise InvalidTransition("ship", self.key)

    def deliver(self, order):
        raise InvalidTransition("deliver", self.key)

    def cancel(self, order):
        raise InvalidTransition("cancel", self.key)


class NewState(OrderState):
    key, actions = "new", ("pay", "cancel")

    def pay(self, order):
        order.set_state(PaidState())

    def cancel(self, order):
        order.set_state(CancelledState())


class PaidState(OrderState):
    key, actions = "paid", ("prepare", "cancel")

    def prepare(self, order):
        order.set_state(PreparingState())

    def cancel(self, order):
        order.set_state(CancelledState())


class PreparingState(OrderState):
    key, actions = "preparing", ("ship",)

    def ship(self, order):
        order.set_state(DeliveringState())


class DeliveringState(OrderState):
    key, actions = "delivering", ("deliver",)

    def deliver(self, order):
        order.set_state(DeliveredState())


class DeliveredState(OrderState):
    key, actions = "delivered", ()


class CancelledState(OrderState):
    key, actions = "cancelled", ()


FLOW = ["new", "paid", "preparing", "delivering", "delivered"]
