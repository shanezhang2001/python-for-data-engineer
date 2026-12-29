# Chapter 9: Strings: build structure deliberately
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- F-strings for configurable SQL ---

# --- Example 1 ---
def build_filtered_sum(
    measure: str, alias: str, condition: str
) -> str:
    return (
        f"COALESCE(SUM({measure}) FILTER "
        f"(WHERE {condition}), 0) "
        f"AS {alias}"
    )


print(build_filtered_sum(
    "conversion_count", "app_conversions", "source = 'app'"
))



# --- Raw strings keep backslashes ---

# --- Example 2 ---
import re

print("a\nb")  # a, newline, b: "\n" is an escape sequence
print(r"a\nb")     # a\nb: a raw string keeps the backslash

DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PREFIX_FILTER = r"name LIKE 'tmp\_%' ESCAPE '\'"

print(DATE_PATTERN.match("2026-11-20") is not None)
print(PREFIX_FILTER)



# --- Join collections; do not manage delimiters manually ---

# --- Example 3 ---
domains = ["example.com", "test.org"]
tables = ["events_daily", "events_hourly"]
union_branches = ["SELECT 1", "SELECT 2"]

quoted_domains = ", ".join(
    f"'{domain}'" for domain in domains
)
bullet_list = "\n".join(f"- {table}" for table in tables)
union_sql = "\nUNION ALL\n".join(union_branches)

print(quoted_domains)
print(bullet_list)
print(union_sql)



# --- Use bounded splits and validate the result ---

# --- Example 4 ---
def parse_assignment(raw: str) -> tuple[str, str]:
    parts = raw.split("=", 1)
    if len(parts) != 2:
        raise ValueError(
            f"Expected key=value, got {raw!r}"
        )
    key, value = parts
    return key, value


# the value keeps its later '='
print(parse_assignment("owner=team=oncall"))

try:
    parse_assignment("no-equals-here")
except ValueError as error:
    print(f"ValueError: {error}")



# --- Normalize only what the contract allows ---

# --- Example 5 ---
def parse_bool(value: str) -> bool:
    normalized = value.strip().lower()
    if normalized not in ("true", "false", "1", "0"):
        raise ValueError(
            f"Unsupported boolean value: {value!r}"
        )
    return normalized in ("true", "1")


print(parse_bool(" True "))
print(parse_bool("0"))



# --- Use serializers for structured text ---

# --- Example 6 ---
import json

record = {"table": "events_daily", "rows": 120}
encoded = json.dumps(record)
decoded: object = json.loads(encoded)

if not isinstance(decoded, dict):
    raise ValueError("Expected a JSON object")

print(encoded)
print(decoded["rows"])



# --- Pass a Python list into SQL as a JSON array ---

# --- Example 7 ---
import json

TOP_BROWSERS = ["Chrome Mobile",
    "Chrome Desktop", "Firefox", "Edge (Chromium Based)"]
TOP_BROWSERS_JSON = json.dumps(
    TOP_BROWSERS
).replace("'", "''")

top_browsers_sql = (
    f"CAST(JSON '{TOP_BROWSERS_JSON}' "
    f"AS ARRAY(VARCHAR))"
)
browser_filter = (
    f"CONTAINS({top_browsers_sql}, browser_name)"
)

print(browser_filter)

