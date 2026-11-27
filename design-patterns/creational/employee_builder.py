"""Builder pattern: create an employee record step by step."""

from dataclasses import dataclass
from datetime import date
from typing import Self


@dataclass(frozen=True)
class Employee:
    """The product: plain data, no construction logic."""

    first_name: str
    last_name: str
    email: str
    department: str
    position: str
    salary: float
    start_date: str
    manager_id: int | None = None
    phone: str | None = None
    address: str | None = None
    emergency_contact: str | None = None
    has_parking: bool = False
    has_laptop: bool = False
    has_vpn_access: bool = False
    has_admin_rights: bool = False
    office_location: str | None = None
    contract_type: str = "permanent"


class EmployeeBuilder:
    """Every with_* method returns the builder, so calls can be chained."""

    # Business rule: these positions always receive admin rights.
    ADMIN_POSITIONS = frozenset({"Senior Developer"})

    def __init__(self) -> None:
        self._fields: dict = {}

    def _set(self, **fields) -> Self:
        self._fields.update(fields)
        return self

    def with_name(self, first_name: str, last_name: str) -> Self:
        return self._set(first_name=first_name, last_name=last_name)

    def with_email(self, email: str) -> Self:
        return self._set(email=email)

    def with_job(self, department: str, position: str, salary: float) -> Self:
        return self._set(department=department, position=position, salary=salary)

    def with_start_date(self, start_date: str) -> Self:
        return self._set(start_date=start_date)

    def with_manager(self, manager_id: int) -> Self:
        return self._set(manager_id=manager_id)

    def with_contact(
        self,
        phone: str | None = None,
        address: str | None = None,
        emergency_contact: str | None = None,
    ) -> Self:
        return self._set(
            phone=phone, address=address, emergency_contact=emergency_contact
        )

    def with_equipment(self, *, laptop: bool = False, parking: bool = False) -> Self:
        return self._set(has_laptop=laptop, has_parking=parking)

    def with_access(self, *, vpn: bool = False, admin: bool = False) -> Self:
        return self._set(has_vpn_access=vpn, has_admin_rights=admin)

    def with_office(self, office_location: str) -> Self:
        return self._set(office_location=office_location)

    def with_contract(self, contract_type: str) -> Self:
        return self._set(contract_type=contract_type)

    def build(self) -> Employee:
        """Validate everything in one place, then create the employee."""
        fields = {"start_date": date.today().isoformat(), **self._fields}

        if not fields.get("first_name") or not fields.get("last_name"):
            raise ValueError("Name is required")
        if "@" not in (fields.get("email") or ""):
            raise ValueError("Valid email is required")
        if not fields.get("department") or not fields.get("position"):
            raise ValueError("Job is required")
        if fields["salary"] < 0:
            raise ValueError("Salary cannot be negative")

        if fields["position"] in self.ADMIN_POSITIONS:
            fields["has_admin_rights"] = True

        return Employee(**fields)


class DeveloperBuilder(EmployeeBuilder):
    """Preset: engineering job with a laptop and VPN access."""

    def __init__(self, first_name: str, last_name: str, email: str) -> None:
        super().__init__()
        (
            self.with_name(first_name, last_name)
            .with_email(email)
            .with_job("Engineering", "Developer", 55_000)
            .with_equipment(laptop=True)
            .with_access(vpn=True)
        )


class InternBuilder(EmployeeBuilder):
    """Preset: internship with a laptop and no special access."""

    def __init__(
        self, first_name: str, last_name: str, email: str, department: str
    ) -> None:
        super().__init__()
        (
            self.with_name(first_name, last_name)
            .with_email(email)
            .with_job(department, "Intern", 15_000)
            .with_equipment(laptop=True)
            .with_contract("internship")
        )


def main() -> None:
    employee = (
        EmployeeBuilder()
        .with_name("John", "Doe")
        .with_email("john.doe@company.com")
        .with_job("Engineering", "Senior Developer", 75000)
        .with_equipment(laptop=True, parking=False)
        .with_access(vpn=True, admin=True)
        .build()
    )
    print(employee)
    print(DeveloperBuilder("John", "Doe", "john.doe@company.com").build())
    print(
        InternBuilder("Jane", "Smith", "jane.smith@company.com", "Marketing")
        .with_manager(42)
        .build()
    )


if __name__ == "__main__":
    main()
