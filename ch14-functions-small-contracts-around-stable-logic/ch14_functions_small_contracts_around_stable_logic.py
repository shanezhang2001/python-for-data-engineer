# Chapter 14: Functions: small contracts around stable logic
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- Prefer pure, typed helpers ---

# --- Example 1 ---
def render_domain_list(domains: tuple[str, ...]) -> str:
    """Render code-owned domains as a SQL literal list."""
    return ", ".join(f"'{domain}'" for domain in domains)


print(render_domain_list(("example.com", "test.org")))



# --- Parameters: positional, named (keyword) and **kwargs ---


# --- Why def f(**kwargs) and not def f(kwargs) ---

# --- Example 2 ---
def f(**kwargs):        # collects keywords into a dict
    return kwargs


# {'schedule': '@hourly', 'num_retries': 1}
print(f(schedule="@hourly", num_retries=1))
print(f())  # {} (no arguments needed)


# one required positional argument, of any type
def g(kwargs):
    return kwargs


# the caller must build the dict
print(g({"schedule": "@hourly"}))
try:
    # TypeError: missing 1 required positional argument
    g()
except TypeError as error:
    print(f"TypeError: {error}")
try:
    # TypeError: unexpected keyword argument 'schedule'
    g(schedule="@hourly")
except TypeError as error:
    print(f"TypeError: {error}")



# --- Named parameters or **kwargs? ---

# --- Example 3 ---
def execute(sql: str, **options: object) -> str:
    """Stand-in for the engine call."""
    return f"executed with {options}"


def run_query(sql: str, **engine_options: object) -> str:
    """Forwarding: options belong to execute(), not to this function."""
    return execute(sql, **engine_options)


print(run_query("SELECT 1", timeout_s=30))



# --- Many parameters: make them keyword-only ---

# --- Example 4 ---
def build_task(
    table: str,
    *,  # everything after * must be passed by name
    schedule: str = "@daily",
    num_retries: int = 3,
    max_concurrent: int = 72,
) -> dict[str, object]:
    return {
        "table": table,
        "schedule": schedule,
        "num_retries": num_retries,
        "max_concurrent": max_concurrent,
    }


# order doesn't matter
print(build_task(
    "my_table", num_retries=1, schedule="@hourly"
))
try:
    # TypeError: positional not allowed
    build_task("my_table", 1, "@hourly")
except TypeError as error:
    print(f"TypeError: {error}")



# --- Validate parameters before rendering ---

# --- Example 5 ---
def build_boolean_mask(predicates: list[str]) -> str:
    if not predicates:
        raise ValueError("No predicates supplied")
    terms = [
        f"IF({predicate}, 1, 0)"
        for predicate in predicates
    ]
    return " + ".join(terms)


print(build_boolean_mask(["is_app", "is_web"]))
try:
    build_boolean_mask([])
except ValueError as error:
    print(f"ValueError: {error}")



# --- Avoid mutable default arguments ---

# --- Example 6 ---
def collect_filters(
    filters: list[str] | None = None
) -> list[str]:
    result = [] if filters is None else list(filters)
    return result


first = collect_filters()
first.append("source = 'app'")
print(first)
# a fresh list: the first call's append did not leak
print(collect_filters())



# --- Closures in loops capture variables, not values ---

# --- Example 7 ---
import functools


def process(source: str) -> str:
    return f"process {source}"


callbacks = [lambda: f"process {source}" for source in (
    "app", "web"
)]
# ['process web', 'process web']
print([callback() for callback in callbacks])

# Bind the current value when the function is created
callbacks = [
    lambda source=source: f"process {source}"
    for source in ("app", "web")
]
print([callback() for callback in callbacks])

callbacks = [functools.partial(
    process, source
) for source in ("app", "web")]
print([callback() for callback in callbacks])



# --- Use generators only for genuinely incremental consumption ---
