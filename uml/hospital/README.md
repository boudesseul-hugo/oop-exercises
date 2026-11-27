# Exercise 1: Hospital Management System

Code: [`hospital.py`](hospital.py), tests: [`test_hospital.py`](test_hospital.py)

## Assumptions

- The Organizer is the only intermediary: patients and doctors never exchange messages directly.
- One problem gets at most one prescription, and one prescription is paid once.

## Task 1: class diagram of the actors

```mermaid
classDiagram
    direction LR
    class Patient {
        -patient_id: str
        -name: str
        -password: str
        -phone: str
        +submit_problem(description) HealthProblem
        +receive_prescription(prescription)
        +pay(amount, method) Payment
    }
    class Organizer {
        -organizer_id: str
        -name: str
        -password: str
        +register_member(name, password) User
        +consult_doctor(problem, doctor) Prescription
        +forward_payment(payment, doctor)
    }
    class Doctor {
        -doctor_id: str
        -name: str
        -password: str
        -speciality: str
        +review_problem(problem)
        +write_prescription(problem, text) Prescription
        +receive_payment(payment)
    }
    Patient "0..*" -- "1" Organizer : submits to
    Organizer "1" -- "1..*" Doctor : consults
```

## Task 2: complete class diagram (6 classes)

- **Composition**: a `HealthProblem` belongs to one patient's record, and a `Prescription` only exists for one problem.
- **Inheritance**: `Cash`, `Check` and `CreditCard` are kinds of `Payment`.

```mermaid
classDiagram
    class Patient {
        -patient_id: str
        -name: str
        -password: str
        +submit_problem(description) HealthProblem
        +pay(amount) Payment
    }
    class Organizer {
        -organizer_id: str
        -name: str
        -password: str
        +register_member()
        +consult_doctor(problem, doctor)
        +send_prescription(prescription)
        +forward_payment(payment)
    }
    class Doctor {
        -doctor_id: str
        -name: str
        -speciality: str
        +write_prescription(problem, text) Prescription
        +receive_payment(payment)
    }
    class HealthProblem {
        -problem_id: str
        -description: str
        -submitted_on: date
        +assign_to(doctor)
        +resolve(prescription)
    }
    class Prescription {
        -prescription_id: str
        -solution: str
        -fee: float
        +summary() str
    }
    class Payment {
        <<abstract>>
        -payment_id: str
        -amount: float
        -paid_on: date
        +process() bool
    }
    class Cash
    class Check {
        -check_number: str
        -bank_name: str
    }
    class CreditCard {
        -card_token: str
        -expiry: date
    }

    Patient "1" *-- "0..*" HealthProblem : owns
    HealthProblem "1" *-- "0..1" Prescription : answered by
    Doctor "1" --> "0..*" Prescription : writes
    Organizer "1" --> "0..*" HealthProblem : manages
    Organizer "1" -- "1..*" Doctor : consults
    Patient "1" --> "0..*" Payment : makes
    Prescription "1" <-- "0..1" Payment : settles
    Payment <|-- Cash
    Payment <|-- Check
    Payment <|-- CreditCard
```

### Sequence diagram: submit, prescribe, pay

```mermaid
sequenceDiagram
    actor P as Patient
    participant O as Organizer
    actor D as Doctor
    participant H as problem : HealthProblem
    participant R as rx : Prescription
    participant Y as payment : Payment

    P->>+O: submit_problem(description)
    O->>H: create
    O->>+D: consult(problem)
    D->>R: create(solution, fee)
    D-->>-O: prescription
    O-->>-P: send_prescription(rx)
    P->>+O: pay(amount, method)
    O->>Y: create
    O->>Y: process()
    Y-->>O: success
    O->>D: forward_payment(payment)
    O-->>-P: receipt
```

## Task 3: advanced

### Final class diagram

Adds the `User` superclass, a payment **Strategy**, status tracking, timestamps and links to past prescriptions.

