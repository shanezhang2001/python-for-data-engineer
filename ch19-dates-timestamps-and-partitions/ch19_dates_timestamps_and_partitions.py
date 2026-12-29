# Chapter 19: Dates, timestamps and partitions
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- Parse and format partition values ---

# --- Example 1 ---
from datetime import date, datetime, timedelta

ds = "2026-11-20"
# date(2026, 11, 20); raises on a bad value
day = date.fromisoformat(ds)
print(day)
print(day.isoformat())  # '2026-11-20'
# '2026-11-14': first day of a 7-day window
print((day - timedelta(days=6)).isoformat())
print(day.strftime("%Y%m%d"))  # '20261120'
print(day.weekday())  # 4: Monday is 0, Sunday is 6
# date(2026, 11, 1): first day of the month
print(day.replace(day=1))
# parse a timestamp
print(datetime.strptime(
    "2026-11-20 07:00:00", "%Y-%m-%d %H:%M:%S"
))



# --- Date ranges for backfills and lookbacks ---

# --- Example 2 ---
import calendar
from datetime import date, datetime, timedelta


def date_range(start: str, end: str) -> list[str]:
    """Every day from start to end inclusive, as YYYY-MM-DD strings."""
    first, last = date.fromisoformat(
        start
    ), date.fromisoformat(end)
    if last < first:
        raise ValueError(
            f"end {end} is before start {start}"
        )
    return [
        (first + timedelta(days=offset)).isoformat()
        for offset in range((last - first).days + 1)
    ]


def month_end(day: date) -> date:
    return day.replace(
        day=calendar.monthrange(day.year, day.month)[1]
    )


def hourly_partitions(day: date) -> list[str]:
    start = datetime.combine(day, datetime.min.time())
    # match the format of your table's hour partition
    return [(
        start + timedelta(hours=hour)
    ).strftime("%Y-%m-%d %H:00:00") for hour in range(24)]


# 4 days across a month end
print(date_range("2026-02-27", "2026-03-02"))
# date(2028, 2, 29): leap years handled
print(month_end(date(2028, 2, 10)))
print(hourly_partitions(date(2026, 11, 20))[:2])



# --- Use aware datetimes for the current time ---

# --- Example 3 ---
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

# A fixed instant, standing in for the current time so the
# output is stable.
# aware
now_utc = datetime(
    2026, 11, 20, 15, 0, tzinfo=timezone.utc
)
now_pacific = now_utc.astimezone(
    ZoneInfo("America/Los_Angeles")
)
print(now_utc.isoformat())
# the same instant, Pacific wall time
print(now_pacific.isoformat())

# In pipeline code the current time comes from
# datetime.now(tz=timezone.utc).
# naive = datetime.now()  # machine-local with no zone:
# avoid in pipeline code
# datetime.utcnow() is deprecated since Python 3.12 and
# also returns a naive value.

