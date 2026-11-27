import json

import pytest

from config_manager import ConfigManager
from employee_builder import DeveloperBuilder, EmployeeBuilder, InternBuilder
from payment_factory import PaymentFactory, PaymentProcessor

CARD = {"card_number": "1234567890123456", "cvv": "123"}
IBAN = {"iban": "FR7630006000011234567890189"}
PAYPAL = {"email": "a@b.com"}


# Factory -------------------------------------------------------------------
@pytest.mark.parametrize(
    "kind, details, fee",
    [("credit_card", CARD, 2.9), ("bank_transfer", IBAN, 1.5), ("paypal", PAYPAL, 3.7)],
)
def test_fees(kind, details, fee):
    result = PaymentFactory().get_processor(kind).process(100.0, details)
    assert result["success"] and result["method"] == kind
    assert result["fee"] == pytest.approx(fee)
    assert result["amount"] == pytest.approx(100 + fee)


@pytest.mark.parametrize(
    "kind, details, error",
    [
        ("credit_card", {}, "Invalid card number"),
        ("credit_card", {**CARD, "cvv": "1"}, "Invalid CVV"),
        ("bank_transfer", {"iban": "FR76"}, "Invalid IBAN"),
        ("paypal", {"email": "nope"}, "Invalid PayPal email"),
    ],
)
def test_invalid_details(kind, details, error):
    processor = PaymentFactory().get_processor(kind)
    assert processor.validate(details) is False
    assert processor.process(100.0, details) == {"success": False, "error": error}


def test_unknown_type():
    with pytest.raises(ValueError, match="Unknown payment type: cash"):
        PaymentFactory().get_processor("cash")


def test_new_method_can_be_registered():
    class FreeProcessor(PaymentProcessor):
        def validate(self, details):
            return True

        def process(self, amount, details):
            return self._success("free", amount, 0)

    factory = PaymentFactory()
    factory.register("free", FreeProcessor)
    assert factory.get_processor("free").process(5, {})["amount"] == 5


# Builder -------------------------------------------------------------------
def base_builder():
    return (
        EmployeeBuilder()
        .with_name("John", "Doe")
        .with_email("john@company.com")
        .with_job("Engineering", "Developer", 50_000)
    )


def test_build_with_defaults():
    employee = base_builder().build()
    assert employee.contract_type == "permanent"
    assert not employee.has_admin_rights


def test_senior_developer_always_has_admin_rights():
    employee = (
        base_builder()
        .with_job("Engineering", "Senior Developer", 75_000)
        .with_access(admin=False)
        .build()
    )
    assert employee.has_admin_rights


def test_presets():
    dev = DeveloperBuilder("A", "B", "a@b.com").build()
    intern = InternBuilder("C", "D", "c@d.com", "Marketing").build()
    assert dev.has_laptop and dev.has_vpn_access
    assert intern.contract_type == "internship" and not intern.has_vpn_access


@pytest.mark.parametrize(
    "builder",
    [
        EmployeeBuilder(),
        base_builder().with_email("invalid"),
        base_builder().with_job("Engineering", "Developer", -1),
        EmployeeBuilder().with_name("A", "B").with_email("a@b.com"),
    ],
)
def test_invalid_employee(builder):
    with pytest.raises(ValueError):
        builder.build()


def test_built_employee_is_not_changed_by_later_calls():
    builder = base_builder()
    first = builder.build()
    builder.with_name("Jane", "Smith")
    assert first.first_name == "John"


# Singleton -----------------------------------------------------------------
@pytest.fixture
def config_file(tmp_path):
    path = tmp_path / "config.json"
    path.write_text(json.dumps({"database": {"host": "test-db"}}))
    ConfigManager.reset_instance()
    yield path
    ConfigManager.reset_instance()


def test_single_instance_loaded_once(config_file):
    first = ConfigManager.get_instance(config_file)
    config_file.unlink()  # a second read would now fail
    assert ConfigManager.get_instance() is first
    assert first.get("database.host") == "test-db"


def test_direct_construction_is_forbidden(config_file):
    with pytest.raises(TypeError):
        ConfigManager(config_file)


def test_missing_key(config_file):
    with pytest.raises(KeyError):
        ConfigManager.get_instance(config_file).get("database.port")


def test_callers_cannot_modify_shared_config(config_file):
    config = ConfigManager.get_instance(config_file)
    config.get("database")["host"] = "hacked"
    assert config.get("database.host") == "test-db"
