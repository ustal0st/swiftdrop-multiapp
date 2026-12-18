"""Metadata for the /patterns page. Code snippets are read live from the classes."""
import inspect

from core.builder import OrderBuilder
from core.event_bus import EventBus
from core.facade import DeliveryFacade
from core.notifications import NotifierFactory, RetryDecorator
from core.order_state import NewState, OrderState
from core.payments import CardPaymentAdapter, PaymentProcessor
from core.pricing import DeliveryStrategy, ExpressDelivery
from core.services import NotificationService
from core.validation import PrescriptionValidator, Validator

PATTERNS = [
    # key, category, icon, file / classes, objects whose source is shown
    ("singleton", "creational", "🧭", "core/event_bus.py → EventBus", [EventBus]),
    ("factory_method", "creational", "🏭", "core/notifications.py → NotifierFactory", [NotifierFactory]),
    ("builder", "creational", "🧱", "core/builder.py → OrderBuilder", [OrderBuilder]),
    ("adapter", "structural", "🔌", "core/payments.py → CardPaymentAdapter, QRWalletAdapter",
     [PaymentProcessor, CardPaymentAdapter]),
    ("decorator", "structural", "🎁", "core/notifications.py → RetryDecorator, LoggingDecorator", [RetryDecorator]),
    ("facade", "structural", "🏛️", "core/facade.py → DeliveryFacade", [DeliveryFacade.place_order]),
    ("observer", "behavioral", "📡", "core/event_bus.py + core/services.py", [NotificationService]),
    ("strategy", "behavioral", "🧮", "core/pricing.py → DeliveryStrategy", [DeliveryStrategy, ExpressDelivery]),
    ("state", "behavioral", "🚦", "core/order_state.py → OrderState", [OrderState, NewState]),
    ("chain", "behavioral", "⛓️", "core/validation.py → Validator", [Validator, PrescriptionValidator]),
]

MAX_LINES = 45


def _source(obj):
    lines = inspect.getsource(obj).splitlines()
    if len(lines) > MAX_LINES:
        lines = lines[:MAX_LINES] + ["    ..."]
    # remove common indentation (methods are indented)
    indent = min((len(l) - len(l.lstrip()) for l in lines if l.strip()), default=0)
    return "\n".join(l[indent:] for l in lines)


def get_patterns():
    return [
        {"key": key, "category": cat, "icon": icon, "where": where,
         "code": "\n\n".join(_source(o) for o in objs)}
        for key, cat, icon, where, objs in PATTERNS
    ]
