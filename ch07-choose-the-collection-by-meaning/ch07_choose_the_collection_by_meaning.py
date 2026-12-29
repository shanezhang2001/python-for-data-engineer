# Chapter 7: Choose the collection by meaning
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- Why collections ---


# --- Choose the collection by meaning ---


# --- What "array" means in Python pipeline code ---

# --- Example 1 ---
# A fixed vocabulary, rendered in order: a tuple.
EVENT_SOURCES = ("app", "web", "store")

# A vocabulary tested only for membership: a frozenset.
DISABLED_SOURCES = frozenset({"store", "test"})

# A schema contract: an explicit ordered list.
ROW_LAYOUT = ["user_id", "event_count", "revenue_usd"]

print(", ".join(EVENT_SOURCES))
print("store" in DISABLED_SOURCES)
print(ROW_LAYOUT.index("event_count"))

