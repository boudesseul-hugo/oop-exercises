# Exercise 2: ABCD Records

Code: [`abcd_records.py`](abcd_records.py), tests: [`test_abcd_records.py`](test_abcd_records.py)

## Assumptions

- Royal members get a 10 % discount and their orders are processed first.
- An unavailable item ordered by a Royal member is back-ordered. For a Regular member that line is refused.
- The invoice covers the whole order, back-ordered items included. Each shipment has its own shipping list.
- A `Supplier` (not in the statement) restocks back-ordered items.

Mermaid has no native use case diagram, so these are drawn as flowcharts: rounded boxes are use cases, the frame is the system boundary.

## Level 1

### Task 1.1: use case diagram

```mermaid
flowchart LR
    M["👤 Member"]
    C["👤 Order Processing Clerk"]
    subgraph S["ABCD Records system"]
        PO(["Place Order"])
        VM(["Verify Membership"])
        PR(["Process Order"])
        PAY(["Make Payment"])
    end
    M --- PO
    M --- PAY
    VM --- C
    PR --- C
```

### Task 1.2: class diagram

```mermaid
classDiagram
    direction LR
    class Member {
        -member_id: str
        -name: str
        -address: str
        -member_type: str
        +place_order(items) Order
        +make_payment(amount)
    }
    class Order {
        -order_number: str
        -order_date: date
        -status: str
        -total: float
        +add_item(item, quantity)
        +calculate_total() float
    }
    class OrderProcessingClerk {
        -employee_id: str
        -name: str
        -department: str
        +verify_membership(member_id) bool
        +process_order(order)
    }
    Member "1" -- "0..*" Order : places
    OrderProcessingClerk "1" -- "0..*" Order : processes
```

## Level 2

### Task 2.1: complete use case diagram

An `include` arrow points to the use case that is always executed. An `extend` arrow points from the optional use case to the one it extends.

```mermaid
flowchart LR
    M["👤 Member"]
    RM["👤 Royal Member"]
    NM["👤 Non-Member"]
    OPC["👤 Order Processing Clerk"]
    CDC["👤 Collection Dept. Clerk"]
    subgraph S["ABCD Records system"]
        PO(["Place Order"])
        VM(["Verify Membership"])
        SMA(["Send Membership Application"])
        OUI(["Order Unavailable Items"])
        PR(["Process Order"])
        VIA(["Verify Item Availability"])
        AD(["Apply Discount"])
        PI(["Print Invoice"])
        PSL(["Print Shipping List"])
        SDR(["Save to Daily Records"])
        PAY(["Make Payment"])
    end
    RM -->|specialises| M
    M --- PO
    M --- PAY
    NM --- SMA
    PR --- OPC
    VM --- OPC
    PAY --- CDC

    PO -.->|"«include»"| VM
    PR -.->|"«include»"| VIA
    PR -.->|"«include»"| PI
    PR -.->|"«include»"| PSL
    PR -.->|"«include»"| SDR
    SMA -.->|"«extend» [not a member]"| VM
    OUI -.->|"«extend» [Royal, item unavailable]"| PO
    AD -.->|"«extend» [Royal]"| PR
    RM --- OUI
```

### Task 2.2: complete class diagram

```mermaid
classDiagram
    class Member {
        <<abstract>>
        -member_id: str
        -name: str
        -address: str
        +category() str
        +discount_rate: float
        +can_backorder: bool
    }
    class RoyalMember
    class RegularMember
    class Item {
        <<abstract>>
        -item_id: str
        -title: str
        -price: float
        -stock: int
        +format() str
        +is_available(quantity) bool
    }
    class CD {
        -artist: str
    }
    class Tape {
        -length_minutes: int
    }
    class Order {
        -order_number: str
        -order_date: date
        -status: OrderStatus
        +add_line(item, quantity)
        +total() float
    }
    class OrderLine {
        -quantity: int
        -backordered: bool
        +subtotal() float
    }
    class Invoice {
        -invoice_number: str
        -amount_due: float
        -paid: bool
    }
    class ShippingList {
        -created_on: date
        -address: str
    }
    class Payment {
        <<abstract>>
        -amount: float
        -paid_on: date
        +verify() bool
    }
    class Cash
    class Check {
        -check_number: str
    }
    class BankDraft {
        -draft_number: str
        -bank: str
    }
    class MembershipApplication {
        -applicant_name: str
        -applicant_address: str
        -sent_on: date
    }
    class OrderProcessingClerk {
        +verify_membership(member_id)
        +process_order(order)
        +restock(order, item, quantity)
    }
    class CollectionClerk {
        +collect(invoice, payment) bool
    }
    class DailyRecords {
        -path: str
        +save(order)
    }

    Member <|-- RoyalMember
    Member <|-- RegularMember
    Item <|-- CD
    Item <|-- Tape
    Payment <|-- Cash
    Payment <|-- Check
    Payment <|-- BankDraft

    Member "1" --> "0..*" Order : places
    Order "1" *-- "1..*" OrderLine
    OrderLine "0..*" --> "1" Item
    Order "1" --> "0..1" Invoice
    Order "1" --> "0..*" ShippingList
    Invoice "1" <-- "0..1" Payment : settles
    OrderProcessingClerk "1" --> "0..*" Order : processes
    OrderProcessingClerk "1" --> "0..*" MembershipApplication : sends
    CollectionClerk "1" --> "0..*" Payment : handles
    DailyRecords "1" o-- "0..*" Order : records
```

