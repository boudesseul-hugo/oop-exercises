import json

import pytest

import order_decorators as od
from report_adapter import LegacyReportAdapter, LegacyReportGenerator


def generate(data):
    return json.loads(LegacyReportAdapter(LegacyReportGenerator()).generate(data))


def test_adapter_keeps_numbers():
    data = {"total_sales": 150000, "avg_order": 121.55, "delta": -3}
    assert generate(data) == data


def test_adapter_keeps_text():
    data = {"name": "R&D <Paris>", "code": "007", "empty": "", "flag": "true"}
    assert generate(data) == data


def test_adapter_empty_report():
    assert generate({}) == {}


def test_base_order():
    assert od.BaseOrder(100).get_cost() == 100


def test_full_order_matches_legacy_total():
    order = od.BaseOrder(100.0)
    order = od.ExpressShippingDecorator(order)
    order = od.InsuranceDecorator(order)
    order = od.GiftWrapDecorator(order)
    order = od.DiscountDecorator(order, percent=15)
    order = od.PremiumMemberDecorator(order)
    assert order.get_cost() == pytest.approx(95.625)
    assert len(order.get_description().splitlines()) == 6


def test_insurance_uses_base_price_only():
    order = od.InsuranceDecorator(od.ExpressShippingDecorator(od.BaseOrder(100)))
    assert order.get_cost() == pytest.approx(120)


def test_wrapping_order_matters():
    discount_last = od.DiscountDecorator(od.GiftWrapDecorator(od.BaseOrder(100)), 10)
    discount_first = od.GiftWrapDecorator(od.DiscountDecorator(od.BaseOrder(100), 10))
    assert discount_last.get_cost() == pytest.approx(94.5)
    assert discount_first.get_cost() == pytest.approx(95)


@pytest.mark.parametrize("percent", [-1, 101])
def test_invalid_discount(percent):
    with pytest.raises(ValueError):
        od.DiscountDecorator(od.BaseOrder(100), percent)
