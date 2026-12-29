# Chapter 5: Functions, conditionals, and loops
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- def and return ---

# --- Example 1 ---
def partition_key(table: str, ds: str) -> str:
    return f"{table}/ds={ds}"


def row_count_ok(count: int) -> bool:
    if count == 0:
        return False  # an early return: the call ends here
    return True


print(partition_key("events_daily", "2026-11-20"))
print(row_count_ok(0), row_count_ok(1200))



# --- Arguments: positional, keyword, and defaults ---

# --- Example 2 ---
def build_task(
    table, schedule="@daily", *args, retries=3, **kwargs
):
    return {
        "table": table,
        "schedule": schedule,
        "args": args,
        "retries": retries,
        "kwargs": kwargs,
    }


# table by position; schedule uses its default
print(build_task("t"))
print(build_task("t", "@hourly"))  # schedule by position
# schedule by name (keyword argument)
print(build_task("t", schedule="@hourly"))
# retries can only be passed by name
print(build_task(table="t", retries=1))
# extra positional values land in args == ("x", "y")
print(build_task("t", "@daily", "x", "y"))
# extra keyword values land in kwargs == {"owner": "me"}
print(build_task("t", owner="me"))



# --- if/elif/else: mutually exclusive cases ---

# --- Example 3 ---
def notify_for(environment: str) -> list[str]:
    if environment == "test":
        notify = []
    elif environment == "backfill":
        notify = ["owner"]
    elif environment == "production":
        notify = ["task"]
    else:
        raise ValueError(
            f"Unsupported environment: {environment}"
        )
    return notify


print(notify_for("backfill"))
try:
    notify_for("staging")
except ValueError as error:
    print(f"ValueError: {error}")


# --- Example 4 ---
def build_daily() -> str:
    return "daily query"


def build_hourly() -> str:
    return "hourly query"


def build(mode: str) -> str:
    if mode == "daily":
        return build_daily()
    if mode == "hourly":
        return build_hourly()
    raise ValueError(f"Unsupported mode: {mode}")


print(build("hourly"))



# --- Branching on pipeline state: skip, retry, run ---

# --- Example 5 ---
def decide(
    ds: str, loaded: set[str], attempts: int
) -> str:
    if ds in loaded:
        return "skip"
    if attempts >= 3:
        return "fail"
    return "run"


print(decide("2026-11-19", {"2026-11-19"}, 0))
print(decide("2026-11-20", {"2026-11-19"}, 3))
print(decide("2026-11-20", {"2026-11-19"}, 1))



# --- for: over lists, dictionaries, and ranges ---

# --- Example 6 ---
def process(partition: str) -> str:
    return f"processed {partition}"


def render(name: str, condition: str) -> str:
    return f"{name}: {condition}"


partitions = ["2026-11-18", "2026-11-19"]
filter_conditions = {
    "app": "source = 'app'",
    "web": "source = 'web'",
    "store": "source = 'store'",
}

print([process(partition) for partition in partitions])
print([render(name, condition) for name,
    condition in filter_conditions.items()])


# --- Example 7 ---
counts = {"app": 120, "web": 95}
for source in counts:  # keys, in insertion order
    print(source, counts[source])

for attempt in range(3):                 # 0, 1, 2
    print("attempt", attempt)



# --- enumerate and zip, briefly ---

# --- Example 8 ---
partitions = ["2026-11-18", "2026-11-19", "2026-11-20"]
for position, partition in enumerate(partitions):
    print(position, partition)

sources = ["app", "web"]
counts = [120, 95]
print(list(zip(sources, counts)))
print(dict(zip(sources, counts)))  # pairs become a dict



# --- while: loop until a condition changes ---

# --- Example 9 ---
attempts = 0
loaded = False
while not loaded and attempts < 3:
    attempts += 1
    if attempts == 2:  # the second attempt succeeds
        loaded = True

print("attempts:", attempts, "loaded:", loaded)



# --- A first comprehension ---

# --- Example 10 ---
partitions = ["2026-11-18", "2026-11-19", "2026-11-20"]
loaded = {"2026-11-19"}
pending = [ds for ds in partitions if ds not in loaded]
print(pending)
counts = {source: 0 for source in ["app", "web"]}
print(counts)

