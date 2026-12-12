"""Translate state lifecycle and serialized actions to deferred effects."""

from __future__ import annotations

import math
import re
from typing import Any

from ._chart import many
from .model import Effect, Scope, as_event


def resolve(value: Any, scope: Scope):
    return value(scope) if callable(value) else value


def milliseconds(value) -> int | float:
    if isinstance(value, (int, float)) and math.isfinite(value) and value >= 0:
        return value
    if isinstance(value, str):
        if value.isdigit():
            return int(value)
        if value.startswith("P"):
            match = re.fullmatch(
                r"P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+(?:\.\d+)?)S)?)?", value
            )
            factors = (86400000, 3600000, 60000, 1000)
        else:
            match = re.fullmatch(
                r"(?:(\d+(?:\.\d+)?)h)?(?:(\d+(?:\.\d+)?)m)?(?:(\d+(?:\.\d+)?)s)?(?:(\d+(?:\.\d+)?)ms)?",
                value.strip().lower(),
            )
            factors = (3600000, 60000, 1000, 1)
        if match and any(match.groups()):
            return sum(
                float(number or 0) * factor for number, factor in zip(match.groups(), factors)
            )
    raise ValueError(f"Unknown or invalid delay {value!r}")


def timers(state, name):
    for delay in state.get("after", {}):
        key = int(delay) if str(delay).isdigit() else delay
        yield f"after:{name}:{key}", delay, {"type": "xstate.after", "stateId": name, "delay": key}
    if "timeout" in state:
        yield f"timeout:{name}", state["timeout"], {"type": "xstate.timeout.state", "stateId": name}


class Effects:
    def __init__(self, machine):
        self.machine = machine
        self.pending: list[Effect] = []
        self.raised = []

    def settle(self) -> list[Effect]:
        """Children whose entire lifetime fits inside one turn never start."""
        starts = {}
        skipped: set[int] = set()
        for index, effect in enumerate(self.pending):
            if effect.kind == "spawn":
                starts[effect.data["id"]] = index
            elif effect.kind == "stop" and effect.data["id"] in starts:
                skipped.update((starts.pop(effect.data["id"]), index))
        if not skipped:
            return self.pending
        return [effect for i, effect in enumerate(self.pending) if i not in skipped]

    def delay(self, value, scope):
        if isinstance(value, str):
            value = self.machine.delays.get(
                value, self.machine.config.get("delays", {}).get(value, value)
            )
        return milliseconds(resolve(value, scope))

    def enter(self, state, name, invokes, scope):
        for key, invoke in invokes.items():
            data = {"id": key, "src": invoke["src"], "input": resolve(invoke.get("input"), scope)}
            if "timeout" in invoke:
                data["timeout"] = self.delay(invoke["timeout"], scope)
            if "onSnapshot" in invoke or invoke.get("syncSnapshot"):
                data["syncSnapshot"] = True
            if "registryKey" in invoke:
                data["registryKey"] = invoke["registryKey"]
            self.pending.append(Effect("spawn", data))
        for key, delay, event in timers(state, name):
            self.pending.append(
                Effect(
                    "schedule",
                    {"id": key, "delay": self.delay(delay, scope), "event": event, "to": "#_self"},
                )
            )

    def exit(self, state, name, invokes):
        for key, _, _ in reversed(list(timers(state, name))):
            self.pending.append(Effect("cancel", {"id": key}))
        for key in invokes:
            self.pending.append(Effect("stop", {"id": key}))

    def apply(self, result, scope, state_id):
        context = scope.context
        if not result:
            return context
        if isinstance(result, dict) and "type" not in result:
            if "context" in result:
                context = context | resolve(result["context"], scope)
            actions = many(result.get("actions")) + many(result.get("effects"))
        else:
            actions = many(result)
        for action in actions:
            if isinstance(action, Effect):
                kind, data = action.kind, action.data
            else:
                data = {"type": action} if isinstance(action, str) or callable(action) else action
                name = data["type"]
                if isinstance(name, str) and name.startswith("@xstate."):
                    kind = name[8:]
                    data = {k: v for k, v in data.items() if k != "type"}
                    if kind not in {"raise", "emit", "log", "assign", "cancel"}:
                        raise ValueError(f"Unsupported built-in action {name!r}")
                else:
                    kind = "action"
            if kind == "assign":
                context = context | resolve(
                    data["context"], Scope(context, scope.event, scope.input)
                )
            elif kind == "raise":
                event = as_event(data["event"])
                if data.get("delay") is None:
                    self.raised.append(event)
                else:
                    self.pending.append(
                        Effect(
                            "schedule",
                            {
                                "event": event,
                                "id": data.get("id"),
                                "delay": self.delay(data["delay"], scope),
                                "to": "#_self",
                            },
                        )
                    )
            elif kind == "action":
                self.pending.append(
                    Effect(
                        "action",
                        {
                            "type": data["type"],
                            "stateId": state_id,
                            "params": data.get("params"),
                            "scope": Scope(context, scope.event, scope.input),
                        },
                    )
                )
            else:
                self.pending.append(Effect(kind, data))
        return context
