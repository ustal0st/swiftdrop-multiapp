"""PATTERNS: Singleton (creational) + Observer (behavioral, the "Subject" side).

The EventBus is the heart of the event-driven architecture (topic 14):
an order does not call notification / analytics code directly, it only
publishes events. Everyone who is interested subscribes to them.
"""
import threading
from collections import defaultdict
from datetime import datetime


class Event:
    """One message that travels through the bus."""

    __slots__ = ("type", "order_id", "data", "time")

    def __init__(self, event_type, order_id, data):
        self.type = event_type
        self.order_id = order_id
        self.data = data
        self.time = datetime.now()

    def details(self):
        return ", ".join(f"{k}={v}" for k, v in self.data.items())


class EventBus:
    """SINGLETON: the whole application shares exactly one EventBus.

    OBSERVER: services call subscribe(); publish() notifies every subscriber.
    """

    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:  # thread-safe: Flask serves requests in threads
                if cls._instance is None:
                    instance = super().__new__(cls)
                    instance._subscribers = defaultdict(list)
                    instance.log = []
                    cls._instance = instance
        return cls._instance

    def subscribe(self, event_type, handler):
        """Register an observer. event_type="*" means "all events"."""
        self._subscribers[event_type].append(handler)

    def publish(self, event_type, order, **data):
        """Notify every observer subscribed to this event type."""
        event = Event(event_type, order.id, data)
        self.log.append(event)
        for handler in self._subscribers[event_type] + self._subscribers["*"]:
            handler(event, order)
        return event
