# Chapter 18: Modern typing for new code
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- Prefer the modern spellings ---


# --- Accept general types, return concrete ones ---

# --- Example 1 ---
from collections.abc import Iterable, Mapping, Sequence
from types import MappingProxyType


def render_in_list(values: Iterable[str]) -> str:
    """list, tuple, set or generator in; a concrete string out."""
    return ", ".join(f"'{value}'" for value in values)


def apply_defaults(
    settings: Mapping[str, object]
) -> dict[str, object]:
    """dict or MappingProxyType in; a plain dict out."""
    merged = {"schedule": "@daily"}
    merged.update(settings)
    return merged


def top_rows(rows: Sequence[str], n: int) -> list[str]:
    """Needs len() and indexing; returns a list."""
    return list(rows[:n])


# a generator is fine
print(render_in_list(name for name in ["app", "web"]))
# a read-only mapping is fine
print(apply_defaults(MappingProxyType({"retries": 1})))
print(top_rows(("a", "b", "c"), 2))



# --- Literal and Final for fixed values ---

# --- Example 2 ---
from typing import Final, Literal

Mode = Literal["daily", "hourly"]
MAX_BACKFILL_DAYS: Final = 365


def build(mode: Mode) -> str:
    return f"building {mode}"


print(build("daily"))
# the type checker flags this; at runtime it still runs
print(build("weekly"))
print(MAX_BACKFILL_DAYS)

