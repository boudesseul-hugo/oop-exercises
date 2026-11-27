import pytest

import abcd_records as abcd


@pytest.fixture
def shop(tmp_path):
    royal = abcd.RoyalMember("R1", "Alice", "Royal Road")
    regular = abcd.RegularMember("G1", "Bob", "Plain Street")
    clerk = abcd.OrderProcessingClerk(
        {"R1": royal, "G1": regular}, abcd.DailyRecords(tmp_path)
    )
    return clerk, royal, regular


def two_cd_order(member):
    available = abcd.CD("C1", "A", 10.0, stock=1)
    missing = abcd.CD("C2", "B", 20.0, stock=0)
    order = abcd.Order(member)
    order.add_line(available)
    order.add_line(missing)
    return order, missing


def test_royal_scenario(shop):
    clerk, royal, _ = shop
    order, missing = two_cd_order(royal)
    clerk.process_order(order)
    assert order.status is abcd.OrderStatus.BACKORDERED
    assert order.invoice.amount_due == 27.0
    assert abcd.CollectionClerk().collect(order.invoice, abcd.Check(27.0, "1"))

    clerk.restock(order, missing, 1)
    assert order.status is abcd.OrderStatus.SHIPPED
    assert len(order.shipping_lists) == 2
    assert missing.stock == 0


def test_regular_member_cannot_backorder(shop):
    clerk, _, regular = shop
    order, _ = two_cd_order(regular)
    clerk.process_order(order)
    assert order.status is abcd.OrderStatus.SHIPPED
    assert len(order.lines) == 1
    assert order.invoice.amount_due == 10.0


def test_order_with_nothing_available_is_rejected(shop):
    clerk, _, regular = shop
    order = abcd.Order(regular)
    order.add_line(abcd.Tape("T1", "C", 5.0))
    clerk.process_order(order)
    assert order.status is abcd.OrderStatus.REJECTED
    assert order.invoice is None


def test_non_member_is_refused(shop):
    clerk, _, _ = shop
    stranger = abcd.RegularMember("X", "Eve", "Nowhere")
    order, _ = two_cd_order(stranger)
    assert clerk.verify_membership("X") is None
    with pytest.raises(PermissionError):
        clerk.process_order(order)


def test_orders_are_saved_to_daily_file(shop, tmp_path):
    clerk, royal, _ = shop
    order, _ = two_cd_order(royal)
    clerk.process_order(order)
    (record,) = tmp_path.glob("orders-*.csv")
    assert "R1,backordered,27.00" in record.read_text()


def test_royal_orders_come_first(shop):
    clerk, royal, regular = shop
    first, second = abcd.Order(regular), abcd.Order(royal)
    assert clerk.prioritise([first, second]) == [second, first]


@pytest.mark.parametrize(
    "payment, accepted",
    [
        (abcd.Cash(50), True),
        (abcd.Check(50, "12"), True),
        (abcd.BankDraft(50, "7", "BNP"), True),
        (abcd.Cash(10), False),
        (abcd.Check(50), False),
        (abcd.BankDraft(50, "7"), False),
    ],
)
def test_payments(payment, accepted):
    invoice = abcd.Invoice(1, 40)
    assert abcd.CollectionClerk().collect(invoice, payment) is accepted
    assert invoice.paid is accepted
