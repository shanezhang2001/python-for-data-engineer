# Chapter 2: Dates, times, and exact numbers
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- date: the partition type ---

# --- Example 1 ---
from datetime import date

ds = date(2026, 11, 20)
print(ds)
print(ds.isoformat())
print(ds.year, ds.month, ds.day)
print(ds.weekday())  # Monday is 0; 2026-11-20 is a Friday
print(date(2026, 11, 19) < ds)



# --- Parsing strings into dates ---

# --- Example 2 ---
from datetime import date, datetime

print(date.fromisoformat("2026-11-20"))
print(datetime.strptime("11/20/2026", "%m/%d/%Y").date())
print(datetime.strptime("20261120", "%Y%m%d").date())
try:
    date.fromisoformat("20-11-2026")
except ValueError as error:
    print(f"ValueError: {error}")



# --- Formatting dates back into strings ---

# --- Example 3 ---
from datetime import date

ds = date(2026, 11, 20)
print(ds.strftime("%Y/%m/%d"))
print(ds.strftime("%Y%m%d"))
print(ds.strftime("%a %d %b %Y"))
print(f"events_daily/ds={ds.isoformat()}")



# --- timedelta: partition arithmetic ---

# --- Example 4 ---
from datetime import date, timedelta

ds = date(2026, 11, 20)
print(ds - timedelta(days=1))  # yesterday's partition
print(ds - timedelta(days=6))  # a 7-day window starts here
start = ds - timedelta(days=2)
partitions = [
    start + timedelta(days=offset) for offset in range(3)
]
print(partitions)
gap = ds - date(2026, 11, 1)
print(gap.days)  # 19 days between the two dates



# --- datetime and time: moments within a day ---

# --- Example 5 ---
from datetime import date, datetime, time, timedelta

moment = datetime(2026, 11, 20, 6, 30)
print(moment)
print(moment.date(), moment.time())
print(moment + timedelta(hours=3))  # the next hourly run
run_date = date(2026, 11, 20)
print(datetime.combine(run_date, time(6, 30)))
print(moment.replace(minute=0))        # the hour floor



# --- Decimal: numbers that must be exact ---

# --- Example 6 ---
from decimal import Decimal, ROUND_HALF_UP

print(Decimal("0.1") + Decimal("0.2"))   # exactly 0.3
# built from a float: the error comes along
print(Decimal(0.1))
amount = Decimal("19.99") * 3
print(amount)
print(amount.quantize(Decimal("0.01")))  # to cents
rate = Decimal("184") / Decimal("1200")
print(rate.quantize(
    Decimal("0.0001"), rounding=ROUND_HALF_UP
))

