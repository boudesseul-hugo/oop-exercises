"""Factory pattern: one processor class per payment method."""

from abc import ABC, abstractmethod


class PaymentProcessor(ABC):
    """Interface that every payment method must implement."""

    @abstractmethod
    def validate(self, details: dict) -> bool:
        """Return True if the payment details are acceptable."""

    @abstractmethod
    def process(self, amount: float, details: dict) -> dict:
        """Charge the amount plus fees and describe the result."""

    @staticmethod
    def _success(method: str, amount: float, fee: float) -> dict:
        return {"success": True, "method": method, "amount": amount + fee, "fee": fee}

    @staticmethod
    def _failure(error: str) -> dict:
        return {"success": False, "error": error}


class CreditCardProcessor(PaymentProcessor):
    FEE_RATE = 0.029

    def validate(self, details: dict) -> bool:
        return self._error(details) is None

    def process(self, amount: float, details: dict) -> dict:
        if error := self._error(details):
            return self._failure(error)
        return self._success("credit_card", amount, amount * self.FEE_RATE)

    @staticmethod
    def _error(details: dict) -> str | None:
        card_number = details.get("card_number")
        cvv = details.get("cvv")
        if not card_number or len(card_number) != 16:
            return "Invalid card number"
        if not cvv or len(cvv) != 3:
            return "Invalid CVV"
        return None


class BankTransferProcessor(PaymentProcessor):
    FLAT_FEE = 1.50

    def validate(self, details: dict) -> bool:
        iban = details.get("iban")
        return bool(iban) and len(iban) >= 15

    def process(self, amount: float, details: dict) -> dict:
        if not self.validate(details):
            return self._failure("Invalid IBAN")
        return self._success("bank_transfer", amount, self.FLAT_FEE)


class PayPalProcessor(PaymentProcessor):
    FEE_RATE = 0.034
    FLAT_FEE = 0.30

    def validate(self, details: dict) -> bool:
        email = details.get("email")
        return bool(email) and "@" in email

    def process(self, amount: float, details: dict) -> dict:
        if not self.validate(details):
            return self._failure("Invalid PayPal email")
        fee = amount * self.FEE_RATE + self.FLAT_FEE
        return self._success("paypal", amount, fee)


class PaymentFactory:
    """Turn a payment type name into the matching processor."""

    def __init__(self) -> None:
        self._processors: dict[str, type[PaymentProcessor]] = {
            "credit_card": CreditCardProcessor,
            "bank_transfer": BankTransferProcessor,
            "paypal": PayPalProcessor,
        }

    def register(self, payment_type: str, processor: type[PaymentProcessor]) -> None:
        """Add a payment method without modifying this class."""
        self._processors[payment_type] = processor

    def get_processor(self, payment_type: str) -> PaymentProcessor:
        try:
            return self._processors[payment_type]()
        except KeyError:
            raise ValueError(f"Unknown payment type: {payment_type}") from None


def main() -> None:
    factory = PaymentFactory()
    card = {"card_number": "1234567890123456", "cvv": "123"}
    print(factory.get_processor("credit_card").process(100.0, card))
    transfer = {"iban": "FR7630006000011234567890189", "bic": "BNPAFRPP"}
    print(factory.get_processor("bank_transfer").process(100.0, transfer))


if __name__ == "__main__":
    main()
