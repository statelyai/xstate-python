"""Statechart definitions and side-effect-free operations."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterable
from copy import deepcopy
from typing import Any

from .engine import Engine
from .model import Effect, Event, Snapshot, as_event

Step = tuple[Snapshot, list[Effect]]


class Machine:
    def __init__(
        self,
        config: dict,
        *,
        actions: dict | None = None,
        actors: dict | None = None,
        guards: dict | None = None,
        delays: dict | None = None,
        validate: Callable[[str, Any], None] | None = None,
    ):
        self.config = config
        self._definition: str | None = None
        self.actions = dict(actions or {})
        self.actors = dict(actors or {})
        self.guards = dict(guards or {})
        self.delays = dict(delays or {})
        self._validate = validate
        self._engine = Engine(self)

    @classmethod
    def from_json(cls, definition: str | bytes | dict, **sources: Any) -> Machine:
        from .serialization import load_definition

        machine = cls(load_definition(definition, sources), **sources)
        raw = json.loads(definition) if isinstance(definition, (str, bytes)) else definition
        machine._definition = json.dumps(raw, allow_nan=False, ensure_ascii=False)
        return machine

    def to_json(self) -> str:
        """Export a data-only definition. Python functions cannot round-trip."""
        return self._definition or json.dumps(self.config, allow_nan=False, ensure_ascii=False)

    def provide(
        self,
        *,
        actions: dict | None = None,
        actors: dict | None = None,
        guards: dict | None = None,
        delays: dict | None = None,
    ) -> Machine:
        machine = Machine(
            self.config,
            actions=self.actions | (actions or {}),
            actors=self.actors | (actors or {}),
            guards=self.guards | (guards or {}),
            delays=self.delays | (delays or {}),
            validate=self._validate,
        )

        machine._definition = self._definition
        return machine

    def _checked(self, step: Step) -> Step:
        snapshot, _ = step
        if self._validate:
            self._validate("context", snapshot.context)
            if snapshot.status == "done":
                self._validate("output", snapshot.output)
        return step

    def initial(self, input: Any = None) -> Step:
        if self._validate:
            self._validate("input", input)
        return self._checked(self._engine.initial(input))

    def transition(self, snapshot: Snapshot, event: str | Event) -> Step:
        if snapshot.status != "active":
            return snapshot, []
        data = as_event(event)
        if self._validate:
            self._validate("event", data)
        return self._checked(self._engine.transition(snapshot, data))

    def can(self, snapshot: Snapshot, event: str | Event) -> bool:
        return self.check(snapshot, event)["status"] in ("accepted", "partial")

    def check(self, snapshot: Snapshot, event: str | Event) -> dict:
        if snapshot.status != "active":
            return {"status": "unhandled"}
        data = as_event(event)
        if self._validate:
            self._validate("event", data)
        return self._engine.check(snapshot, data)

    def run(self, events: Iterable[str | Event], *, input: Any = None) -> Snapshot:
        """Fold an event trace without executing effects."""
        snapshot, _ = self.initial(input)
        for event in events:
            snapshot, _ = self.transition(snapshot, event)
        return snapshot

    def restore(self, data: dict) -> Snapshot:
        required = {"id", "version", "value", "status", "context", "history", "inputs", "outputs"}
        if (
            not isinstance(data, dict)
            or not required <= data.keys()
            or data.keys() - required - {"output", "error"}
        ):
            raise ValueError("Invalid checkpoint fields")
        for key in ("id", "version"):
            if data[key] != self.config.get(key):
                raise ValueError(f"Checkpoint {key} does not match machine")
        if data.get("status") not in ("active", "done", "stopped", "error"):
            raise ValueError("Invalid checkpoint status")
        for key in ("context", "history", "inputs", "outputs"):
            if not isinstance(data.get(key), dict):
                raise ValueError(f"Invalid checkpoint {key}")
        fields = deepcopy(data)
        del fields["id"], fields["version"]
        active = self._engine.active(fields["value"])
        active_ids = {self._engine.names[path] for path in active}
        if fields["inputs"].keys() - active_ids or fields["outputs"].keys() - active_ids:
            raise ValueError("Checkpoint refers to an inactive state")
        for name, remembered in fields["history"].items():
            path = self._engine.ids.get(name)
            if (
                path is None
                or self._engine.kind[path] != "history"
                or not isinstance(remembered, list)
            ):
                raise ValueError(f"Invalid history state {name!r}")
            for child in remembered:
                target = self._engine.ids.get(child)
                if (
                    target is None
                    or target[: len(path) - 1] != path[:-1]
                    or len(target) < len(path)
                    or self._engine.kind[target] == "history"
                ):
                    raise ValueError(f"Invalid history target {child!r}")
        snapshot = Snapshot(**fields, tags=self._engine.tags(active), _machine=self)
        for name, predicate in self.config.get("invariants", {}).items():
            if not predicate(snapshot):
                raise ValueError(f"Checkpoint violates invariant {name!r}")
        return self._checked((snapshot, []))[0]
