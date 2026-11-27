"""Decorator pattern: each pricing option wraps an order."""

from abc import ABC, abstractmethod


class OrderComponent(ABC):
    @property
    @abstractmethod
    def base_price(self) -> float:
        """Price of the goods alone (needed to compute the insurance)."""

    @abstractmethod
    def get_cost(self) -> float:
        """Total price including every option applied so far."""

    @abstractmethod
    def get_description(self) -> str:
        """One line per element of the price."""


class BaseOrder(OrderComponent):
    def __init__(self, base_price: float) -> None:
        if base_price < 0:
            raise ValueError("price cannot be negative")
        self._base_price = base_price

    @property
    def base_price(self) -> float:
        return self._base_price

    def get_cost(self) -> float:
        return self._base_price

    def get_description(self) -> str:
        return f"Base price: {self._base_price:.2f}€"


class OrderDecorator(OrderComponent):
    """Wraps another component. Subclasses only say what they change."""

    label = ""

    def __init__(self, order: OrderComponent) -> None:
        self._order = order

    @property
    def base_price(self) -> float:
        return self._order.base_price

    @abstractmethod
    def _adjustment(self) -> float:
        """Amount added to (positive) or removed from (negative) the cost."""

    def get_cost(self) -> float:
        return self._order.get_cost() + self._adjustment()

    def get_description(self) -> str:
        line = f"{self.label}: {self._adjustment():+.2f}€"
        return f"{self._order.get_description()}\n{line}"


class ExpressShippingDecorator(OrderDecorator):
    label = "Express shipping"

    def _adjustment(self) -> float:
        return 15.00


class InsuranceDecorator(OrderDecorator):
    label = "Insurance (5%)"

    def _adjustment(self) -> float:
        return self.base_price * 0.05


class GiftWrapDecorator(OrderDecorator):
    label = "Gift wrap"

    def _adjustment(self) -> float:
        return 5.00


class DiscountDecorator(OrderDecorator):
    def __init__(self, order: OrderComponent, percent: float) -> None:
        if not 0 <= percent <= 100:
            raise ValueError("percent must be between 0 and 100")
        super().__init__(order)
        self.percent = percent
        self.label = f"Discount ({percent}%)"

    def _adjustment(self) -> float:
        return -self._order.get_cost() * self.percent / 100


class PremiumMemberDecorator(OrderDecorator):
    label = "Premium member (10%)"

    def _adjustment(self) -> float:
        return -self._order.get_cost() * 0.10


def main() -> None:
    order: OrderComponent = BaseOrder(100.00)
    order = ExpressShippingDecorator(order)
    order = InsuranceDecorator(order)
    order = GiftWrapDecorator(order)
    order = DiscountDecorator(order, percent=15)
    order = PremiumMemberDecorator(order)

    print(order.get_description())
    print(f"Total: {order.get_cost():.2f}€")


if __name__ == "__main__":
    main()
