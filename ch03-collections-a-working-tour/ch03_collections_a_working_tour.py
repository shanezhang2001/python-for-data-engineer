# Chapter 3: Collections: a working tour
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- list: ordered and growing ---

# --- Example 1 ---
partitions = ["2026-11-18", "2026-11-19"]
partitions.append("2026-11-20")
partitions.extend(["2026-11-21"])
print(partitions)
print(partitions[0], partitions[-1])   # first, last
print(partitions[1:3])  # a slice is a new list
print(len(partitions), "2026-11-20" in partitions)
print(partitions.pop())  # remove and return the last item
print(sorted(["web", "app", "store"]))



# --- tuple: fixed sequences ---

# --- Example 2 ---
columns = ("user_id", "event_count", "revenue")
print(columns[1], len(columns))
# unpacking
name, count, revenue = ("events_daily", 1200, "19.99")
print(name, count)
pair = ("app", "web")
print(pair.count("app"), pair.index("web"))
# a tuple as a dict key
grid_cell = {("events_daily", "2026-11-20"): 1200}
print(grid_cell[("events_daily", "2026-11-20")])



# --- set and frozenset: membership and uniqueness ---

# --- Example 3 ---
finished = {"2026-11-18", "2026-11-19"}
finished.add("2026-11-20")
finished.discard("2026-11-17")       # no error if absent
print("2026-11-19" in finished)
expected = {"app", "web", "store"}
seen = {"app", "web"}
# difference: what is missing
print(sorted(expected - seen))
print(sorted(expected & seen))       # intersection
print(sorted(expected | {"tv"}))     # union
frozen = frozenset({"app", "web"})
# a frozenset can be a dict key
print({frozen: "both sources"})



# --- dict: values by name ---

# --- Example 4 ---
counts = {"app": 120, "web": 95}
print(counts["app"])
print(counts.get("store"))  # None: absent, no error
print(counts.get("store", 0))         # a default instead
counts["store"] = 40
counts.update({"web": 97})
print(counts)
print(list(counts.keys()))
for source, count in counts.items():
    print(source, count)



# --- Converting between collections ---

# --- Example 5 ---
sources = ["app", "web", "app", "store", "web"]
unique = set(sources)
print(sorted(unique))  # deduped; the order is gone
print(tuple(sources), list(("a", "b")))  # list <-> tuple
counts = {"app": 120, "web": 95}
print(sorted(counts.items()))  # dict -> list of pairs
names = ["app", "web"]
print(dict(zip(names, [120, 95])))  # two sequences -> dict
print("2026-11-20".split("-"))
print("-".join(["2026", "11", "20"]))
print(list("app"))

