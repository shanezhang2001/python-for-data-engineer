# Chapter 11: Dictionaries: configuration and state
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- Prefer one declarative mapping for keyed metadata ---

# --- Example 1 ---
def build_filtered_sum(
    measure: str, alias: str, condition: str
) -> str:
    return (
        f"COALESCE(SUM({measure}) FILTER "
        f"(WHERE {condition}), 0) AS {alias}"
    )


FILTER_CONDITIONS: dict[str, str] = {
    "app": "source = 'app'",
    "web": "source = 'web'",
    "store": "source = 'store'",
}

fragments = []
for name, condition in FILTER_CONDITIONS.items():
    fragments.append(build_filtered_sum(
        "conversion_count", name, condition
    ))

print(fragments)



# --- Index required keys; use get only for optional ones ---

# --- Example 2 ---
settings = {"num_retries": 3, "partition": "ds"}

# required: KeyError names the missing key
retries = settings["num_retries"]
# optional, with a documented default
owner = settings.get("owner", "my_team")
print(retries, owner)
print("partition" in settings)              # presence test

base = {"schedule": "@daily", "retries": 3}
overrides = {"retries": 1}
# Python 3.9+: a new dict; the right side wins
merged = base | overrides
print(merged)
print(base)                                 # unchanged



# --- Use dictionary comprehensions for small projections ---

# --- Example 3 ---
decoded_defaults = {"schedule": "@daily",
    "owner": "my_team", "debug": "true"}
REQUIRED_KEYS = {"schedule", "owner"}

required_defaults = {
    key: value
    for key, value in decoded_defaults.items()
    if key in REQUIRED_KEYS
}
print(required_defaults)



# --- Use defaultdict for uniform accumulation ---

# --- Example 4 ---
from collections import defaultdict
from dataclasses import dataclass


@dataclass
class DeletedTable:
    name: str
    owner: str
    size_tib: float


deleted_tables = [
    DeletedTable("events_2024", "growth", 1.5),
    DeletedTable("events_2023", "growth", 2.0),
    DeletedTable("clicks_2024", "ads", 0.5),
]

tables_by_owner: defaultdict[
    str, list[str]
] = defaultdict(list)
storage_by_owner: defaultdict[
    str, float
] = defaultdict(float)

for table in deleted_tables:
    tables_by_owner[table.owner].append(table.name)
    storage_by_owner[table.owner] += table.size_tib

print(dict(tables_by_owner))
print(dict(storage_by_owner))



# --- Join two dictionaries by key ---

# --- Example 5 ---
clusters = {
    "A": [1, 2, 3],
    "B": [3, 4, 5],
    "C": [2, 4, 6],
}
# 1 = healthy, 0 = failed
servers = {1: 1, 2: 1, 3: 1, 4: 0, 5: 0, 6: 1}


def clusters_with_failure(
    clusters: dict, servers: dict
) -> int:
    failed = 0
    for server_list in clusters.values():
        for server in server_list:
            if servers[server] == 0:
                failed += 1
                # count the cluster once, at its first
                # failed server
                break
    return failed


print(clusters_with_failure(clusters, servers))



# --- Pass a Python dict into SQL as a MAP ---

# --- Example 6 ---
EVENT_LABELS = {
    "purchase": "Purchase", "add_to_cart": "Add to cart"
}


