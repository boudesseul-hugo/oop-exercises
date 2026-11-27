"""OOP problems, part 2: inheritance."""


# Problem 1
class Vehicle:
    def drive(self) -> str:
        return "Driving a vehicle"


class Car(Vehicle):
    def drive(self) -> str:
        return "Driving a car"


class Bicycle(Vehicle):
    def drive(self) -> str:
        return "Riding a bicycle"


# Problem 2
class Person:
    def __init__(self, name: str, age: int, address: str) -> None:
        self.name = name
        self.age = age
        self.address = address

    def introduce(self) -> str:
        return f"Hi, I am {self.name}, {self.age} years old, living at {self.address}."


class Student(Person):
    def __init__(self, name: str, age: int, address: str, field_of_study: str) -> None:
        super().__init__(name, age, address)
        self.field_of_study = field_of_study

    def introduce(self) -> str:
        return f"{super().introduce()} I study {self.field_of_study}."


class Employee(Person):
    def __init__(self, name: str, age: int, address: str, company: str) -> None:
        super().__init__(name, age, address)
        self.company = company

    def introduce(self) -> str:
        return f"{super().introduce()} I work at {self.company}."


# Problem 3
class BankAccount:
    def __init__(self, account_number: str, balance: float = 0) -> None:
        if balance < 0:
            raise ValueError("the opening balance cannot be negative")
        self.account_number = account_number
        self.balance = balance

    @staticmethod
    def _check_amount(amount: float) -> None:
        if amount <= 0:
            raise ValueError("the amount must be positive")

    def deposit(self, amount: float) -> None:
        self._check_amount(amount)
        self.balance += amount

    def withdraw(self, amount: float) -> bool:
        """Return False, leaving the balance unchanged, if funds are insufficient."""
        self._check_amount(amount)
        if amount > self.balance:
            return False
        self.balance -= amount
        return True

    def transfer(self, destination: "BankAccount", amount: float) -> bool:
        """Move money to another account. Return False if funds are insufficient."""
        if not self.withdraw(amount):
            return False
        destination.deposit(amount)
        return True


class SavingsAccount(BankAccount):
    def __init__(
        self, account_number: str, balance: float = 0, interest_rate: float = 0.02
    ) -> None:
        super().__init__(account_number, balance)
        if interest_rate < 0:
            raise ValueError("the interest rate cannot be negative")
        self.interest_rate = interest_rate  # 0.02 means 2 %

    def add_interest(self) -> None:
        self.balance += self.balance * self.interest_rate

    def check_balance(self) -> float:
        return self.balance


def main() -> None:
    for vehicle in (Vehicle(), Car(), Bicycle()):
        print(vehicle.drive())

    for person in (
        Person("Sam", 40, "1 Main Street"),
        Student("Lea", 21, "2 Campus Road", "Data Science"),
        Employee("Max", 35, "3 Park Lane", "ACME"),
    ):
        print(person.introduce())

    savings = SavingsAccount("S-001", 1000, interest_rate=0.05)
    current = BankAccount("C-001", 100)
    savings.add_interest()
    print(savings.transfer(current, 500), savings.check_balance(), current.balance)
    print(current.transfer(savings, 10_000))


if __name__ == "__main__":
    main()
