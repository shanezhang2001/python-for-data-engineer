# Chapter 10: Numbers, None and truthiness
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- Test for None explicitly ---

# --- Example 1 ---
row_count = 0

if not row_count:  # True for 0, None, "", [] and {}
    # zero rows reads as "missing" — wrong
    print("not row_count: True")

if row_count is None:            # only "not provided"
    print("missing")
else:
    print("row_count is present:", row_count)

settings = {"retries": 0}
# wrong: an explicit 0 becomes 3
retries = settings.get("retries") or 3
print(retries)
retries = 3 if settings.get(
    "retries"
) is None else settings.get("retries")
print(retries)  # keeps an explicit 0



# --- Integer and float arithmetic ---

# --- Example 2 ---
import math
from decimal import ROUND_HALF_UP, Decimal

print(7 / 2)  # 3.5: "/" always returns a float
print(7 // 2)                       # 3: floor division
# -4: floors toward negative infinity, not toward zero
print(-7 // 2)
# (2, 4): round() sends halves to the even neighbor
print(round(2.5), round(3.5))
# False: binary floats are approximate
print(0.1 + 0.2 == 0.3)
print(math.isclose(0.1 + 0.2, 0.3))  # True

# Decimal('2.68')
print(Decimal("2.675").quantize(
    Decimal("0.01"), rounding=ROUND_HALF_UP
))
print(round(2.675, 2))              # 2.67: float error



# --- Safe ratios, NaN and readable numbers ---

# --- Example 3 ---
import json
import math


def safe_ratio(
    numerator: float, denominator: float
) -> float | None:
    """None when the ratio is undefined, instead of ZeroDivisionError or a fake 0."""
    return numerator / denominator if denominator else None


print(safe_ratio(10, 4))
print(safe_ratio(10, 0))

nan = float("nan")
print(nan == nan)  # False: test with math.isnan(value)
try:
    # raises ValueError instead
    json.dumps({"rate": nan}, allow_nan=False)
except ValueError as error:
    print(f"ValueError: {error}")

print(f"{1234567.891:,.2f}")  # '1,234,567.89'
print(f"{0.04567:.1%}")  # '4.6%'
print(f"{42:05d}")  # '00042'

