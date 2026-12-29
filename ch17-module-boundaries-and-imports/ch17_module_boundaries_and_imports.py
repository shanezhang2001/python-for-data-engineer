# Chapter 17: Module boundaries and imports
# Essential Python for Data Engineers — Shane Zhang
# Code blocks extracted verbatim from the book, in order. Python 3.12+.


# --- Organize imports; keep modules import-light ---

# --- Example 1 ---
# The conventional layout at the top of a module:
from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field

# from internal_package import DomainType
# from my_project.domain.helper import build_fragment

print(json.dumps({"imports": "grouped"}))
print(logging.getLogger(__name__).name)
print(dataclass.__name__, field.__name__)



# --- No clients at import time: lazy factories, injected dependencies ---

# --- Example 2 ---
# Before: the client is created at import time.
class WarehouseClient:
    """Stand-in for a real warehouse client; connecting is the expensive part."""

    def __init__(self, dsn: str) -> None:
        self.dsn = dsn
        print(f"connecting to {dsn}")


# importing this module connects
CLIENT = WarehouseClient("warehouse://prod")


def count_events(ds: str) -> str:
    return f"{CLIENT.dsn}: counting events_daily for {ds}"


print(count_events("2026-11-20"))


# --- Example 3 ---
# After: a lazy factory creates the client on first use;
# callers pass it in.
class WarehouseClient:
    """Stand-in for a real warehouse client; connecting is the expensive part."""

    def __init__(self, dsn: str) -> None:
        self.dsn = dsn
        print(f"connecting to {dsn}")


_client: WarehouseClient | None = None


def get_client(
    dsn: str = "warehouse://prod"
) -> WarehouseClient:
    global _client
    if _client is None:
        _client = WarehouseClient(dsn)
    return _client


def count_events(client: WarehouseClient, ds: str) -> str:
    return f"{client.dsn}: counting events_daily for {ds}"


print("module imported: no connection yet")
print(count_events(get_client(), "2026-11-20"))
# same client, no reconnect
print(count_events(get_client(), "2026-11-21"))

