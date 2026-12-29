# Chapter 1: Scalar types: the atomic values
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- The map: five families of types ---


# --- int: counts, sizes, and thresholds ---

# --- Example 1 ---
rows = 1_048_576
print(rows + 24)          # addition
# whole division: how many full thousands
print(rows // 1000)
print(rows % 1000)        # the remainder
print(divmod(rows, 1000)) # both at once
print(2 ** 10)            # powers: 1024
print(rows > 1_000_000)   # comparisons return bool



# --- Immutable: an operation makes a new value ---

# --- Example 2 ---
a = 10
b = a  # both names refer to the same int
a += 5  # a new int; a is rebound, the 10 is untouched
print(a, b)

xs = [1, 2]
ys = xs  # both names refer to the same list
xs += [3]  # the list itself changes, in place
print(xs, ys)



# --- float: measurements and rates ---

# --- Example 3 ---
rate = 184 / 1200
print(rate)
print(f"{rate:.2%}")  # format as a percentage for display
# round for display; the value is unchanged
print(round(rate, 4))
# binary floating point, not exact decimal
print(0.1 + 0.2)
# False — compare with a tolerance instead
print(0.1 + 0.2 == 0.3)
print(abs(0.1 + 0.2 - 0.3) < 1e-9)



# --- bool: flags that are also numbers ---

# --- Example 4 ---
loaded = 1200 > 0
print(loaded, type(loaded))
print(isinstance(True, int))   # bool is a subclass of int
print(True + True)  # 2 — a flag can leak into arithmetic
print(int(False), int(True))   # the explicit conversion



# --- str: names, partitions, and SQL text ---

# --- Example 5 ---
ds = " 2026-11-20 "
ds = ds.strip()
print(ds, len(ds))
print(ds[:4], ds[5:7])            # slicing: year, month
print(ds.replace("-", ""))        # 20261120
print(ds.startswith("2026"))
parts = ds.split("-")
print(parts)
print("/".join(parts))  # join is split in reverse
table = "Events_Daily"
print(table.lower())
print(f"partition {ds} of {table.lower()}")



# --- bytes: text at the boundary ---

# --- Example 6 ---
raw = "events_daily".encode("utf-8")
print(raw)
print(raw.decode("utf-8"))
accented = "café"
# 4 characters, 5 bytes
print(len(accented), len(accented.encode("utf-8")))
print(b"ds=2026-11-20"[:2])



# --- NoneType: the missing value ---

# --- Example 7 ---
config = {"retries": 3}
owner = config.get("owner")
print(owner)  # None: the key is absent
print(owner is None)
print(type(None))
rows = 0
print(rows is None)  # False: 0 is a real value
# both falsy — not the same thing
print(bool(rows), bool(None))



# --- Converting between scalar types ---

# --- Example 8 ---
print(int("42"), float("0.045"))
print(str(20261120))
print(int(3.99), int(-3.99))  # truncation, not rounding
try:
    int("3.5")
except ValueError as error:
    print(f"ValueError: {error}")
print(bool(0), bool(""), bool("app"))