```mermaid
classDiagram
    class User {
        <<abstract>>
        -user_id: str
        -name: str
        -password_hash: str
        +login(password) bool
        +logout()
    }
    class Patient {
        +submit_problem(description) HealthProblem
        +past_prescriptions() list
    }
    class Doctor {
        -speciality: str
        +write_prescription(problem, text, fee) Prescription
        +receive_payment(payment)
    }
    class Organizer {
        +register_patient(name, password) Patient
        +register_doctor(name, password, speciality) Doctor
        +consult(problem, doctor, solution, fee) Prescription
        +collect_payment(prescription, method) Payment
        +forward_payment(payment)
    }
    class HealthProblem {
        -description: str
        -status: ProblemStatus
        -created_at: datetime
        -resolved_at: datetime
        +start_review(doctor)
        +resolve(prescription)
    }
    class ProblemStatus {
        <<enumeration>>
        PENDING
        IN_REVIEW
        RESOLVED
    }
    class Prescription {
        -solution: str
        -fee: float
        -issued_at: datetime
    }
    class Payment {
        -amount: float
        -paid_at: datetime
        -forwarded_at: datetime
        +execute() bool
    }
    class PaymentMethod {
        <<interface>>
        +pay(amount) bool
    }
    class CashPayment
    class CheckPayment
    class CreditCardPayment

    User <|-- Patient
    User <|-- Doctor
    User <|-- Organizer
    Patient "1" *-- "0..*" HealthProblem
    HealthProblem --> "1" ProblemStatus
    HealthProblem "1" *-- "0..1" Prescription
    Doctor "1" --> "0..*" Prescription : writes
    Prescription "0..*" --> "0..1" Prescription : previous
    Prescription "1" <-- "0..1" Payment : settles
    Payment --> "1" PaymentMethod : strategy
    PaymentMethod <|.. CashPayment
    PaymentMethod <|.. CheckPayment
    PaymentMethod <|.. CreditCardPayment
    Organizer "1" --> "0..*" Payment : forwards
```

### System sequence diagram 1: patient registration

```mermaid
sequenceDiagram
    actor O as Organizer
    participant S as :System
    actor P as New patient

    P->>O: request membership(name, contact)
    O->>S: login(organizer_id, password)
    S-->>O: authenticated
    O->>S: register_patient(name, password)
    alt data is valid
        S-->>O: member_id
        O-->>P: member_id and initial password
    else missing or invalid data
        S-->>O: error
        O-->>P: ask for correct information
    end
```

### System sequence diagram 2: consultation flow

```mermaid
sequenceDiagram
    actor P as Patient
    participant S as :System
    actor O as Organizer
    actor D as Doctor

    P->>S: submit_problem(description)
    S-->>P: problem_id (PENDING)
    O->>S: read_pending_problems()
    S-->>O: list of problems
    O->>S: assign_doctor(problem_id, doctor_id)
    S-->>D: consultation request (IN_REVIEW)
    D->>S: write_prescription(problem_id, solution, fee)
    S-->>O: prescription ready (RESOLVED)
    O->>S: send_prescription(prescription_id)
    S-->>P: prescription
```

### System sequence diagram 3: payment processing

```mermaid
sequenceDiagram
    actor P as Patient
    participant S as :System
    actor O as Organizer
    actor D as Doctor

    P->>S: pay(prescription_id, method)
    alt cash
        S-->>O: confirm cash received
        O->>S: confirm
    else check
        S-->>O: verify check
        O->>S: accept or reject
    else credit card
        S->>S: authorise card
    end
    alt payment accepted
        S-->>P: receipt
        O->>S: forward_payment(payment_id)
        S-->>D: payment received
    else payment rejected
        S-->>P: payment refused, choose another method
    end
```

## Questions to consider

**How would you handle a patient consulting multiple doctors?**
A patient already can, through different problems. For several opinions on the *same* problem, add a `Consultation` class between `HealthProblem` and `Doctor` (date, notes, optional prescription), with `HealthProblem "1" --> "1..*" Consultation`.

**Should prescriptions be reusable? How would you model that?**
An issued prescription is a medical record, so it should not be edited or reused. A renewal creates a *new* prescription that points to the earlier one (the `previous` link). If doctors need reusable text, model a separate `PrescriptionTemplate` that is copied (Prototype pattern).

**What design pattern fits the payment system?**
Strategy: `Payment` delegates to a `PaymentMethod`, so a new method is a new class and `Payment` does not change (Open/Closed principle). A small factory can build the method from the patient's choice. The Organizer also behaves like a Mediator between patients and doctors.

**How do you ensure data integrity when payments are processed?**
- Record and update a payment in one database transaction.
- Refuse a second payment for the same prescription (unique constraint, idempotency key).
- Check that the amount equals the prescription fee.
- Forward money only after the payment succeeded, and only once.
- Never delete payment records: keep timestamps and an audit trail.
- Do not store card numbers, only a token from the payment provider.
