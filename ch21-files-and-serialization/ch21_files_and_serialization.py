# Chapter 21: Files and serialization
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- Paths and context managers ---

# --- Example 1 ---
import json
import tempfile
from pathlib import Path

# A temporary directory stands in for the export root, so
# the example is self-contained.
root = Path(tempfile.mkdtemp())
output_dir = root / "2026-11-20"
output_dir.mkdir(parents=True, exist_ok=True)
report = output_dir / "summary.json"

summary = {"table": "events_daily", "rows": 120}
report.write_text(
    json.dumps(summary, indent=2, sort_keys=True),
    encoding="utf-8"
)
print(json.loads(report.read_text(encoding="utf-8")))

(output_dir / "events.csv").write_text(
    "table,rows\nevents_daily,120\n", encoding="utf-8"
)
# sorted: glob order is not defined
for path in sorted(output_dir.glob("*.csv")):
    print(path.name, path.stat().st_size)

# closed even if the block raises
with report.open(encoding="utf-8") as handle:
    first_line = handle.readline()
print(first_line.strip())



# --- CSV: use the csv module ---

# --- Example 2 ---
import csv
import tempfile
from pathlib import Path

root = Path(tempfile.mkdtemp())
path = root / "tables.csv"
path.write_text(
    'table,owner,size_tib\n'
    'events_daily,"growth, west",1.5\n'
    'clicks,ads,0.25\n',
                encoding="utf-8")

with open(path, newline="", encoding="utf-8") as handle:
    # each row is a dict keyed by the header
    rows = list(csv.DictReader(handle))
print(rows[0])  # the quoted comma stayed inside the value
print(float(rows[1]["size_tib"]))

records = [
    {"table": "events_daily",
        "owner": "growth", "size_tib": 1.5},
    {"table": "clicks", "owner": "ads", "size_tib": 0.25},
]
out_path = root / "out.csv"
with open(
    out_path, "w", newline="", encoding="utf-8"
) as handle:
    writer = csv.DictWriter(
        handle, fieldnames=["table", "owner", "size_tib"]
    )
    writer.writeheader()
    writer.writerows(records)
print(out_path.read_text(encoding="utf-8").splitlines())



# --- JSON and JSON Lines ---

# --- Example 3 ---
import io
import json
from datetime import date

day = date(2026, 11, 20)
record = {"table": "events_daily",
    "rows": 120, "checked_at": day.isoformat()}
# stable key order for diffs and tests
text = json.dumps(record, sort_keys=True)
print(text)

try:
    # TypeError: date is not JSON serializable
    json.dumps({"day": day})
except TypeError as error:
    print(f"TypeError: {error}")

records = [{"table": "events_daily", "rows": 120},
    {"table": "clicks", "rows": 45}]
buffer = io.StringIO()
for record in records:  # one JSON object per line
    buffer.write(json.dumps(record) + "\n")

buffer.seek(0)
for line in buffer:  # streams; never loads the whole file
    print(json.loads(line)["table"])

