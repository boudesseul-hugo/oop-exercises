# OOP problems (slide 67)

Statement: <https://gist.github.com/bdallard/b2f2c910e3a9b564a30c86991c97b4fc>

| File | Content |
|---|---|
| `operator_overloading.py` | Complex numbers, Person, Vector, Circle, Point, Matrix (the sheet has no problem 3) |
| `inheritance.py` | Vehicle, Person / Student / Employee, BankAccount / SavingsAccount |
| `test_oop.py` | Unit tests |

## Run

```bash
python3 operator_overloading.py
python3 inheritance.py
python3 -m pytest
```

## Design choices

- Comparisons and arithmetic return `NotImplemented` for unrelated types.
- Classes that define `__eq__` and are meant to be immutable also define `__hash__`.
- `Point` equality means "same distance from the origin", as the ordering is based on that distance.
- `withdraw` and `transfer` return `False` on insufficient funds. A zero or negative amount raises `ValueError`.
- Balances are floats to keep the exercise simple. Real money code would use `decimal.Decimal`.
