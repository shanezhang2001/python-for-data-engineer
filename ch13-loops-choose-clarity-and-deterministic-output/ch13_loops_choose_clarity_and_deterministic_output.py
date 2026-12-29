# Chapter 13: Loops: choose clarity and deterministic output
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- Use enumerate only when the position has meaning ---

# --- Example 1 ---
def render_bit(predicate: str, bit: int) -> str:
    return f"IF({predicate}, {bit}, 0)"


predicates_in_mask = ["is_app", "is_web"]
terms = []
for bit_index, predicate in enumerate(predicates_in_mask):
    terms.append(render_bit(predicate, 1 << bit_index))

print(terms)



# --- Use range with a step for chunking ---

# --- Example 2 ---
MASK_SIZE = 2


def build_mask(chunk: list[str]) -> str:
    return " + ".join(
        f"IF({predicate}, 1, 0)" for predicate in chunk
    )


predicates = ["p1", "p2", "p3", "p4", "p5"]
masks = []
for start in range(0, len(predicates), MASK_SIZE):
    chunk = predicates[start : start + MASK_SIZE]
    masks.append(build_mask(chunk))

print(masks)



# --- Sort when output must be reproducible ---

# --- Example 3 ---
rules_by_client = {"app": {3, 1, 2}, "web": {9, 7}}

for client in ("app", "web"):
    rule_ids = sorted(rules_by_client[client])
    rule_csv = ", ".join(map(str, rule_ids))
    print(client, rule_csv)



# --- Be explicit about nested iteration ---

# --- Example 4 ---
matrix = [
    [1, 2, 3],
    [4, 5, 6],
    [7, 8, 9],
]

# Index form: when the position itself is needed.
for row in range(len(matrix)):
    for col in range(len(matrix[0])):
        if matrix[row][col] % 3 == 0:
            print(
                f"matrix[{row}][{col}] = "
                f"{matrix[row][col]}"
            )

# Value form: row sums need no indices at all.
print([sum(row) for row in matrix])



# --- itertools and collections for common loop shapes ---

# --- Example 5 ---
from collections import deque
from dataclasses import dataclass
# batched: Python 3.12+
from itertools import batched, chain, groupby, islice


@dataclass
class Row:
    owner: str


tables_by_owner = {"growth": ["t1", "t2"], "ads": ["t3"]}
# flatten one level
all_tables = list(
    chain.from_iterable(tables_by_owner.values())
)
print(all_tables)

rows = iter([10, 20, 30, 40, 50])
# first N of any iterable
first_ten = list(islice(rows, 10))
print(first_ten)

ids = [1, 2, 3, 4, 5]
# tuples of up to 2 items
print([batch for batch in batched(ids, 2)])

rows = [Row("growth"), Row("ads"), Row("growth")]
# groupby needs sorted input
rows_by_owner = sorted(rows, key=lambda row: row.owner)
for owner, owner_rows in groupby(
    rows_by_owner, key=lambda row: row.owner
):
    print(owner, len(list(owner_rows)))

# keeps only the last 3
recent_errors: deque[str] = deque(maxlen=3)
for error in ["e1", "e2", "e3", "e4"]:
    recent_errors.append(error)
print(list(recent_errors))

