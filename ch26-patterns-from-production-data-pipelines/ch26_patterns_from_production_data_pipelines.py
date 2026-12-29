# Chapter 26: Patterns from production data pipelines
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- 26.1 Recursive builders for nested paths ---

# --- Example 1 ---
def is_populated_sql(path: str,
    sql_type: str, row: str = "e", depth: int = 1) -> str:
    head, nested, rest = path.partition("[].")
    if "[" in head:
        raise ValueError(
            f"{path}: indexed paths need an "
            f"explicit SQL mapping"
        )
    column = row + "".join(
        f".{part}" for part in head.split(".")
    )
    if nested:
        element = f"x{depth}"
        inner = is_populated_sql(
            rest, sql_type, element, depth + 1
        )
        return (
            f"COALESCE(ANY_MATCH({column}, "
            f"{element} -> {inner}), FALSE)"
        )
    if sql_type == "varchar":
        return (
            f"COALESCE({column} NOT IN "
            f"('', '_removed_'), FALSE)"
        )
    return f"({column} IS NOT NULL)"


print(is_populated_sql("user_id", "bigint"))
print(is_populated_sql("name", "varchar"))
print(is_populated_sql("events[].type", "varchar"))



# --- 26.2 One mapping, every derived list ---

# --- Example 2 ---
EVENT_TO_PARTITION = {
    "app_like": "like",
    "app_save": "save",
    "app_share": "share",
    "app_click": "click",
}
# Seen in the filter but never observed in a partition:
# listed, not guessed.
UNMAPPED_EVENTS = frozenset({"app_close", "app_open"})

EVENT_NAMES_SQL = ",\n        ".join(
    f"'{name}'"
    for name in sorted(
        set(EVENT_TO_PARTITION) | UNMAPPED_EVENTS
    )
)
EVENT_NAME_PARTITIONS = sorted(
    set(EVENT_TO_PARTITION.values())
)

print(EVENT_NAMES_SQL)
print(EVENT_NAME_PARTITIONS)


# --- Example 3 ---
_PAGE_LABELS = [
    ("home", "is_home_page"), ("search", "is_search_page")
]
_METRIC_LABELS = [
    ("clicks", "click_count"), ("views", "view_count")
]
# list of (key, sql_expr)
ALL_LABELS = _PAGE_LABELS + _METRIC_LABELS

LABEL_KEYS_SQL = ", ".join(
    f"BIGINT '{key}'" for key, _ in ALL_LABELS
)
LABEL_VALUES_SQL = ", ".join(
    f"COALESCE(CAST({expr} AS DOUBLE), "
    f"DOUBLE '0')"
    for _, expr in ALL_LABELS
)
print(LABEL_KEYS_SQL)
print(LABEL_VALUES_SQL)



# --- 26.3 Generate row checks from a tuple of predicates ---

# --- Example 4 ---
from dataclasses import dataclass


@dataclass
class DqMetric:
    metric_name: str
    aggregator: str
    less_than: int


REVENUE_WINDOWS = (1, 7, 28)

metrics = [
    DqMetric(
        metric_name=f"validate_all_rows: {expression}"[
            :255
        ],
        aggregator=(
            f"COUNT_IF(NOT COALESCE("
            f"{expression}, FALSE))"
        ),
        less_than=1,
    )
    for expression in (
        "non_null_count BETWEEN 0 AND row_count",
        "column_type IN ('RAW', 'DERIVED')",
    )
    + tuple(
        f"revenue_usd_{short}d IS NULL"
        f" OR revenue_usd_{short}d <= "
        f"revenue_usd_{long}d + 0.01"
        for short, long in zip(
            REVENUE_WINDOWS, REVENUE_WINDOWS[1:]
        )
    )
]
for metric in metrics:
    print(metric.aggregator)



# --- 26.4 One constant drives the inputs, columns and checks ---

# --- Example 5 ---
REVENUE_WINDOWS = (1, 7, 28)
MATCH_TYPES = ("exact", "normalized",
    "prefix", "fuzzy", "inferred", "fallback")


