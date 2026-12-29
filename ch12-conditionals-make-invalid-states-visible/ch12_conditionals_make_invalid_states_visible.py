# Chapter 12: Conditionals: make invalid states visible
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- Guard clauses reduce nesting ---

# --- Example 1 ---
CONDITIONS_BY_SOURCE = {
    "app": ["source = 'app'"],
    "web": ["source = 'web'"],
}


def empty_fragment() -> str:
    return "FALSE"


def render_conditions(conditions: list[str]) -> str:
    return " AND ".join(conditions)


def render_for_source(source: str) -> str:
    if source not in CONDITIONS_BY_SOURCE:
        return empty_fragment()

    conditions = CONDITIONS_BY_SOURCE[source]
    return render_conditions(conditions)


print(render_for_source("app"))
# unknown source: an explicit empty fragment
print(render_for_source("tv"))



# --- Keep conditional expressions small ---

# --- Example 2 ---
def sql_type_for(metric: str) -> str:
    sql_type = "BIGINT" if metric.endswith(
        "_cnt"
    ) else "DOUBLE"
    return sql_type


print(sql_type_for("event_cnt"))
print(sql_type_for("revenue"))



# --- Validate types at external boundaries ---

# --- Example 3 ---
def coerce_int(value: object, field: str) -> int:
    if isinstance(value, bool):
        raise ValueError(
            f"{field} must be an int, not bool"
        )
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        try:
            return int(value.strip())
        except ValueError:
            pass
    raise ValueError(
        f"{field} must be an int, got {value!r}"
    )


print(coerce_int(7, "retries"))
print(coerce_int(" 42 ", "retries"))
try:
    coerce_int(True, "retries")
except ValueError as error:
    print(f"ValueError: {error}")



# --- Fail closed when ambiguity is unsafe ---
