"""Construct effects for a transition's effects list."""

from collections.abc import Callable
from typing import Any

from .model import Effect, Event, Scope, as_event


def action(fn: str | Callable[[Scope, Any], Any], params: Any = None) -> Effect:
    return Effect("action", {"type": fn, "params": params})


def emit(event: str | Event) -> Effect:
    return Effect("emit", {"event": as_event(event)})


def raise_event(event: str | Event) -> Effect:
    """Process an internal event before the next mailbox event."""
    return Effect("raise", {"event": as_event(event)})


def send(event: str | Event, *, to: str = "#_self") -> Effect:
    return Effect("send", {"event": as_event(event), "to": to})


def schedule(event: str | Event, *, delay: int, id: str, to: str = "#_self") -> Effect:
    if delay < 0:
        raise ValueError("Delay must be nonnegative")
    return Effect("schedule", {"event": as_event(event), "to": to, "delay": delay, "id": id})


def cancel(id: str) -> Effect:
    return Effect("cancel", {"id": id})


def spawn(src: Any, *, id: str, input: Any = None) -> Effect:
    return Effect("spawn", {"id": id, "src": src, "input": input})


def stop(id: str) -> Effect:
    return Effect("stop", {"id": id})