def sql_str(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


keys_sql = ", ".join(sql_str(key) for key in EVENT_LABELS)
values_sql = ", ".join(
    sql_str(value) for value in EVENT_LABELS.values()
)

label_map_cte = f"""
WITH label_map AS (
    SELECT MAP(ARRAY[{keys_sql}], ARRAY[{values_sql}]) AS labels
)
"""
print(label_map_cte)
# later in the query: ELEMENT_AT(label_map.labels,
# event_name)



# --- Build fresh mappings, then expose standard presets read-only ---


# --- Using ** to pass keyword arguments ---

# --- Example 7 ---
def get_global_defaults(
    **overrides: object
) -> dict[str, object]:
    # overrides is a new dict holding only the keywords the
    # caller passed:
    # get_global_defaults(schedule="@hourly") -> overrides
    # == {"schedule": "@hourly"}
    is_hourly = overrides.get("schedule") == "@hourly"
    owner = overrides.get("oncall", "my_team")

    defaults: dict[str, object] = {
        "schedule": "@daily",
        "user": "my_team",
        "oncall": owner,
        "task_owner": owner,  # derived from an override
        "tags": ["my_team"],
        "max_concurrent": 144 if is_hourly else 72,
        "num_retries": 3,
        "retry_wait": 300,
    }
    defaults.update(overrides)  # the caller's values win
    return defaults


daily = get_global_defaults()
print(daily["schedule"],
    daily["max_concurrent"], daily["num_retries"])
hourly = get_global_defaults(schedule="@hourly")
print(hourly["schedule"], hourly["max_concurrent"])


# --- Example 8 ---
def get_global_defaults(
    schedule: str = "@daily", **overrides: object
) -> dict[str, object]:
    """The factory from earlier in this chapter, in compact form."""
    defaults: dict[str, object] = {
        "schedule": schedule,
        "max_concurrent": (
            24 if schedule == "@daily" else 144
        ),
        "num_retries": 3,
    }
    defaults.update(overrides)
    return defaults


class GlobalDefaults:
    """Stand-in for the framework's defaults registry."""

    current: dict[str, object] = {}

    @classmethod
    def set(cls, **kwargs: object) -> None:
        cls.current = kwargs


# every default
GlobalDefaults.set(**get_global_defaults())
print(GlobalDefaults.current["max_concurrent"])

# max_concurrent becomes 144
GlobalDefaults.set(
    **get_global_defaults(schedule="@hourly")
)
print(GlobalDefaults.current["max_concurrent"])

GlobalDefaults.set(
    # an explicit value wins
    **get_global_defaults(
        schedule="@hourly", max_concurrent=48
    )
)
print(GlobalDefaults.current["max_concurrent"])

# a preset with one change
GlobalDefaults.set(
    **{**get_global_defaults(), "num_retries": 1}
)
print(GlobalDefaults.current["num_retries"])


# --- Example 9 ---
ALLOWED_KEYS = frozenset(
    {"schedule", "user", "oncall", "task_owner", "tags",
    "max_concurrent", "num_retries", "retry_wait"})


def get_global_defaults(
    **overrides: object
) -> dict[str, object]:
    unknown = overrides.keys() - ALLOWED_KEYS
    if unknown:
        raise TypeError(
            f"Unknown default(s): {sorted(unknown)}"
        )
    return dict(overrides)


print(get_global_defaults(schedule="@hourly"))
try:
    # a typo now fails at the call
    get_global_defaults(schedul="@hourly")
except TypeError as error:
    print(f"TypeError: {error}")



# --- Read-only dictionaries with MappingProxyType ---

# --- Example 10 ---
from types import MappingProxyType


def get_global_defaults(
    **overrides: object
) -> dict[str, object]:
    defaults: dict[str, object] = {
        "schedule": "@daily",
        "oncall": "my_team",
        "num_retries": 3,
    }
    defaults.update(overrides)
    return defaults


GLOBAL_DEFAULTS = MappingProxyType(get_global_defaults())
GLOBAL_DEFAULTS_HOURLY = MappingProxyType(
    get_global_defaults(schedule="@hourly")
)

# "@daily": reads work like a dict
print(GLOBAL_DEFAULTS["schedule"])
print(GLOBAL_DEFAULTS.get("oncall"))  # "my_team"

try:
    # TypeError: does not support item assignment
    GLOBAL_DEFAULTS["schedule"] = "@hourly"
except TypeError as error:
    print(f"TypeError: {error}")

# a mutable shallow copy for local changes
local = dict(GLOBAL_DEFAULTS)
local["schedule"] = "@hourly"
print(local["schedule"], GLOBAL_DEFAULTS["schedule"])

