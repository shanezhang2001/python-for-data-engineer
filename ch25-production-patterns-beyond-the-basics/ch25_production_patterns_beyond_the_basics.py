# Chapter 25: Production patterns beyond the basics
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- 25.1 Make collection invariants explicit ---

# --- Example 1 ---
from collections import Counter
from dataclasses import dataclass


@dataclass
class Row:
    category: str
    request_id: str


rows = [
    Row("app", "r1"), Row("web", "r2"), Row("app", "r3")
]
counts = Counter(row.category for row in rows)
duplicates = sorted(
    name for name, count in counts.items() if count > 1
)
print(duplicates)

candidate_ids = ["u1", "u2", "u1", "u3", "u2"]
unique_ids = list(dict.fromkeys(candidate_ids))
print(unique_ids)

requests = [Row("app", "r1"), Row("web", "r2")]
results = [Row("app", "r1"), Row("web", "r2")]
for request, result in zip(requests, results, strict=True):
    if request.request_id != result.request_id:
        raise ValueError(
            "Result order does not match request order"
        )
print("order verified")



# --- 25.2 Parse and validate at one boundary ---

# --- Example 2 ---
from dataclasses import dataclass
from enum import StrEnum


class RetryMode(StrEnum):
    BACKOFF = "backoff"
    IMMEDIATE = "immediate"


@dataclass(frozen=True)
class RetryPolicy:
    attempts: int
    mode: RetryMode

    @classmethod
    def from_dict(cls, payload: object) -> "RetryPolicy":
        if not isinstance(payload, dict):
            raise TypeError(
                "retry policy must be an object"
            )
        missing = {"attempts", "mode"} - set(payload)
        if missing:
            raise ValueError(
                f"missing fields: {sorted(missing)}"
            )
        unknown = set(payload) - {"attempts", "mode"}
        if unknown:
            raise ValueError(
                f"unknown fields: {sorted(unknown)}"
            )
        attempts = payload["attempts"]
        if isinstance(
            attempts, bool
        ) or not isinstance(attempts, int):
            raise TypeError("attempts must be an integer")
        if attempts < 1:
            raise ValueError("attempts must be positive")
        try:
            mode = RetryMode(payload["mode"])
        except (TypeError, ValueError) as error:
            raise ValueError(
                f"invalid retry mode: {payload['mode']!r}"
            ) from error
        return cls(attempts=attempts, mode=mode)


print(RetryPolicy.from_dict(
    {"attempts": 3, "mode": "backoff"}
))
try:
    RetryPolicy.from_dict({"attempts": 3})
except ValueError as error:
    print(f"ValueError: {error}")
try:
    RetryPolicy.from_dict(
        {"attempts": True, "mode": "backoff"}
    )
except TypeError as error:
    print(f"TypeError: {error}")



# --- 25.3 Treat regular expressions as a language boundary ---

# --- Example 3 ---
import re

_TOKEN_LINE = re.compile(
    r"^token:\s*(?P<value>.+)$", re.MULTILINE
)


def contains_literal_token(text: str, token: str) -> bool:
    pattern = rf"(?<!\w){re.escape(token)}(?!\w)"
    return re.search(
        pattern, text, re.IGNORECASE
    ) is not None


text = "header\ntoken: abc-123\nfooter"
match = _TOKEN_LINE.search(text)
print(match.group("value") if match else None)
print(contains_literal_token(
    "the token is abc-123.", "abc-123"
))
print(contains_literal_token(
    "abc-1234 is a different token", "abc-123"
))



# --- 25.4 Separate civil time from elapsed time ---

# --- Example 4 ---
from datetime import (
    date, datetime, time as datetime_time, timedelta
)
from zoneinfo import ZoneInfo

PT = ZoneInfo("America/Los_Angeles")


def next_business_midnight(dateid: str) -> datetime:
    target = date.fromisoformat(dateid)
    return datetime.combine(
        target + timedelta(
            days=1
        ), datetime_time.min, tzinfo=PT
    )


# 2026-03-08 is the spring-forward day in Pacific time: the
# next midnight
# is 23 hours later in elapsed time, not 24.
midnight = next_business_midnight("2026-03-08")
print(midnight.isoformat())
print(midnight.utcoffset())



# --- 25.5 Bound concurrency and preserve result identity ---

# --- Example 5 ---
import asyncio
from collections.abc import Sequence

MAX_CONCURRENCY = 3


async def fetch(item_id: str) -> str:
    """Stand-in for the remote call."""
    return f"result-{item_id}"


async def fetch_workflow_runs(
    workflow_run_ids: Sequence[str],
) -> dict[str, str]:
    # These IDs are canonical decimal strings; duplicate
    # requests are equivalent.
    ordered_ids = sorted(set(workflow_run_ids), key=int)
    semaphore = asyncio.Semaphore(MAX_CONCURRENCY)

    async def fetch_one(item_id: str) -> str:
        async with semaphore:
            return await fetch(item_id)

    results = await asyncio.gather(
        *(fetch_one(item_id) for item_id in ordered_ids)
    )
    return dict(zip(ordered_ids, results, strict=True))


print(asyncio.run(
    fetch_workflow_runs(["10", "2", "10", "3"])
))



# --- 25.6 Make resource and file lifecycles failure-safe ---

# --- Example 6 ---
import os
import tempfile
import uuid
from pathlib import Path


