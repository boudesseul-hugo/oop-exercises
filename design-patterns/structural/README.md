# Structural patterns

Statement: <https://courses.dallard.tech/sys_design/structural_pattern/>

| Exercise | Code |
|---|---|
| Adapter: reporting system | [`report_adapter.py`](report_adapter.py) |
| Decorator: order pricing | [`order_decorators.py`](order_decorators.py) |

```bash
python3 report_adapter.py
python3 order_decorators.py
python3 -m pytest
```

## Adapter

**Problems identified**
1. Incompatible interfaces: the legacy system returns XML, the dashboard expects JSON.
2. The conversion is repeated in every report function.
3. The legacy library cannot be modified.
4. Business code is coupled to format conversion (and cheats by reusing the raw data).

**Solution:** `LegacyReportAdapter` wraps the legacy generator and does the XML to JSON conversion in one place.

```mermaid
classDiagram
    class ReportGeneratorInterface {
        <<interface>>
        +generate(data) str
    }
    class LegacyReportAdapter {
        -legacy: LegacyReportGenerator
        +generate(data) str
    }
    class LegacyReportGenerator {
        +generate_report(data) str
    }
    class AnalyticsDashboard {
        +display(json_data)
    }
    ReportGeneratorInterface <|.. LegacyReportAdapter
    LegacyReportAdapter o-- LegacyReportGenerator : wraps
    AnalyticsDashboard <.. ReportGeneratorInterface : receives JSON from
```

**Limit:** XML does not record types. Text that looks like a plain number (`"42"`) comes back as a number. Keys must be valid XML tag names.

## Decorator

**Problems identified**
1. Five flags and options: each new one adds a parameter.
2. One method does everything (Single Responsibility).
3. A new option means editing existing code (Open/Closed).
4. Options such as insurance cannot be reused.
5. The order of operations is hidden.

**Solution:** one decorator per option. The wrapping order *is* the order of operations. Insurance is always computed on the base price, as in the original code.

```mermaid
classDiagram
    class OrderComponent {
        <<interface>>
        +base_price: float
        +get_cost() float
        +get_description() str
    }
    class BaseOrder
    class OrderDecorator {
        <<abstract>>
        -order: OrderComponent
        -adjustment() float
    }
    class ExpressShippingDecorator
    class InsuranceDecorator
    class GiftWrapDecorator
    class DiscountDecorator {
        +percent: float
    }
    class PremiumMemberDecorator
    OrderComponent <|.. BaseOrder
    OrderComponent <|.. OrderDecorator
    OrderDecorator o-- OrderComponent : wraps
    OrderDecorator <|-- ExpressShippingDecorator
    OrderDecorator <|-- InsuranceDecorator
    OrderDecorator <|-- GiftWrapDecorator
    OrderDecorator <|-- DiscountDecorator
    OrderDecorator <|-- PremiumMemberDecorator
```
