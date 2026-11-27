"""Implementation of the ABCD Records class diagram."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from itertools import count
from pathlib import Path

_numbers = count(1)


# Members -----------------------------------------------------------------
@dataclass
class Member(ABC):
    member_id: str
    name: str
    address: str

    discount_rate = 0.0
    can_backorder = False
    priority = 1  # lower is served first

    @property
    @abstractmethod
    def category(self) -> str:
        """Membership class printed on documents."""


class RegularMember(Member):
    category = "Regular"


class RoyalMember(Member):
    category = "Royal"
    discount_rate = 0.10
    can_backorder = True
    priority = 0


@dataclass
class MembershipApplication:
    applicant_name: str
    applicant_address: str
    sent_on: date = field(default_factory=date.today)


# Items -------------------------------------------------------------------
@dataclass
class Item(ABC):
    item_id: str
    title: str
    price: float
    stock: int = 0

    @property
    @abstractmethod
    def format(self) -> str:
        """Physical format of the item."""

    def is_available(self, quantity: int) -> bool:
        return self.stock >= quantity


@dataclass
class CD(Item):
    artist: str = ""
    format = "CD"


@dataclass
class Tape(Item):
    length_minutes: int = 60
    format = "Tape"


# Orders ------------------------------------------------------------------
class OrderStatus(Enum):
    NEW = "new"
    SHIPPED = "shipped"
    BACKORDERED = "backordered"
    REJECTED = "rejected"


@dataclass
class OrderLine:
    item: Item
    quantity: int
    backordered: bool = False

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise ValueError("quantity must be positive")

    def subtotal(self) -> float:
        return self.item.price * self.quantity


@dataclass
class ShippingList:
    address: str
    lines: list[OrderLine]
    created_on: date = field(default_factory=date.today)


@dataclass
class Invoice:
    invoice_number: int
    amount_due: float
    paid: bool = False


class Order:
    def __init__(self, member: Member) -> None:
        self.order_number = next(_numbers)
        self.order_date = date.today()
        self.member = member
        self.lines: list[OrderLine] = []
        self.status = OrderStatus.NEW
        self.invoice: Invoice | None = None
        self.shipping_lists: list[ShippingList] = []

    def add_line(self, item: Item, quantity: int = 1) -> None:
        self.lines.append(OrderLine(item, quantity))

    def total(self) -> float:
        gross = sum(line.subtotal() for line in self.lines)
        return round(gross * (1 - self.member.discount_rate), 2)


class DailyRecords:
    """One CSV file per day, one line per order."""

    def __init__(self, folder: Path) -> None:
        self.folder = Path(folder)

    def save(self, order: Order) -> Path:
        path = self.folder / f"orders-{order.order_date.isoformat()}.csv"
        with path.open("a", encoding="utf-8") as file:
            file.write(
                f"{order.order_number},{order.member.member_id},"
                f"{order.status.value},{order.total():.2f}\n"
            )
        return path


# Payments ----------------------------------------------------------------
@dataclass
class Payment(ABC):
    amount: float

    @abstractmethod
    def verify(self) -> bool:
        """Return True if the means of payment is acceptable."""


class Cash(Payment):
    def verify(self) -> bool:
        return self.amount > 0


@dataclass
class Check(Payment):
    check_number: str = ""

    def verify(self) -> bool:
        return self.amount > 0 and bool(self.check_number)


@dataclass
class BankDraft(Payment):
    draft_number: str = ""
    bank: str = ""

    def verify(self) -> bool:
        return self.amount > 0 and bool(self.draft_number and self.bank)


# Staff -------------------------------------------------------------------
class OrderProcessingClerk:
    def __init__(self, members: dict[str, Member], records: DailyRecords) -> None:
        self.members = members
        self.records = records

    def verify_membership(self, member_id: str) -> Member | None:
        return self.members.get(member_id)

    def send_application(self, name: str, address: str) -> MembershipApplication:
        return MembershipApplication(name, address)

    @staticmethod
    def prioritise(orders: list[Order]) -> list[Order]:
        """Royal members first; otherwise keep the order of arrival."""
        return sorted(orders, key=lambda order: order.member.priority)

    def process_order(self, order: Order) -> None:
        if order.status is not OrderStatus.NEW or order.invoice:
            raise ValueError("order already processed")
        if not order.lines:
            raise ValueError("an order needs at least one line")
        if self.verify_membership(order.member.member_id) is not order.member:
            raise PermissionError("only members can place orders")

        accepted, to_ship = [], []
        for line in order.lines:
            if line.item.is_available(line.quantity):
                line.item.stock -= line.quantity
                to_ship.append(line)
            elif order.member.can_backorder:
                line.backordered = True
            else:
                continue  # refused: a Regular member cannot back-order
            accepted.append(line)
        order.lines = accepted

        if not accepted:
            order.status = OrderStatus.REJECTED
        else:
            if to_ship:
                order.shipping_lists.append(ShippingList(order.member.address, to_ship))
            waiting = any(line.backordered for line in accepted)
            order.status = OrderStatus.BACKORDERED if waiting else OrderStatus.SHIPPED
            order.invoice = Invoice(order.order_number, order.total())
        self.records.save(order)

    def restock(self, order: Order, item: Item, quantity: int) -> None:
        """Receive a delivery and ship what was waiting for it."""
        item.stock += quantity
        ready = []
        for line in order.lines:
            if (
                line.backordered
                and line.item is item
                and item.is_available(line.quantity)
            ):
                item.stock -= line.quantity
                line.backordered = False
                ready.append(line)
        if ready:
            order.shipping_lists.append(ShippingList(order.member.address, ready))
        if order.status is OrderStatus.BACKORDERED and not any(
            line.backordered for line in order.lines
        ):
            order.status = OrderStatus.SHIPPED


class CollectionClerk:
    def collect(self, invoice: Invoice, payment: Payment) -> bool:
        if invoice.paid:
            raise ValueError("invoice already paid")
        if not payment.verify() or payment.amount < invoice.amount_due:
            return False
        invoice.paid = True
        return True


def main() -> None:
    alice = RoyalMember("R1", "Alice", "1 Vinyl Street")
    clerk = OrderProcessingClerk({"R1": alice}, DailyRecords(Path(".")))

    order = Order(alice)
    order.add_line(CD("C1", "In stock", 10.0, stock=3))
    missing = CD("C2", "Out of stock", 20.0)
    order.add_line(missing)

    clerk.process_order(order)
    print(order.status.value, order.invoice.amount_due)
    print(CollectionClerk().collect(order.invoice, Check(27.0, "000042")))
    clerk.restock(order, missing, 1)
    print(order.status.value, len(order.shipping_lists))


if __name__ == "__main__":
    main()
