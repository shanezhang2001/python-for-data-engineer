# Chapter 4: Structured and enumerated types
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- dataclass: records with defaults ---

# --- Example 1 ---
from dataclasses import asdict, dataclass


@dataclass
class PipelineConfig:
    table: str
    retries: int = 3
    sources: tuple[str, ...] = ("app", "web")


config = PipelineConfig("events_daily")
print(config)
print(config.retries)
backfill = PipelineConfig("events_daily", retries=5)
print(backfill.retries)
print(asdict(config))  # the dict form, for JSON or logging



# --- namedtuple and NamedTuple: records that stay tuples ---

# --- Example 2 ---
from typing import NamedTuple


class TaskGroup(NamedTuple):
    source: str
    table: str
    ds: str
    status: str


group = TaskGroup(
    "app", "events_daily", "2026-11-20", "active"
)
print(group.source, group.status)
# it is still a tuple: unpacking and indexing work
print(tuple(group))
print(group._asdict())


# --- Example 3 ---
from collections import namedtuple

TableSpec = namedtuple(
    "TableSpec", ["name", "partition_column", "owner"]
)
spec = TableSpec("events_daily", "ds", "growth")
print(spec.name)
print(tuple(spec))



# --- TypedDict: the shape of a dict ---

# --- Example 4 ---
from typing import TypedDict


class TaskPayload(TypedDict):
    table: str
    ds: str
    retries: int


payload: TaskPayload = {"table": "events_daily",
    "ds": "2026-11-20", "retries": 3}
print(payload["table"])
print(type(payload))           # a plain dict at runtime
print(dict(payload))



# --- A minimal custom class ---

# --- Example 5 ---
class Partition:
    def __init__(self, table: str, ds: str) -> None:
        self.table = table
        self.ds = ds

    def key(self) -> str:
        return f"{self.table}/{self.ds}"


partition = Partition("events_daily", "2026-11-20")
print(partition.key())
print(partition.ds)



# --- Enum: a closed set of choices ---

# --- Example 6 ---
from enum import Enum


class Status(Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCEEDED = "succeeded"


status = Status.SUCCEEDED
print(status, status.value)
print(status is Status.SUCCEEDED)
print([member.value for member in Status])



# --- IntEnum, StrEnum, and Flag ---

# --- Example 7 ---
from enum import Flag, IntEnum, StrEnum


class Priority(IntEnum):
    LOW = 1
    HIGH = 3


print(Priority.HIGH > Priority.LOW)
print(Priority.HIGH + 1)  # int arithmetic works


class Mode(StrEnum):
    DAILY = "daily"
    HOURLY = "hourly"


print(f"mode={Mode.DAILY}")  # prints as the plain string


class Access(Flag):
    READ = 1
    WRITE = 2


access = Access.READ | Access.WRITE
print(Access.WRITE in access)

