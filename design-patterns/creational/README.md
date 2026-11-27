# Creational patterns

Statement: <https://courses.dallard.tech/sys_design/creational_pattern/>

| Exercise | Code |
|---|---|
| Factory: payment system | [`payment_factory.py`](payment_factory.py) |
| Builder: employee onboarding | [`employee_builder.py`](employee_builder.py) |
| Singleton: configuration manager | [`config_manager.py`](config_manager.py), [`config.json`](config.json) |

```bash
python3 payment_factory.py
python3 employee_builder.py
python3 config_manager.py
python3 -m pytest
```

## Factory

**Problem:** one function with an `if/elif` chain must be edited for every new payment method, which breaks the Open/Closed principle and makes each method hard to test alone.

**Solution:** each method is a class implementing `PaymentProcessor`. The factory maps names to classes with a dictionary, and `register` adds new ones.

```mermaid
classDiagram
    class PaymentProcessor {
        <<abstract>>
        +validate(details) bool
        +process(amount, details) dict
    }
    class CreditCardProcessor
    class BankTransferProcessor
    class PayPalProcessor
    class PaymentFactory {
        -processors: dict
        +register(payment_type, processor)
        +get_processor(payment_type) PaymentProcessor
    }
    PaymentProcessor <|-- CreditCardProcessor
    PaymentProcessor <|-- BankTransferProcessor
    PaymentProcessor <|-- PayPalProcessor
    PaymentFactory ..> PaymentProcessor : creates
```

An unknown payment type now raises `ValueError` (the old function returned an error dictionary), because the factory must return a processor.

## Builder

**Problem:** 17 positional arguments, unreadable `True, False` flags, and business rules that depend on the caller remembering them.

**Solution:** named, chainable methods. Validation and the rule "a Senior Developer gets admin rights" live in `build()`.

```mermaid
classDiagram
    class Employee {
        <<dataclass>>
        +first_name: str
        +last_name: str
        +email: str
        +department: str
        +position: str
        +salary: float
        +start_date: str
        +contract_type: str
        ...
    }
    class EmployeeBuilder {
        -fields: dict
        +with_name(first, last) Self
        +with_email(email) Self
        +with_job(department, position, salary) Self
        +with_start_date(date) Self
        +with_manager(manager_id) Self
        +with_contact(phone, address, emergency_contact) Self
        +with_equipment(laptop, parking) Self
        +with_access(vpn, admin) Self
        +with_office(location) Self
        +with_contract(contract_type) Self
        +build() Employee
    }
    class DeveloperBuilder
    class InternBuilder
    EmployeeBuilder ..> Employee : builds
    EmployeeBuilder <|-- DeveloperBuilder
    EmployeeBuilder <|-- InternBuilder
```

The start date defaults to today, so the usage example of the statement works as written.

## Singleton

**Problems identified**
1. The file is read on every call (wasted I/O).
2. Each module holds its own copy, so there is no shared state.
3. A change made by one module is invisible to the others.
4. There is no single place to replace the configuration in tests.

**Solution:** `ConfigManager.get_instance()` loads the file on the first call and then returns the same object. A lock makes the first creation thread-safe, `get` returns copies, and `reset_instance` lets tests start fresh.

```mermaid
classDiagram
    class ConfigManager {
        -instance: ConfigManager$
        -data: dict
        +get_instance(path) ConfigManager$
        +reset_instance()$
        +get(key) Any
    }
    ConfigManager --> ConfigManager : single instance
```

`config.json` only holds the sample values of the statement. A real API key must never be committed.
