"""Implementation of the final Hospital Management System class diagram."""

import hashlib
import hmac
import os
from abc import ABC, abstractmethod
from datetime import datetime
from enum import Enum
from itertools import count

_ids = count(1)


def _new_id(prefix: str) -> str:
    return f"{prefix}-{next(_ids):04d}"


class User(ABC):
    prefix = "U"

    def __init__(self, name: str, password: str) -> None:
        if not name or not password:
            raise ValueError("name and password are required")
        self.user_id = _new_id(self.prefix)
        self.name = name
        self._salt = os.urandom(16)
        self._password_hash = self._hash(password)
        self.logged_in = False

    def _hash(self, password: str) -> bytes:
        return hashlib.pbkdf2_hmac("sha256", password.encode(), self._salt, 100_000)

    def login(self, password: str) -> bool:
        self.logged_in = hmac.compare_digest(self._hash(password), self._password_hash)
        return self.logged_in

    def logout(self) -> None:
        self.logged_in = False


class ProblemStatus(Enum):
    PENDING = "pending"
    IN_REVIEW = "in-review"
    RESOLVED = "resolved"


class HealthProblem:
    def __init__(self, patient: "Patient", description: str) -> None:
        self.problem_id = _new_id("HP")
        self.patient = patient
        self.description = description
        self.status = ProblemStatus.PENDING
        self.doctor: Doctor | None = None
        self.prescription: Prescription | None = None
        self.created_at = datetime.now()
        self.resolved_at: datetime | None = None

    def start_review(self, doctor: "Doctor") -> None:
        if self.status is not ProblemStatus.PENDING:
            raise ValueError("only a pending problem can be reviewed")
        self.doctor = doctor
        self.status = ProblemStatus.IN_REVIEW

    def resolve(self, prescription: "Prescription") -> None:
        if self.status is not ProblemStatus.IN_REVIEW:
            raise ValueError("only a problem in review can be resolved")
        self.prescription = prescription
        self.status = ProblemStatus.RESOLVED
        self.resolved_at = datetime.now()


class Prescription:
    def __init__(
        self,
        problem: HealthProblem,
        doctor: "Doctor",
        solution: str,
        fee: float,
        previous: "Prescription | None" = None,
    ) -> None:
        if fee <= 0:
            raise ValueError("the fee must be positive")
        self.prescription_id = _new_id("RX")
        self.problem = problem
        self.doctor = doctor
        self.solution = solution
        self.fee = fee
        self.previous = previous
        self.issued_at = datetime.now()
        self.payment: Payment | None = None


class PaymentMethod(ABC):
    """Strategy interface: each way of paying implements pay()."""

    @abstractmethod
    def pay(self, amount: float) -> bool:
        """Return True if the money was accepted."""


class CashPayment(PaymentMethod):
    def __init__(self, tendered: float) -> None:
        self.tendered = tendered

    def pay(self, amount: float) -> bool:
        return self.tendered >= amount


class CheckPayment(PaymentMethod):
    def __init__(self, check_number: str) -> None:
        self.check_number = check_number

    def pay(self, amount: float) -> bool:
        return bool(self.check_number)


class CreditCardPayment(PaymentMethod):
    def __init__(self, card_token: str, limit: float) -> None:
        self.card_token = card_token
        self.limit = limit

    def pay(self, amount: float) -> bool:
        return amount <= self.limit


class Payment:
    def __init__(self, prescription: Prescription, method: PaymentMethod) -> None:
        self.payment_id = _new_id("PAY")
        self.prescription = prescription
        self.amount = prescription.fee
        self.method = method
        self.paid_at: datetime | None = None
        self.forwarded_at: datetime | None = None

    def execute(self) -> bool:
        if self.prescription.payment is not None:
            raise ValueError("this prescription is already paid")
        if not self.method.pay(self.amount):
            return False
        self.paid_at = datetime.now()
        self.prescription.payment = self
        return True


class Patient(User):
    prefix = "PAT"

    def __init__(self, name: str, password: str) -> None:
        super().__init__(name, password)
        self.problems: list[HealthProblem] = []

    def submit_problem(self, description: str) -> HealthProblem:
        problem = HealthProblem(self, description)
        self.problems.append(problem)
        return problem

    def past_prescriptions(self) -> list[Prescription]:
        return [p.prescription for p in self.problems if p.prescription]


class Doctor(User):
    prefix = "DOC"

    def __init__(self, name: str, password: str, speciality: str) -> None:
        super().__init__(name, password)
        self.speciality = speciality
        self.earnings = 0.0

    def write_prescription(
        self, problem: HealthProblem, solution: str, fee: float
    ) -> Prescription:
        if problem.doctor is not self:
            raise PermissionError("this problem is not assigned to this doctor")
        history = problem.patient.past_prescriptions()
        previous = history[-1] if history else None
        prescription = Prescription(problem, self, solution, fee, previous)
        problem.resolve(prescription)
        return prescription

    def receive_payment(self, payment: Payment) -> None:
        self.earnings += payment.amount


class Organizer(User):
    """Mediator between patients and doctors, and administrator."""

    prefix = "ORG"

    def __init__(self, name: str, password: str) -> None:
        super().__init__(name, password)
        self.members: dict[str, User] = {}

    def _register(self, user: User) -> None:
        self.members[user.user_id] = user

    def register_patient(self, name: str, password: str) -> Patient:
        patient = Patient(name, password)
        self._register(patient)
        return patient

    def register_doctor(self, name: str, password: str, speciality: str) -> Doctor:
        doctor = Doctor(name, password, speciality)
        self._register(doctor)
        return doctor

    def consult(
        self, problem: HealthProblem, doctor: Doctor, solution: str, fee: float
    ) -> Prescription:
        problem.start_review(doctor)
        # `solution` and `fee` are the doctor's answer to the consultation.
        return doctor.write_prescription(problem, solution, fee)

    def collect_payment(
        self, prescription: Prescription, method: PaymentMethod
    ) -> Payment | None:
        payment = Payment(prescription, method)
        return payment if payment.execute() else None

    def forward_payment(self, payment: Payment) -> None:
        if payment.paid_at is None:
            raise ValueError("cannot forward an unpaid payment")
        if payment.forwarded_at is not None:
            raise ValueError("payment already forwarded")
        payment.prescription.doctor.receive_payment(payment)
        payment.forwarded_at = datetime.now()


def main() -> None:
    organizer = Organizer("Olivia", "admin-pass")
    patient = organizer.register_patient("Paul", "patient-pass")
    doctor = organizer.register_doctor("Dana", "doctor-pass", "General medicine")

    problem = patient.submit_problem("Persistent headache")
    prescription = organizer.consult(problem, doctor, "Rest and hydrate", 30)
    payment = organizer.collect_payment(prescription, CheckPayment("000123"))
    organizer.forward_payment(payment)
    print(problem.status.value, prescription.solution, doctor.earnings)


if __name__ == "__main__":
    main()
