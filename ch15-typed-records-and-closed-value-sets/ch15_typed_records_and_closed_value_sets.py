# Chapter 15: Typed records and closed value sets
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- Choose a record type ---


# --- Defaults, lookups and the built-in helper methods ---

# --- Example 1 ---
from typing import NamedTuple


class Source(NamedTuple):
    name: str
    channel: str
    join_key: str | None = None  # optional fields go last


SOURCES: tuple[Source, ...] = (
    Source("app", "mobile_app", "request_id"),
    Source("website", "website", "order_id"),
)

SOURCE_BY_NAME = {
    source.name: source for source in SOURCES
}

print(Source._fields)  # ('name', 'channel', 'join_key')
print(SOURCE_BY_NAME["app"]._asdict())
# a new record; the original is unchanged
print(SOURCE_BY_NAME["app"]._replace(join_key=None))
print(SOURCE_BY_NAME["app"])



# --- Build a task grid from the Cartesian product of dimensions ---

# --- Example 2 ---
from itertools import product
from typing import NamedTuple

REGIONS = ("NA", "EMEA")
SOURCES = ("app", "store", "website")


class TaskGroup(NamedTuple):
    region: str
    source: str


def build_load_task(group: TaskGroup) -> str:
    return f"load {group.region}/{group.source}"


TASK_GROUPS = [
    TaskGroup(region, source)
    for region, source in product(REGIONS, SOURCES)
]

load_tasks = {
    f"load_{group.region}_{group.source}": build_load_task(
        group
    )
    for group in TASK_GROUPS
}
print(sorted(load_tasks))



# --- One record per task: name, inputs and query ---

# --- Example 3 ---
from dataclasses import dataclass
from typing import NamedTuple


class InputTable:
    """Stand-in for a framework input binding."""

    def __init__(self, table: str) -> None:
        self.table = table

    def col_ds_eq_dateid(self) -> str:
        return f"{self.table} WHERE ds = <DATEID>"


class _Input:
    def table(self, name: str) -> InputTable:
        return InputTable(name)


# the framework's input factory; shadows the builtin in
# this demo only
input = _Input()


@dataclass
class _Output:
    name: str

    def table(self, spec: str) -> str:
        return spec


output = _Output("output")


@dataclass
class InsertOperator:
    input_data: dict
    output_data: dict
    select: str


STAGING_FIELDS = "user_id, event_count"


class Stage(NamedTuple):
    name: str
    input_data: dict[str, InputTable]
    query: str
    # override for stages that need their own table
    output_table: str = "stg_events"


STAGES = [
    Stage(
        "dedupe",
        {"events": input.table(
            "raw_events"
        ).col_ds_eq_dateid()},
        """WITH combined AS (SELECT ... FROM <INPUT:events>)""",
    ),
    Stage(
        "enrich",
        {"accounts": input.table(
            "accounts"
        ).col_ds_eq_dateid()},
        """WITH combined AS (SELECT ... FROM <INPUT:accounts>)""",
        output_table="stg_events_enriched",
    ),
]

load_stage = {
    stage.name: InsertOperator(
        input_data=stage.input_data,
        output_data={"out": output.table(
            f"<TABLE:{stage.output_table}>"
        )},
        select=(
            f"{stage.query}\nSELECT "
            f"{STAGING_FIELDS} FROM combined"
        ),
    )
    for stage in STAGES
}
for name, operator in load_stage.items():
    print(name, "->", operator.output_data["out"])



# --- Breakdown records drive SQL column suffixes and filters ---

# --- Example 4 ---
from typing import NamedTuple


class Breakdown(NamedTuple):
    customer_type: str      # "new", "returning" or "total"
    window: str             # "1d", "7d" or "total"
    is_primary: bool
    is_deprecated: bool


