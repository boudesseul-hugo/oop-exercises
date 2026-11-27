"""OOP problems, part 1: operator overloading.

The exercise sheet numbers the problems 1, 2, 4, 5, 6, 7 (there is no problem 3).
Each comparison method returns NotImplemented for unrelated types, so Python
raises a clear TypeError instead of failing somewhere inside the method.
"""

import math


# Problem 1
class ComplexNumber:
    def __init__(self, real: float, imag: float = 0) -> None:
        self.real = real
        self.imag = imag

    def __add__(self, other: object) -> "ComplexNumber":
        if not isinstance(other, ComplexNumber):
            return NotImplemented
        return ComplexNumber(self.real + other.real, self.imag + other.imag)

    def __sub__(self, other: object) -> "ComplexNumber":
        if not isinstance(other, ComplexNumber):
            return NotImplemented
        return ComplexNumber(self.real - other.real, self.imag - other.imag)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, ComplexNumber):
            return NotImplemented
        return (self.real, self.imag) == (other.real, other.imag)

    def __hash__(self) -> int:
        return hash((self.real, self.imag))

    def __repr__(self) -> str:
        return f"ComplexNumber({self.real}, {self.imag})"

    def __str__(self) -> str:
        sign = "+" if self.imag >= 0 else "-"
        return f"{self.real} {sign} {abs(self.imag)}i"


# Problem 2
class Person:
    def __init__(self, name: str, age: int, gender: str) -> None:
        self.name = name
        self.age = age
        self.gender = gender

    def __gt__(self, other: object) -> bool:
        if not isinstance(other, Person):
            return NotImplemented
        return self.age > other.age

    def __repr__(self) -> str:
        return f"Person({self.name!r}, {self.age}, {self.gender!r})"


# Problem 4
class Vector:
    def __init__(self, x: float, y: float, z: float) -> None:
        self.x = x
        self.y = y
        self.z = z

    def __mul__(self, other: object) -> float:
        """Dot product of two vectors."""
        if not isinstance(other, Vector):
            return NotImplemented
        return self.x * other.x + self.y * other.y + self.z * other.z

    def __repr__(self) -> str:
        return f"Vector({self.x}, {self.y}, {self.z})"


# Problem 5
class Circle:
    def __init__(self, radius: float) -> None:
        if radius < 0:
            raise ValueError("radius cannot be negative")
        self.radius = radius

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Circle):
            return NotImplemented
        return self.radius < other.radius

    def __gt__(self, other: object) -> bool:
        if not isinstance(other, Circle):
            return NotImplemented
        return self.radius > other.radius

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Circle):
            return NotImplemented
        return self.radius == other.radius

    def __ne__(self, other: object) -> bool:
        if not isinstance(other, Circle):
            return NotImplemented
        return self.radius != other.radius

    def __ge__(self, other: object) -> bool:
        if not isinstance(other, Circle):
            return NotImplemented
        return self.radius >= other.radius

    def __le__(self, other: object) -> bool:
        if not isinstance(other, Circle):
            return NotImplemented
        return self.radius <= other.radius

    def __hash__(self) -> int:
        return hash(self.radius)

    def __repr__(self) -> str:
        return f"Circle({self.radius})"


# Problem 6
class Point:
    """2D point, ordered by its distance from the origin.

    Note: p1 == p2 therefore means "same distance", not "same coordinates".
    """

    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y

    @property
    def distance_from_origin(self) -> float:
        return math.hypot(self.x, self.y)

    def _squared_distance(self) -> float:
        # Same ordering as the distance, without square-root rounding errors.
        return self.x**2 + self.y**2

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Point):
            return NotImplemented
        return self._squared_distance() < other._squared_distance()

    def __gt__(self, other: object) -> bool:
        if not isinstance(other, Point):
            return NotImplemented
        return self._squared_distance() > other._squared_distance()

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Point):
            return NotImplemented
        return self._squared_distance() == other._squared_distance()

    def __ne__(self, other: object) -> bool:
        if not isinstance(other, Point):
            return NotImplemented
        return self._squared_distance() != other._squared_distance()

    def __ge__(self, other: object) -> bool:
        if not isinstance(other, Point):
            return NotImplemented
        return self._squared_distance() >= other._squared_distance()

    def __le__(self, other: object) -> bool:
        if not isinstance(other, Point):
            return NotImplemented
        return self._squared_distance() <= other._squared_distance()

    def __hash__(self) -> int:
        return hash(self._squared_distance())

    def __repr__(self) -> str:
        return f"Point({self.x}, {self.y})"


# Problem 7
class Matrix:
    def __init__(self, rows: list[list[float]]) -> None:
        if not rows or not rows[0]:
            raise ValueError("a matrix needs at least one row and one column")
        if any(len(row) != len(rows[0]) for row in rows):
            raise ValueError("all rows must have the same length")
        self.rows = [list(row) for row in rows]

    @property
    def shape(self) -> tuple[int, int]:
        return len(self.rows), len(self.rows[0])

    def __mul__(self, other: object) -> "Matrix":
        if not isinstance(other, Matrix):
            return NotImplemented
        if self.shape[1] != other.shape[0]:
            raise ValueError(f"cannot multiply {self.shape} by {other.shape}")
        columns = list(zip(*other.rows))
        return Matrix(
            [
                [sum(a * b for a, b in zip(row, column)) for column in columns]
                for row in self.rows
            ]
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Matrix):
            return NotImplemented
        return self.rows == other.rows

    def __repr__(self) -> str:
        return f"Matrix({self.rows})"


def main() -> None:
    print(ComplexNumber(1, 2) + ComplexNumber(3, 4))
    print(ComplexNumber(1, 2) - ComplexNumber(3, 4))
    print(Person("Alice", 30, "F") > Person("Bob", 25, "M"))
    print(Vector(1, 2, 3) * Vector(4, 5, 6))
    print(sorted([Circle(3), Circle(1), Circle(2)]))
    print(Point(3, 4) > Point(1, 1))
    print(Matrix([[1, 2], [3, 4]]) * Matrix([[5, 6], [7, 8]]))


if __name__ == "__main__":
    main()
