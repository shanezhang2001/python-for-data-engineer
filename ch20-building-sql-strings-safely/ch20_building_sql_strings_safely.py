# Chapter 20: Building SQL strings safely
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- Identifiers by f-string, literals through a helper ---

# --- Example 1 ---
import math
from collections.abc import Iterable


def sql_literal(value: object) -> str:
    if value is None:
        return "NULL"
    # before int: bool is a subclass of int
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(
                f"Cannot render {value!r} as SQL"
            )
        return repr(value)
    if isinstance(value, str):
        return "'" + value.replace("'", "''") + "'"
    raise TypeError(
        f"Unsupported SQL literal: {type(value).__name__}"
    )


def sql_in_list(values: Iterable[object]) -> str:
    rendered = [sql_literal(value) for value in values]
    if not rendered:
        # "x IN ()" is a SQL syntax error
        raise ValueError("IN list is empty")
    return ", ".join(rendered)


ALLOWED_TABLES = frozenset(
    {"events_daily", "events_hourly"}
)


def count_events(table: str, sources: list[str]) -> str:
    # identifiers come from an allow-list
    if table not in ALLOWED_TABLES:
        raise ValueError(f"Unknown table: {table}")
    return (
        f"SELECT COUNT(*) FROM {table} "
        f"WHERE source IN ({sql_in_list(sources)})"
    )


print(count_events("events_daily", ["app", "o'neil"]))
print(
    sql_literal(None), sql_literal(True), sql_literal(2.5)
)



# --- Untrusted values: let the driver bind them ---

# --- Example 2 ---
import sqlite3

connection = sqlite3.connect(":memory:")
connection.execute(
    "CREATE TABLE events_daily "
    "(ds TEXT, source TEXT, rows INTEGER)"
)
connection.executemany(
    "INSERT INTO events_daily VALUES (?, ?, ?)",
    [
        ("2026-11-20", "app", 120),
        ("2026-11-20", "web", 95),
        ("2026-11-20", "web' OR '1'='1", 1),
    ],
)

# untrusted: shaped like an injection attempt
external_source = "web' OR '1'='1"
matches = connection.execute(
    "SELECT source, rows FROM events_daily "
    "WHERE source = ?",
    (external_source,),
).fetchall()
# bound as data: it matches only the row literally equal to
# it
print(matches)



# --- Keep generated SQL readable ---

# --- Example 3 ---
QUERY_TEMPLATE = """
SELECT
    {select_list}
FROM {table}
WHERE ds = {ds}
"""

fragments = ["COUNT(*) AS rows", "SUM(amount) AS total"]
query = QUERY_TEMPLATE.format(
    # one expression per line
    select_list=",\n    ".join(fragments),
    table="events_daily",
    # a literal, rendered by sql_literal from the previous
    # section
    ds="'2026-11-20'",
)
print(query)



# --- Read what you generated ---
