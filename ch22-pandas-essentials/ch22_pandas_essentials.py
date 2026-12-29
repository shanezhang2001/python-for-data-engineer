# Chapter 22: pandas essentials
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- Habits that prevent silent errors ---

# --- Example 1 ---
import pandas as pd

rows = [
    {
        "table": "events_daily",
        "source": "app",
        "events": 1000,
        "conversions": 50,
        "account_id": 9007199254740993
    },
    {"table": "events_daily", "source": "web",
        "events": 0, "conversions": 0, "account_id": 101},
    {"table": "clicks", "source": "app", "events": 500,
        "conversions": 25, "account_id": 102},
    {"table": "clicks", "source": None,
        "events": 10, "conversions": 1, "account_id": 103},
]
df = pd.DataFrame(rows)

# Column math instead of row-by-row apply; NaN where events
# == 0
df["rate"] = df["conversions"] / df["events"].where(
    df["events"] > 0
)
print(df["rate"].tolist())

# Nullable integer dtype keeps large IDs exact; float64
# loses precision above 2**53
df["account_id"] = df["account_id"].astype("Int64")
print(df["account_id"].dtype, df.loc[0, "account_id"])


# --- Example 2 ---
import pandas as pd

df = pd.DataFrame([
    {"table": "events_daily",
        "source": "app", "events": 1000},
    {"table": "events_daily",
        "source": "web", "events": 800},
    {"table": "clicks", "source": "app", "events": 500},
    {"table": "clicks", "source": None, "events": 10},
])
owners = pd.DataFrame([
    {"table": "events_daily", "owner": "growth"},
    {"table": "clicks", "owner": "ads"},
])

# Assert the join cardinality you expect, and see the rows
# that did not match
merged = df.merge(owners, on="table",
    how="left", validate="many_to_one", indicator=True)
print(merged["_merge"].tolist())
unmatched = merged[merged["_merge"] == "left_only"]
print(len(unmatched))

# groupby drops rows whose key is NaN unless told otherwise
totals = df.groupby("source", dropna=False)["events"].sum()
print(totals.to_dict())

# Modify with .loc or assign, never chained indexing
df.loc[df["events"] < 0, "events"] = 0
df = df.assign(is_large=df["events"] > 1_000_000)
print(df["is_large"].tolist())



# --- Reading exploration results: correlation, categories, deciles ---

# --- Example 3 ---
import pandas as pd

# A small deterministic sample standing in for an explored
# table:
# 40 applicants, a score, two numeric features, a channel,
# and a bad flag.
rows = []
for i in range(40):
    score = 300 + (i * 37) % 500
    rows.append({
        "score": score,
        "income_k": 30 + (i * 13) % 90,
        "debt_k": (i * 7) % 40,
        "channel": ["web", "app", "store"][i % 3],
        "bad": 1 if score < 420 and i % 3 != 0 else 0,
    })
df = pd.DataFrame(rows)

corr = df[
    ["score", "income_k", "debt_k", "bad"]
].corr().round(2)
print(corr.loc[
    "bad", ["score", "income_k", "debt_k"]
].to_dict())
print(df["channel"].value_counts().to_dict())


# --- Example 4 ---
import pandas as pd

rows = []
for i in range(40):
    score = 300 + (i * 37) % 500
    rows.append({"score": score,
        "bad": 1 if score < 420 and i % 3 != 0 else 0})
df = pd.DataFrame(rows)

# Rank first (method="first") so qcut gets unique edges
# even with tied scores.
df["decile"] = pd.qcut(
    df["score"].rank(method="first"), 10, labels=False
)
bad_rate = df.groupby("decile")["bad"].mean().round(3)
print(bad_rate.to_dict())

