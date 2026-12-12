"""Construct effects for a transition's effects list."""

from collections.abc import Callable
from typing import Any, ParamSpec, overload

from .model import Effect, Event, as_event

P = ParamSpec("P")


@overload
def action(fn: Callable[P, Any], /, *args: P.args, **kwargs: P.kwargs) -> Effect: ...


@overload
def action(fn: str, /, *args: Any, **kwargs: Any) -> Effect: ...


def action(fn: str | Callable[..., Any], /, *args: Any, **kwargs: Any) -> Effect:
    return Effect("action", {"type": fn, "args": args, "kwargs": kwargs})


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


class Enqueue:
    """Collect a single handler's effects until its branch is selected."""

    def __init__(self) -> None:
        self._effects: list[Effect] = []

    @overload
    def __call__(self, fn: Callable[P, Any], /, *args: P.args, **kwargs: P.kwargs) -> None: ...

    @overload
    def __call__(self, fn: str, /, *args: Any, **kwargs: Any) -> None: ...

    def __call__(self, fn: str | Callable[..., Any], /, *args: Any, **kwargs: Any) -> None:
        self._effects.append(action(fn, *args, **kwargs))

    def emit(self, event: str | Event) -> None:
        self._effects.append(emit(event))

    def raise_event(self, event: str | Event) -> None:
        self._effects.append(raise_event(event))

    def send(self, event: str | Event, *, to: str = "#_self") -> None:
        self._effects.append(send(event, to=to))

    def schedule(self, event: str | Event, *, delay: int, id: str, to: str = "#_self") -> None:
        self._effects.append(schedule(event, delay=delay, id=id, to=to))

    def cancel(self, id: str) -> None:
        self._effects.append(cancel(id))

    def spawn(self, src: Any, *, id: str, input: Any = None) -> None:
        self._effects.append(spawn(src, id=id, input=input))

    def stop(self, id: str) -> None:
        self._effects.append(stop(id))
