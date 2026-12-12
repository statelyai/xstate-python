"""Values shared by transition calculation, local actors and durable hosts."""

from __future__ import annotations

import re
from copy import deepcopy
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Literal

if TYPE_CHECKING:
    from .machine import Machine

Event = dict[str, Any]
StateValue = str | dict[str, Any]
Status = Literal["active", "done", "stopped", "error"]


def event_patterns(kind: str):
    """Match exact names, then successively broader segment wildcards."""
    yield kind
    while "." in kind:
        kind = kind.rsplit(".", 1)[0]
        yield kind + ".*"
    if kind != "*":
        yield "*"


def as_event(event: str | Event) -> Event:
    if isinstance(event, str):
        event = {"type": event}
    if not isinstance(event, dict) or not isinstance(event.get("type"), str) or not event["type"]:
        raise ValueError("Expected an event with a nonempty string 'type'")
    return event


@dataclass(frozen=True, slots=True)
class Scope:
    context: dict
    event: Event
    input: Any = None
    output: Any = None


@dataclass(frozen=True, slots=True)
class Effect:
    kind: str
    data: dict


def _matches(value: StateValue, pattern: StateValue) -> bool:
    if isinstance(pattern, str):
        head, *rest = re.split(r"(?<!\\)\.", pattern, maxsplit=1)
        if isinstance(value, str):
            return value == pattern
        return head in value and (not rest or _matches(value[head], rest[0]))
    return isinstance(value, dict) and all(
        key in value and _matches(value[key], sub) for key, sub in pattern.items()
    )


@dataclass(frozen=True, slots=True)
class Snapshot:
    value: StateValue
    context: dict
    status: Status = "active"
    output: Any = None
    history: dict = field(default_factory=dict)
    inputs: dict = field(default_factory=dict)
    tags: frozenset[str] = frozenset()
    error: Any = None
    outputs: dict = field(default_factory=dict)
    _machine: Machine | None = field(default=None, repr=False, compare=False)

    def matches(self, pattern: StateValue) -> bool:
        if isinstance(pattern, str) and pattern.startswith("#"):
            if not self._machine:
                return False
            engine = self._machine._engine
            return engine.ids.get(pattern[1:]) in engine.active(self.value)
        return _matches(self.value, pattern)

    def has_tag(self, tag: str) -> bool:
        return tag in self.tags

    def can(self, event: str | Event) -> bool:
        return self._machine is not None and self._machine.can(self, event)

    def check(self, event: str | Event) -> dict:
        if self._machine is None or self.status != "active":
            return {"status": "unhandled"}
        return self._machine.check(self, event)

    def to_dict(self) -> dict:
        if not self._machine:
            raise ValueError("Snapshot has no machine")
        return deepcopy(
            {
                "id": self._machine.config.get("id"),
                "version": self._machine.config.get("version"),
                "value": self.value,
                "context": self.context,
                "status": self.status,
                "output": self.output,
                "history": self.history,
                "inputs": self.inputs,
                "outputs": self.outputs,
                "error": str(self.error) if isinstance(self.error, BaseException) else self.error,
            }
        )
