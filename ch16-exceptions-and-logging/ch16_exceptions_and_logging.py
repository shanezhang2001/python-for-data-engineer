# Chapter 16: Exceptions and logging
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- Catch what you can handle ---

# --- Example 1 ---
def parse_count(raw: object) -> int | None:
    try:
        return int(raw)
    except (TypeError, ValueError):
        return None


print(parse_count("42"))
print(parse_count("not-a-number"))
print(parse_count(None))



# --- Translate infrastructure failures and preserve the cause ---

# --- Example 2 ---
class StorageError(Exception):
    """Base error from the storage layer."""


class StorageNotFoundError(StorageError):
    """The path does not exist."""


class RecordStoreError(Exception):
    """The record store could not complete the operation."""


class FakeStorage:
    def list(self, path: str) -> list[str]:
        if path == "missing/":
            raise StorageNotFoundError(path)
        if path == "broken/":
            raise StorageError("connection reset")
        return ["a.json", "b.json"]


storage = FakeStorage()


def list_records(path: str) -> list[str]:
    try:
        entries = storage.list(path)
    except StorageNotFoundError:
        return []
    except StorageError as error:
        raise RecordStoreError(
            f"Could not list {path}"
        ) from error
    return entries


print(list_records("data/"))
print(list_records("missing/"))
try:
    list_records("broken/")
except RecordStoreError as error:
    print(f"RecordStoreError: {error}")
    print(
        f"cause preserved: "
        f"{type(error.__cause__).__name__}"
    )



# --- One module logger; no library-level basicConfig ---

# --- Example 3 ---
import io
import logging

logger: logging.Logger = logging.getLogger(__name__)

# Demo wiring only: a real program configures handlers
# once, in its entry point.
stream = io.StringIO()
handler = logging.StreamHandler(stream)
handler.setFormatter(
    logging.Formatter("%(levelname)s %(message)s")
)
logger.addHandler(handler)
logger.setLevel(logging.INFO)
# demo only: keep the captured stream the single
# destination
logger.propagate = False


class PublishError(Exception):
    pass


def publish(rows: list[int], ds: str) -> None:
    raise PublishError("warehouse unavailable")


row_count, ds = 120, "2026-11-20"
# formatted only if emitted
logger.info("Loaded %d rows for %s", row_count, ds)
try:
    publish([1, 2], ds)
except PublishError:
    # logs the message and the traceback
    logger.exception("Publish failed for %s", ds)
    raised = True

captured = stream.getvalue().splitlines()
print(captured[0])          # the info line
# the exception line; the traceback follows in the log
print(captured[1])
print(captured[-1])         # the traceback's final line