### Scenario: a Royal member orders 2 CDs (one unavailable) and pays by check

```mermaid
sequenceDiagram
    actor M as Royal member
    actor O as Order Processing Clerk
    participant Or as order : Order
    participant I as CDs : Item
    participant F as DailyRecords
    actor C as Collection Clerk

    M->>O: order CD A and CD B
    O->>O: verify_membership() : Royal
    O->>Or: create
    O->>I: is_available(CD A)
    I-->>O: yes
    O->>I: is_available(CD B)
    I-->>O: no
    O->>Or: add CD A, add CD B as back-order
    O->>Or: apply 10 % discount
    O->>F: save(order)
    O-->>M: invoice and shipping list (CD A)
    O->>C: send invoice
    M->>C: pay by check
    C->>C: verify check
    C-->>M: receipt
```

## Level 3: sequence diagrams

### 3.1 Complete order processing flow

```mermaid
sequenceDiagram
    actor M as Customer
    actor O as Order Processing Clerk
    participant I as Item
    participant F as DailyRecords
    actor C as Collection Clerk

    M->>O: send order form
    O->>O: verify_membership()
    alt not a member
        O-->>M: membership application form
    else member
        loop each ordered item
            O->>I: is_available(quantity)
            alt in stock
                O->>I: remove from stock
            else Royal member
                O->>O: mark line as back-ordered
            else Regular member
                O-->>M: item unavailable, line refused
            end
        end
        alt at least one line accepted
            opt Royal member
                O->>O: apply discount
            end
            O->>F: save(order)
            O-->>M: invoice
            opt some items in stock
                O-->>M: shipping list and parcel
            end
            O->>C: invoice to collect
        else no line accepted
            O-->>M: order rejected
        end
    end
```

### 3.2 Membership verification (success and failure)

```mermaid
sequenceDiagram
    actor M as Customer
    actor O as Order Processing Clerk
    participant R as Member register

    M->>O: order with member_id
    O->>R: find(member_id)
    alt found
        R-->>O: member (Royal or Regular)
        O-->>M: order accepted for processing
    else not found
        R-->>O: none
        O->>O: create MembershipApplication
        O-->>M: application form, order not processed
    end
```

### 3.3 Payment processing (all types)

```mermaid
sequenceDiagram
    actor M as Member
    actor C as Collection Clerk
    participant B as Bank
    participant Inv as Invoice

    M->>C: payment for invoice
    alt cash
        C->>C: check amount received
    else check
        C->>B: verify check
        B-->>C: accepted or refused
    else bank draft
        C->>B: verify draft
        B-->>C: accepted or refused
    end
    alt valid and amount is sufficient
        C->>Inv: mark as paid
        C-->>M: receipt
    else invalid
        C-->>M: payment refused
    end
```

### 3.4 Item reordering for Royal members

```mermaid
sequenceDiagram
    actor M as Royal member
    actor O as Order Processing Clerk
    participant I as Item
    actor S as Supplier

    M->>O: order an unavailable item
    O->>I: is_available(quantity)
    I-->>O: no
    O->>O: mark line as back-ordered
    O->>S: reorder(item, quantity)
    O-->>M: back-order confirmation
    S-->>O: delivery
    O->>I: add to stock
    O->>I: reserve for the back-order
    O-->>M: shipping list and parcel
```
