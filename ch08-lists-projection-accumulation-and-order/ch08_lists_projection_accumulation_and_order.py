# Chapter 8: Lists: projection, accumulation, and order
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- Use a comprehension for one readable transformation ---

# --- Example 1 ---
from dataclasses import dataclass


@dataclass
class Column:
    name: str


schema = [Column("user_id"),
    Column("event_count"), Column("revenue_usd")]
names = ["app", "web", "test"]
disabled_names = {"test"}
grouping_sets = [["ds"], ["ds", "source"]]

column_names = [column.name for column in schema]
group_bys = [
    ",".join(columns) for columns in grouping_sets
]
active_names = [
    name for name in names if name not in disabled_names
]

print(column_names)
print(group_bys)
print(active_names)



# --- Use append/extend for conditional construction, then join once ---

# --- Example 2 ---
def build_filtered_sum(name: str, condition: str) -> str:
    return (
        f"SUM(CASE WHEN {condition} THEN 1 ELSE 0 END) "
        f"AS {name}_count"
    )


def build_pivot(
    metric: str, sources: list[str]
) -> list[str]:
    return [
        f"SUM({metric}_{source}) AS {metric}_{source}"
        for source in sources
    ]


filter_conditions = {
    "app": "source = 'app'",
    "web": "source = 'web'",
    "store": "source = 'store'",
}
ordered_metrics = ["clicks", "views"]
sources = ["app", "web"]

fragments: list[str] = []
fragments.append("SUM(location_count) AS total_events")
for name, condition in filter_conditions.items():
    fragments.append(build_filtered_sum(name, condition))

for metric in ordered_metrics:
    fragments.extend(build_pivot(metric, sources))

select_list = ",\n    ".join(fragments)
print(select_list)



# --- Copy before local mutation ---

# --- Example 3 ---
shared_items = ["ds", "source"]
extra_items = ["channel"]

local_items = list(shared_items)
local_items.extend(extra_items)

shared_columns = {"ds": "DATE", "source": "VARCHAR"}
extra_columns = {"channel": "VARCHAR"}

local_columns = dict(shared_columns)
local_columns.update(extra_columns)

print(local_items)
print(local_columns)
# unchanged: the copy absorbed the mutation
print(shared_items)


# --- Example 4 ---
li = [1, 2, 3]
li2 = li      # an alias: the same object
li3 = li[:]   # a copy: a new list with the same items

li[0] = 0
print(li2)    # the alias sees the change
print(li3)    # the copy does not



# --- Sort with a key: one key, several keys, a custom order ---

# --- Example 5 ---
# (team, priority, ticket_id)
tickets = [[5, "High", 3],
    [2, "Med", 2], [5, "High", 1], [2, "High", 4]]

# Team descending, ticket ID ascending: negate the numeric
# key.
by_team = sorted(tickets, key=lambda t: (-t[0], t[2]))
print(by_team)

# The same order in two stable passes: least important key
# first.
two_pass = sorted(tickets, key=lambda t: t[2])
two_pass = sorted(
    two_pass, key=lambda t: t[0], reverse=True
)
print(two_pass == by_team)


# --- Example 6 ---
tickets = [[5, "High", 3],
    [2, "Med", 2], [5, "High", 1], [2, "High", 4]]
priority_map = {"High": 1, "Med": 2, "Low": 3}

# Team ascending, then priority (High first), then ticket
# ID ascending.
ordered = sorted(
    tickets, key=lambda t: (t[0], priority_map[t[1]], t[2])
)
for team, priority, ticket_id in ordered:
    print(team, priority, ticket_id)



# --- A list is a stack; a deque is a queue ---

# --- Example 7 ---
from collections import deque

stack = ["base"]
stack.append("middle")
stack.append("top")
print(stack.pop())  # the most recent item comes off first
print(stack)

queue: deque[str] = deque()
queue.append("first")
queue.append("second")
print(queue.popleft())      # the oldest item leaves first
print(list(queue))