# Never delete rows: output column positions depend on
# them. Retire with is_deprecated.
BREAKDOWNS = [
    Breakdown("total", "total", True, False),
    Breakdown("new", "1d", True, False),
    Breakdown("new", "7d", True, False),
    Breakdown("returning", "1d", False, True),
]
ACTIVE_BREAKDOWNS = [
    b for b in BREAKDOWNS if not b.is_deprecated
]


def column_suffix(b: Breakdown) -> str:
    if b.customer_type == "total" and b.window == "total":
        return ""
    return f"_{b.customer_type}_{b.window}"


def breakdown_filter(b: Breakdown, alias: str = "") -> str:
    prefix = f"{alias}." if alias else ""
    filters: list[str] = []
    if b.customer_type == "new":
        filters.append(f"NOT {prefix}is_returning")
    elif b.customer_type == "returning":
        filters.append(f"{prefix}is_returning")
    elif b.customer_type != "total":
        raise ValueError(
            f"Invalid customer type: {b.customer_type}"
        )
    if b.window in ("1d", "7d"):
        filters.append(
            f"{prefix}window_days = {b.window[:-1]}"
        )
    elif b.window != "total":
        raise ValueError(f"Invalid window: {b.window}")
    return "\nAND ".join(filters) or "TRUE"


for b in ACTIVE_BREAKDOWNS:
    print(
        f"revenue{column_suffix(b)}: "
        f"{breakdown_filter(b)!r}"
    )



# --- Name records in PascalCase, and never let a loop variable shadow the class ---

# --- Example 5 ---
from typing import NamedTuple


class AggLevel(NamedTuple):
    level: str      # dimensions kept at this level
    group_by: str   # first GROUP BY in the query
    # stable name for the task and its partition
    task_key: str


AGG_LEVELS = (
    AggLevel("version, client",
        "version, client, os, browser", "version.client"),
    AggLevel(
        "version, client, os",
        "version, client, os, browser",
        "version.client.os"
    ),
)
ALL_DIMENSIONS = ("client", "version", "os", "browser")

for agg in AGG_LEVELS:
    kept = {dimension.strip(
        
    ) for dimension in agg.level.split(",")}
    select_columns = ",\n    ".join(
        dimension
        if dimension in kept
        else f"NULL AS {dimension}"
        for dimension in ALL_DIMENSIONS
    )
    print(f"-- {agg.task_key}")
    print(select_columns)



# --- Compare NamedTuples as sets to find missing partitions ---

# --- Example 6 ---
from typing import NamedTuple


class PartitionKey(NamedTuple):
    source: str
    channel: str
    event_category: str
    outcome: str


def parse_partition(spec: str) -> PartitionKey:
    """'ds=2025-01-01/source=app/outcome=discarded/...' -> PartitionKey"""
    params = dict(part.split(
        "=", 1
    ) for part in spec.split("/") if "=" in part)
    return PartitionKey(**{field: params[
        field
    ] for field in PartitionKey._fields})


def missing_partitions(
    source_specs: list[str], target_specs: list[str]
) -> list[PartitionKey]:
    expected = {
        parse_partition(spec) for spec in source_specs
    }
    present = {
        parse_partition(spec) for spec in target_specs
    }
    return sorted(expected - present)


source = [
    "source=app/channel=mobile/"
    "event_category=checkout/outcome=kept",
    "source=web/channel=desktop/"
    "event_category=checkout/outcome=kept",
]
target = [
    "source=app/channel=mobile/"
    "event_category=checkout/outcome=kept",
]
print(missing_partitions(source, target))



# --- Return a NamedTuple instead of a bare tuple ---

# --- Example 7 ---
from dataclasses import dataclass
from typing import NamedTuple


class ErrorClassification(NamedTuple):
    error_type: str
    max_retries: int
    is_transient: bool


@dataclass
class Rule:
    marker: str
    error_type: str
    max_retries: int
    is_transient: bool

    def matches(
        self, message: str | None, exit_code: int | None
    ) -> bool:
        return (
            message is not None
            and self.marker in message
        )


