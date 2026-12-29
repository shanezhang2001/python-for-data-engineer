# Chapter 6: SQL at the Center, Python Around It
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- From SQL to Python ---


# --- Scheduling and execution settings ---


# --- SQL parameterization ---


# --- Table modeling and declaration ---


# --- Table dependencies ---


# --- Partition looping and conditional execution ---


# --- Validation and logging ---

# --- Example 1 ---
from datetime import date, timedelta

# Partitions to load, oldest first: a three-day backfill.
start = date(2026, 11, 18)
partitions = [start + timedelta(days=i) for i in range(3)]

# State the pipeline tracks: this partition already landed.
already_loaded = {"2026-11-19"}


def load_partition(ds: str) -> str:
    """Render the load statement for one partition."""
    # ds is safe to render: the code made it from a date
    # object.
    # A value from outside goes through a helper instead
    # (Chapter 20).
    return (
        f"INSERT INTO events_daily SELECT * FROM "
        f"events_staging WHERE ds = '{ds}'"
    )


for partition in partitions:
    ds = partition.isoformat()
    if ds in already_loaded:
        print(f"{ds}: skip (already loaded)")
        continue
    print(f"{ds}: run")
    print(load_partition(ds))