def write_atomically(path: Path, payload: str) -> None:
    temp_path = path.with_name(
        f".{path.name}.{uuid.uuid4().hex}.partial"
    )
    try:
        with temp_path.open("w") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, path)
    finally:
        temp_path.unlink(missing_ok=True)


root = Path(tempfile.mkdtemp())
target = root / "summary.txt"
write_atomically(target, "rows=120\n")
print(target.read_text())
# no .partial file is left behind
print(sorted(p.name for p in root.iterdir()))



# --- 25.7 Use narrow Protocols and dependency injection at I/O boundaries ---

# --- Example 7 ---
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol


@dataclass
class Row:
    account_id: str
    amount: float


@dataclass
class Summary:
    account_id: str
    total: float
    rows: int


class RowStore(Protocol):
    def load(self, account_id: str) -> Sequence[Row]: ...


def summarize(rows: Sequence[Row]) -> Summary:
    return Summary(
        account_id=rows[0].account_id,
        total=sum(row.amount for row in rows),
        rows=len(rows),
    )


def build_summary(
    account_id: str, store: RowStore
) -> Summary:
    rows = store.load(account_id)
    return summarize(rows)


# no inheritance: the Protocol is structural
class FakeStore:
    def load(self, account_id: str) -> Sequence[Row]:
        return [
            Row(account_id, 10.0), Row(account_id, 5.0)
        ]


print(build_summary("acct-1", FakeStore()))



# --- 25.8 Cache only when the lifetime is part of the contract ---


# --- 25.9 Make retries bounded and exception-specific ---

# --- Example 8 ---
import random

# the demo pins the jitter so the output is stable
random.seed(2026)


class TransientError(Exception):
    pass


class DataUnavailable(Exception):
    pass


TRANSIENT_ERRORS = (TransientError,)
attempts_made = 0


def fetch() -> str:
    """Stand-in remote call: fails twice, then succeeds."""
    global attempts_made
    attempts_made += 1
    if attempts_made < 3:
        raise TransientError("connection reset")
    return "payload"


delays: list[float] = []


def fetch_with_retries(
    max_attempts: int = 3, base_delay: float = 1.0,
                       max_delay: float = 30.0) -> str:
    for attempt in range(1, max_attempts + 1):
        try:
            return fetch()
        except TRANSIENT_ERRORS as error:
            if attempt == max_attempts:
                raise DataUnavailable(
                    "fetch failed after retries"
                ) from error
            delay = min(
                max_delay, base_delay * 2 ** (attempt - 1)
            )
            delay *= random.uniform(0.8, 1.2)
            delays.append(round(delay, 2))
    raise AssertionError("unreachable")


# In production the loop sleeps for each delay and logs it
# first
# (logger.warning("Transient fetch failure; retrying in
# %.1fs", delay)).
# The demo records the delays instead, so it runs
# instantly.
print(fetch_with_retries())
print(delays)



# --- 25.10 Use AST tests only for syntactic contracts ---

# --- Example 9 ---
import ast

REQUIRED_WRAPPER = "build_task"

SOURCE = """
build_task("events_daily")
build_task("clicks")
render("not a task")
"""


def called_name(node: ast.Call) -> str | None:
    if isinstance(node.func, ast.Name):
        return node.func.id
    return None


tree = ast.parse(SOURCE)
matching_calls = [
    node
    for node in ast.walk(tree)
    if isinstance(
        node, ast.Call
    ) and called_name(node) == REQUIRED_WRAPPER
]
print(len(matching_calls))
assert len(
    matching_calls
) > 0, "scan found no target calls"



# --- 25.11 Stream aggregations and define numeric edge cases ---

# --- Example 10 ---
import math
from dataclasses import dataclass


@dataclass
class WeightedMean:
    weighted_total: float = 0.0
    weight: float = 0.0

    def update(self, value: float, weight: float) -> None:
        if not math.isfinite(value) or not math.isfinite(
            weight
        ):
            raise ValueError(
                "value and weight must be finite"
            )
        if weight < 0:
            raise ValueError("weight must be nonnegative")
        self.weighted_total += value * weight
        self.weight += weight

    def compute(self) -> float | None:
        return (
            self.weighted_total / self.weight
            if self.weight > 0
            else None
        )


mean = WeightedMean()
for value, weight in [(10.0, 1.0), (25.0, 3.0)]:
    mean.update(value, weight)
print(mean.compute())
# empty input: None, by contract
print(WeightedMean().compute())


# --- Example 11 ---
from dataclasses import dataclass


@dataclass
class RunningMean:
    total: float = 0.0
    count: int = 0

    def update(self, value: float) -> None:
        self.total += value
        self.count += 1

    def compute(self) -> float | None:
        return (
            self.total / self.count
            if self.count > 0
            else None
        )


events = [
    {"session_id": 1,
        "start_time": 1626822000, "stop_time": 1626823200},
    {"session_id": 1,
        "start_time": 1626823500, "stop_time": 1626823800},
    {"session_id": 2,
        "start_time": 1626822600, "stop_time": 1626825600},
    {"session_id": 3,
        "start_time": 1626823800, "stop_time": 1626824700},
]

average = RunningMean()
for event in events:
    average.update(
        event["stop_time"] - event["start_time"]
    )
    print(average.compute())