ERROR_RULES = [
    Rule("timeout", "transient_io", 3, True),
    Rule("rate limit", "transient_throttle", 5, True),
]


def classify_error(
    message: str | None, exit_code: int | None
) -> ErrorClassification:
    for rule in ERROR_RULES:
        if rule.matches(message, exit_code):
            return ErrorClassification(
                error_type=rule.error_type,
                max_retries=rule.max_retries,
                is_transient=rule.is_transient,
            )
    return ErrorClassification(error_type="non_transient",
        max_retries=0, is_transient=False)


result = classify_error(
    "connection timeout after 30s", None
)
print(result)
# callers read fields, not result[1]
print(result.max_retries)
# tuple unpacking still works
error_type, max_retries, is_transient = result
print(error_type, max_retries, is_transient)
print(classify_error("syntax error in SQL", 1))



# --- Group related constants into one record ---

# --- Example 8 ---
from dataclasses import dataclass
from typing import NamedTuple


class StorageTarget(NamedTuple):
    database: str
    table_suffix: str
    acl: str | None


METRICS_TARGET = StorageTarget(
    "metrics_db", "metrics", "team_metrics_readers"
)


@dataclass
class Uploader:
    database: str
    table_suffix: str
    acl: str | None


uploader = Uploader(
    database=METRICS_TARGET.database,
    table_suffix=METRICS_TARGET.table_suffix,
    acl=METRICS_TARGET.acl,
)
print(uploader)



# --- Frozen dataclass for state; keyword-only for new evolving configuration ---

# --- Example 9 ---
from dataclasses import dataclass, field


@dataclass(frozen=True, kw_only=True)
class Config:
    name: str
    dimensions: tuple[str, ...] = ()
    column_map: dict[str, str] = field(
        default_factory=dict
    )


config = Config(name="conversion_rate",
    dimensions=("client", "channel"))
print(config)



# --- List of dataclass values ---

# --- Example 10 ---
from dataclasses import dataclass, field


@dataclass(frozen=True, kw_only=True)
class Config:
    name: str
    dimensions: tuple[str, ...] = ()
    column_map: dict[str, str] = field(
        default_factory=dict
    )


def validate_config(config: Config) -> str:
    return (
        f"{config.name}: "
        f"{len(config.dimensions)} dimensions"
    )


configs: list[Config] = [
    Config(
        name="conversion_rate",
        dimensions=("client", "channel"),
    ),
    Config(
        name="error_rate",
        dimensions=("client",),
        column_map={"errors": "error_event_count"},
    ),
]

print([validate_config(config) for config in configs])



# --- Enum or StrEnum for genuinely closed states ---

# --- Example 11 ---
from enum import StrEnum


class PauseReason(StrEnum):
    MANUAL = "manual"
    FAILURE = "failure"
    UNKNOWN = "unknown"


print(PauseReason.FAILURE.value)
print(PauseReason("manual"))



# --- Enum for named string constants ---

# --- Example 12 ---
from enum import Enum, unique


@unique
class MetricSuffix(Enum):
    DEFAULT = ""
    DAILY = "_daily"
    WEEKLY = "_weekly"
    MONTHLY = "_monthly"


# "event_count_daily"
daily_column = f"event_count{MetricSuffix.DAILY.value}"
# "event_count_weekly"
weekly_column = f"event_count{MetricSuffix.WEEKLY.value}"
print(daily_column, weekly_column)

# MetricSuffix.DAILY (lookup by value)
print(MetricSuffix("_daily"))
# MetricSuffix.WEEKLY (lookup by name)
print(MetricSuffix["WEEKLY"])
# every suffix, in declaration order
print([s.value for s in MetricSuffix])



# --- Enums as field types ---

# --- Example 13 ---
from enum import Enum
from typing import NamedTuple


class OsType(Enum):
    ANDROID = "Android"
    DESKTOP = "Desktop"
    IOS = "iOS"
    OTHER = "Other"


class Scenario(NamedTuple):
    name: str
    os_types: tuple[OsType, ...]


