"""PATTERN: Adapter (structural).

Two "third-party" payment SDKs have different, incompatible APIs.
Adapters convert them into one interface: PaymentProcessor.charge().
"""
import random
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class PaymentResult:
    ok: bool
    transaction_id: str
    message: str


class PaymentProcessor(ABC):
    """Target interface - the only one our system knows about."""

    key = ""
    icon = ""

    @abstractmethod
    def charge(self, amount: int, order_id: int) -> PaymentResult:
        ...


# ------------------------------------------------ third-party code (Adaptees)
class ForeignCardGateway:
    """Simulated card gateway SDK: amount in tiyn (1/100 tenge), returns a dict."""

    def make_transaction(self, amount_tiyn, currency, reference):
        if random.random() < 0.25:
            return {"code": 51, "status": "DECLINED"}
        return {"code": 0, "status": "APPROVED", "rrn": uuid.uuid4().hex[:12].upper()}


class LocalQRWallet:
    """Simulated QR-wallet API: amount as float, returns a tuple (ok, info)."""

    def create_invoice(self, sum_kzt: float, comment: str):
        if random.random() < 0.15:
            return False, "wallet timeout"
        return True, "QR-" + uuid.uuid4().hex[:8].upper()


# ----------------------------------------------------------------- ADAPTERS
class CardPaymentAdapter(PaymentProcessor):
    key, icon = "card", "💳"

    def __init__(self, gateway=None):
        self._gateway = gateway or ForeignCardGateway()

    def charge(self, amount, order_id):
        response = self._gateway.make_transaction(amount * 100, "KZT", f"ORDER-{order_id}")
        ok = response["status"] == "APPROVED"
        return PaymentResult(ok, response.get("rrn", ""), f"card: {response['status']}")


class QRWalletAdapter(PaymentProcessor):
    key, icon = "qr", "📱"

    def __init__(self, wallet=None):
        self._wallet = wallet or LocalQRWallet()

    def charge(self, amount, order_id):
        ok, info = self._wallet.create_invoice(float(amount), f"SwiftDrop order {order_id}")
        return PaymentResult(ok, info if ok else "", "qr: paid" if ok else f"qr: {info}")


class CashOnDelivery(PaymentProcessor):
    """Already matches the interface - no adapter needed."""

    key, icon = "cash", "💵"

    def charge(self, amount, order_id):
        return PaymentResult(True, f"CASH-{order_id}", "cash: pay to courier")


PAYMENT_METHODS = {cls.key: cls for cls in (CardPaymentAdapter, QRWalletAdapter, CashOnDelivery)}
