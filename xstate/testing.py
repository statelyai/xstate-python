"""Explore stable machine snapshots with explicit representative events."""

import json
from collections import deque
from collections.abc import Callable, Hashable, Iterable, Iterator
from dataclasses import dataclass
from typing import Any

from .machine import Machine
from .model import Event, Snapshot, as_event


@dataclass(frozen=True)
class Path:
    events: tuple[Event, ...]
    snapshot: Snapshot


def _key(snapshot: Snapshot) -> str:
    return json.dumps(snapshot.to_dict(), sort_keys=True, allow_nan=False)


def shortest_paths(
    machine: Machine,
    events: Iterable[str | Event],
    *,
    input: Any = None,
    key: Callable[[Snapshot], Hashable] = _key,
    limit: int = 10000,
) -> Iterator[Path]:
    """Yield the first trace to each distinct snapshot, in breadth-first order."""
    cases = tuple(map(as_event, events))
    initial, _ = machine.initial(input)
    pending = deque([Path((), initial)])
    seen = {key(initial)}
    if limit < 1:
        raise ValueError("limit must be positive")
    while pending:
        path = pending.popleft()
        yield path
        if path.snapshot.status != "active":
            continue
        for event in cases:
            state, _ = machine.transition(path.snapshot, event)
            identity = key(state)
            if identity in seen:
                continue
            if len(seen) >= limit:
                raise RuntimeError(f"Exploration exceeded {limit} distinct snapshots")
            seen.add(identity)
            pending.append(Path((*path.events, event), state))