MOBILE = Scenario("mobile", (OsType.ANDROID, OsType.IOS))

print(OsType.IOS.value)  # iOS
os_filter = ", ".join(
    f"'{os_type.value}'" for os_type in MOBILE.os_types
)
print(os_filter)  # 'Android', 'iOS'



# --- List of tuples: an ordered rule table keyed by an Enum ---

# --- Example 14 ---
from collections.abc import Iterable
from enum import Enum


class ClientCategory(Enum):
    """Declared in first-match priority order."""
    AGENT = "AGENT"  # autonomous agent acting for a user
    # single page fetch triggered by a user prompt
    FETCHER = "FETCHER"
    CRAWLER = "CRAWLER"     # training or search-index bot


# (name, case-insensitive regex, category). First match
# wins, so keep the
# rows grouped in ClientCategory order.
CLIENT_PATTERNS: list[tuple[str, str, ClientCategory]] = [
    ("AgentOne", "AgentOne/[0-9]|agent-one-cli",
        ClientCategory.AGENT),
    ("AgentTwo", "AgentTwo/[0-9]", ClientCategory.AGENT),
    ("LinkPreview",
        "LinkPreview/", ClientCategory.FETCHER),
    ("SearchBot",
        "SearchBot(-Preview)?/", ClientCategory.CRAWLER),
    ("IndexBot",
        "IndexBot|index-crawler", ClientCategory.CRAWLER),
]


def _any_of_regex(patterns: Iterable[str]) -> str:
    return "(?i)" + "|".join(f"(?:{p})" for p in patterns)


def classify_client_sql(user_agent: str) -> str:
    """ROW(name, category), or NULL when no known client matches."""
    name_whens = "\n".join(
        f"WHEN REGEXP_LIKE({user_agent}, "
        f"'(?i){pattern}') THEN '{name}'"
        for name, pattern, _ in CLIENT_PATTERNS
    )
    category_regexes = {
        category: _any_of_regex(p for _,
            p, c in CLIENT_PATTERNS if c is category)
        for category in ClientCategory
    }
    category_whens = "\n".join(
        f"WHEN REGEXP_LIKE({user_agent}, "
        f"'{regex}') THEN '{category.value}'"
        for category, regex in category_regexes.items()
    )
    any_client = _any_of_regex(
        pattern for _, pattern, _ in CLIENT_PATTERNS
    )
    return f"""
        IF(
            REGEXP_LIKE({user_agent}, '{any_client}'),
            CAST(
                ROW(CASE {name_whens} END, CASE {category_whens} END)
                AS ROW(name VARCHAR, category VARCHAR)
            )
        )
    """


sql = classify_client_sql("user_agent")
print(
    "WHEN REGEXP_LIKE(user_agent, "
    "'(?i)AgentOne/[0-9]|agent-one-cli') "
    "THEN 'AgentOne'"
    in sql
)
print("THEN 'CRAWLER'" in sql)
print(sql.count("WHEN REGEXP_LIKE"))



# --- TypedDict documents JSON; runtime checks enforce it ---

# --- Example 15 ---
import json
from typing import TypedDict


class RestartRecord(TypedDict):
    task_id: str
    attempt: int
    success: bool


def validate_restart_record(payload: str) -> RestartRecord:
    decoded: object = json.loads(payload)
    if (
        not isinstance(decoded, dict)
        or not isinstance(decoded.get("task_id"), str)
        or not isinstance(decoded.get("attempt"), int)
        or isinstance(decoded.get("attempt"), bool)
        or not isinstance(decoded.get("success"), bool)
    ):
        raise ValueError("Invalid restart record")
    return decoded


print(validate_restart_record(
    '{"task_id": "load_app", "attempt": 2, '
    '"success": true}'
))
try:
    validate_restart_record(
        '{"task_id": "load_app", "attempt": true, '
        '"success": true}'
    )
except ValueError as error:
    print(f"ValueError: {error}")