def sql_str(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def sql_list(values: tuple[str, ...]) -> str:
    return ", ".join(sql_str(value) for value in values)


# Lookback, column names and DQs all come from
# REVENUE_WINDOWS.
lookback_days = 6 + max(REVENUE_WINDOWS) - 1
print(f"input range: <DATEID-{lookback_days}> to <DATEID>")

REVENUE_COLUMNS = tuple(
    column
    for days in REVENUE_WINDOWS
    for column in (
        f"revenue_rank_{days}d", f"revenue_usd_{days}d"
    )
)
print(REVENUE_COLUMNS)

# Tuple position is the priority: rank 1 is "exact".
print(
    f"ELEMENT_AT(ARRAY[{sql_list(MATCH_TYPES)}], "
    f"MIN(r.match_rank)) AS match_type"
)



# --- 26.5 Operator factories and task dictionaries ---

# --- Example 6 ---
from dataclasses import dataclass

MAX_ROWS_PER_USER = 1000


@dataclass
class InsertOperator:
    """Stand-in for the framework operator."""
    output_table: str
    expected_row_range: tuple[int, int]
    source: str | None = None
    max_rows_per_user: int = MAX_ROWS_PER_USER


def build_source_table(
    output_table: str,
    expected_row_range: tuple[int, int],
    source: str | None = None,
    max_rows_per_user: int = MAX_ROWS_PER_USER,
) -> InsertOperator:
    """`source` takes one of three kinds of value:
    a source name      one input table, one output partition
    None               the union of all sources
    ALL_CLICKS         the click table, no `source` partition
    """
    return InsertOperator(
        output_table=output_table,
        expected_row_range=expected_row_range,
        source=source,
        max_rows_per_user=max_rows_per_user,
    )


SOURCES = ("app", "web")
EXPECTED_ROW_RANGES = {
    "app": (1000, 5000), "web": (500, 2000)
}

source_tasks = {
    f"build_{source}": build_source_table(
        output_table="<TABLE:output_table_hourly>",
        expected_row_range=EXPECTED_ROW_RANGES[source],
        source=source,
    )
    for source in SOURCES
}
print(sorted(source_tasks))
print(source_tasks["build_app"])



# --- 26.6 Shared SQL-expression helpers keep pipelines in sync ---

# --- Example 7 ---
RESTRICTED_FEATURE_IDS = "800, 801"


def merge_features_sql(local: str, profile: str) -> str:
    """Features from aliases `local` and `profile`. Either side may be missing."""
    return f"""CAST(
        MAP_FILTER(COALESCE({local}.features, CAST(MAP() AS MAP(INTEGER, DOUBLE))),
            (k, v) -> v IS NOT NULL AND ({profile}.consent_status = 'GRANTED' OR k NOT IN ({RESTRICTED_FEATURE_IDS}))),
        ...
    ) AS MAP(INTEGER, REAL))"""


# training table and scoring input both call it
print(merge_features_sql("lf", "p"))



# --- 26.7 Format specs and braces inside SQL strings ---

# --- Example 8 ---
LAG_DAYS = 6


def lagged_day(offset: int = 0) -> str:
    # <DATEID-6>, <DATEID+1>
    return f"<DATEID{offset - LAG_DAYS:+d}>"


print(lagged_day())
print(lagged_day(7))

# A literal { or } inside an f-string (regex quantifier)
# must be doubled.
print(
    f"REGEXP_EXTRACT(column_path, '\\.([0-9]{{15}})$', 1)"
)

# A module-level template filled later uses .format(); its
# literal braces are doubled too.
_SHARED_SQL = "WHERE rows_per_user <= {max_rows_per_user}"
print(_SHARED_SQL.format(max_rows_per_user=1000))



# --- 26.8 Integer enums for key spaces ---

# --- Example 9 ---
from enum import Enum, IntEnum, unique


@unique
class FeatureId(Enum):
    """ID ranges: 1-99 demographics, 100-299 engagement ratios, 800-899 revenue, ..."""
    AGE_BUCKET = 1
    REVENUE_SAME_DAY = 809


class MetricBase(IntEnum):
    USER_VALUE = 10000
    TOTAL_VALUE = 60000


page_type = 3
key = MetricBase.USER_VALUE + page_type  # int arithmetic
print(key)
# lookup by name
key = MetricBase["USER_VALUE"].value + page_type
print(key)
print(FeatureId.REVENUE_SAME_DAY.value)



# --- 26.9 Build input_data and config variants with ** unpacking ---

# --- Example 10 ---
from dataclasses import dataclass, field


class FakeInput:
    """Stand-in for a framework input binding."""

    def __init__(self, table: str) -> None:
        self.table = table

    def col_ds_eq_latest_ds(
        self, start: str, end: str
    ) -> str:
        return f"{self.table} [{start}..{end}]"


class _InputFactory:
    def table(self, name: str) -> FakeInput:
        return FakeInput(name)


input = _InputFactory()


@dataclass
class Feed:
    source_input: str
    resolve_ids: bool
    extra_inputs: dict = field(default_factory=dict)


def enrichment_inputs() -> dict[str, str]:
    return {"profile": "profile_table [latest]"}


def id_mapping_input() -> str:
    return "id_mapping_table [latest]"


latest_inputs = {
    alias: input.table(table).col_ds_eq_latest_ds(
        "<DATEID-6>", "<DATEID>"
    )
    for alias, table in (("features", "feature_table"),
        ("labels", "label_table"))
}
print(latest_inputs)

feed = Feed(
    source_input="feed_table [latest]", resolve_ids=True
)
input_data = {
    "source": feed.source_input,
    **enrichment_inputs(),
    **({
        "id_mapping": id_mapping_input()
    } if feed.resolve_ids else {}),
    **feed.extra_inputs,
}
print(sorted(input_data))


# --- Example 11 ---
_click_base = {"cols": ["user_id", "click_count"],
    "exclude_opted_out_users": True}
CLICK_SOURCES = [
    ("app", "clicks_app", "app_clicks"),
    ("web", "clicks_web", "web_clicks"),
]

configs = [
    {**_click_base, "filters": {"source": [source]}}
    for source, action_name, action_partition in (
        CLICK_SOURCES
    )
]
print(configs[0])
print(len(configs))



# --- 26.10 Check config against its contract when the pipeline is built ---

# --- Example 12 ---
import textwrap
from dataclasses import dataclass
from typing import Mapping


@dataclass(frozen=True)
class Field:
    expr: str
    # rendered above the column in the SELECT
    comment: str = ""


@dataclass
class Destination:
    name: str
    contract: tuple[str, ...]


def render_projection(
    fields: Mapping[str, Field], destination: Destination
) -> str:
    missing = [
        name
        for name in destination.contract
        if name not in fields
    ]
    if missing:
        raise ValueError(
            f"{destination.name} requires {missing}..."
        )
    lines = []
    for name in destination.contract:
        field = fields[name]
        if field.comment:
            lines.append(f"-- {field.comment}")
        lines.append(f"{field.expr} AS {name}")
    return ",\n".join(lines)


fields = {
    "user_id": Field("user_id"),
    "revenue": Field("CAST(revenue AS DOUBLE)",
        "source stores revenue as a string"),
}
destination = Destination(
    "features", ("user_id", "revenue")
)
print(render_projection(fields, destination))

FEED_ENABLED: dict[str, bool] = {
    "FEED_V2": True, "FEED_V1": False
}


def is_feed_enabled(version: str) -> bool:
    # an unregistered feed fails at lint
    return FEED_ENABLED[version]


print(is_feed_enabled("FEED_V2"))
try:
    is_feed_enabled("FEED_V3")
except KeyError as error:
    print(f"KeyError: {error}")


# --- Example 13 ---
import textwrap


def assemble_query(*blocks: str) -> str:
    body = "\n".join(textwrap.dedent(
        block
    ).strip("\n") for block in blocks)
    return "\n" + textwrap.indent(body, "    ") + "\n"


query = assemble_query(
    """
    SELECT user_id, event_count
    FROM events_daily
    """,
    """
    WHERE ds = '2026-11-20'
    """,
)
print(query)

