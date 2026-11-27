import pytest

import hospital as h


@pytest.fixture
def actors():
    organizer = h.Organizer("Olivia", "admin")
    patient = organizer.register_patient("Paul", "secret")
    doctor = organizer.register_doctor("Dana", "secret", "GP")
    return organizer, patient, doctor


def test_login(actors):
    _, patient, _ = actors
    assert not patient.login("wrong")
    assert patient.login("secret")
    patient.logout()
    assert not patient.logged_in


def test_submit_prescribe_pay_and_forward(actors):
    organizer, patient, doctor = actors
    problem = patient.submit_problem("Headache")
    assert problem.status is h.ProblemStatus.PENDING

    prescription = organizer.consult(problem, doctor, "Rest", 30)
    assert problem.status is h.ProblemStatus.RESOLVED

    payment = organizer.collect_payment(prescription, h.CashPayment(50))
    organizer.forward_payment(payment)
    assert doctor.earnings == 30


@pytest.mark.parametrize(
    "method", [h.CashPayment(10), h.CheckPayment(""), h.CreditCardPayment("t", 10)]
)
def test_refused_payment_leaves_prescription_unpaid(actors, method):
    organizer, patient, doctor = actors
    prescription = organizer.consult(patient.submit_problem("x"), doctor, "y", 30)
    assert organizer.collect_payment(prescription, method) is None
    assert prescription.payment is None


def test_no_double_payment_or_double_forwarding(actors):
    organizer, patient, doctor = actors
    prescription = organizer.consult(patient.submit_problem("x"), doctor, "y", 30)
    payment = organizer.collect_payment(prescription, h.CheckPayment("1"))
    with pytest.raises(ValueError):
        organizer.collect_payment(prescription, h.CheckPayment("2"))
    organizer.forward_payment(payment)
    with pytest.raises(ValueError):
        organizer.forward_payment(payment)
    assert doctor.earnings == 30


def test_past_prescriptions_are_linked(actors):
    organizer, patient, doctor = actors
    first = organizer.consult(patient.submit_problem("a"), doctor, "b", 10)
    second = organizer.consult(patient.submit_problem("c"), doctor, "d", 10)
    assert second.previous is first
    assert patient.past_prescriptions() == [first, second]


def test_only_assigned_doctor_can_prescribe(actors):
    organizer, patient, doctor = actors
    other = organizer.register_doctor("Eve", "secret", "GP")
    problem = patient.submit_problem("x")
    problem.start_review(doctor)
    with pytest.raises(PermissionError):
        other.write_prescription(problem, "y", 10)
