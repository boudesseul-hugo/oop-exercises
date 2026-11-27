import pytest

import inheritance as inh
import operator_overloading as ops


def test_complex_add_and_subtract():
    a, b = ops.ComplexNumber(1, 2), ops.ComplexNumber(3, 4)
    assert a + b == ops.ComplexNumber(4, 6)
    assert a - b == ops.ComplexNumber(-2, -2)
    assert str(a - b) == "-2 - 2i"


def test_complex_rejects_other_types():
    with pytest.raises(TypeError):
        ops.ComplexNumber(1, 2) + 3


def test_person_compared_by_age():
    older = ops.Person("A", 30, "F")
    younger = ops.Person("B", 20, "M")
    assert older > younger
    assert not younger > older
    assert not older > ops.Person("C", 30, "M")


def test_vector_dot_product():
    assert ops.Vector(1, 2, 3) * ops.Vector(4, 5, 6) == 32


@pytest.mark.parametrize("cls", [ops.Circle, lambda r: ops.Point(r, 0)])
def test_all_six_comparisons(cls):
    small, big, same = cls(1), cls(2), cls(1)
    assert small < big and big > small
    assert small <= same and small >= same
    assert small == same and small != big
    assert not big <= small and not small >= big


def test_circle_rejects_negative_radius():
    with pytest.raises(ValueError):
        ops.Circle(-1)


def test_points_use_distance_from_origin():
    assert ops.Point(3, 4) == ops.Point(5, 0)
    assert ops.Point(3, 4).distance_from_origin == 5
    assert ops.Point(-6, 0) > ops.Point(3, 4)


def test_matrix_multiplication():
    left = ops.Matrix([[1, 2, 3], [4, 5, 6]])
    right = ops.Matrix([[7, 8], [9, 10], [11, 12]])
    assert left * right == ops.Matrix([[58, 64], [139, 154]])


def test_matrix_shape_errors():
    with pytest.raises(ValueError):
        ops.Matrix([[1, 2]]) * ops.Matrix([[1, 2]])
    with pytest.raises(ValueError):
        ops.Matrix([[1, 2], [3]])


def test_vehicles_override_drive():
    assert [v.drive() for v in (inh.Vehicle(), inh.Car(), inh.Bicycle())] == [
        "Driving a vehicle",
        "Driving a car",
        "Riding a bicycle",
    ]


def test_people_introduce_themselves():
    student = inh.Student("Lea", 21, "Campus", "Data Science")
    employee = inh.Employee("Max", 35, "Park Lane", "ACME")
    assert "Lea" in student.introduce() and "Data Science" in student.introduce()
    assert "Max" in employee.introduce() and "ACME" in employee.introduce()


def test_transfer_success_and_failure():
    source, target = inh.BankAccount("1", 100), inh.BankAccount("2")
    assert source.transfer(target, 60) is True
    assert (source.balance, target.balance) == (40, 60)
    assert source.transfer(target, 41) is False
    assert (source.balance, target.balance) == (40, 60)


@pytest.mark.parametrize("amount", [0, -5])
def test_amounts_must_be_positive(amount):
    account = inh.BankAccount("1", 100)
    with pytest.raises(ValueError):
        account.deposit(amount)
    with pytest.raises(ValueError):
        account.withdraw(amount)


def test_savings_interest():
    account = inh.SavingsAccount("S", 200, interest_rate=0.05)
    account.add_interest()
    assert account.check_balance() == pytest.approx(210)
