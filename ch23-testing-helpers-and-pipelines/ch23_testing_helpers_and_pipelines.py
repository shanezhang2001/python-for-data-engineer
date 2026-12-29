# Chapter 23: Testing helpers and pipelines
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- Unit-test pure helpers ---

# --- Example 1 ---
import math
import unittest
from collections.abc import Iterable
from datetime import date, timedelta


def sql_literal(value: object) -> str:
    if value is None:
        return "NULL"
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
        raise ValueError("IN list is empty")
    return ", ".join(rendered)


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


class SqlHelpersTest(unittest.TestCase):
    def test_in_list_quotes_values(self) -> None:
        self.assertEqual(sql_in_list(["app", "o'neil"]),
            "'app', 'o''neil'")

    def test_in_list_rejects_empty(self) -> None:
        with self.assertRaises(ValueError):
            sql_in_list([])

    def test_date_range_edges(self) -> None:
        cases = [
            # crosses a month end
            (("2026-02-27", "2026-03-02"), 4),
            # includes a leap day
            (("2028-02-28", "2028-03-01"), 3),
            # a single day
            (("2026-11-20", "2026-11-20"), 1),
        ]
        for (start, end), expected in cases:
            with self.subTest(start=start, end=end):
                self.assertEqual(
                    len(date_range(start, end)), expected
                )


import io

suite = unittest.TestLoader().loadTestsFromTestCase(
    SqlHelpersTest
)
result = unittest.TextTestRunner(
    stream=io.StringIO()
).run(suite)
print(
    f"tests run: {result.testsRun}, "
    f"successful: {result.wasSuccessful()}"
)


# --- Example 2 ---
# if __name__ == "__main__":
#     unittest.main()
print(
    "python -m unittest runs the same suite and reports OK"
)



# --- Golden tests for generated SQL ---

# --- Example 3 ---
import io
import math
import unittest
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


def count_events(table: str, sources: list[str]) -> str:
    return (
        f"SELECT COUNT(*) FROM {table} "
        f"WHERE source IN ({sql_in_list(sources)})"
    )


def normalize_sql(sql: str) -> str:
    # ignore whitespace-only differences
    return " ".join(sql.split())


class QueryTest(unittest.TestCase):
    def test_count_events_query(self) -> None:
        expected = """
            SELECT COUNT(*) FROM events_daily
            WHERE source IN ('app', 'web')
        """
        self.assertEqual(
            normalize_sql(count_events(
                "events_daily", ["app", "web"]
            )),
            normalize_sql(expected),
        )


suite = unittest.TestLoader().loadTestsFromTestCase(
    QueryTest
)
result = unittest.TextTestRunner(
    stream=io.StringIO()
).run(suite)
print(
    f"tests run: {result.testsRun}, "
    f"successful: {result.wasSuccessful()}"
)
print(normalize_sql(
    count_events("events_daily", ["app", "web"])
))



# --- Test the data, not just the code ---
