"""Keyword builders produce ordinary configuration dictionaries."""

from collections.abc import Callable
from typing import Any, Literal

from .effects import Enqueue
from .model import Effect, Scope

Handler = Callable[[Scope, Enqueue], dict | None]
Branch = Handler | dict
Actions = Handler | str | dict | list


def transition(
    target: str | list[str] | None = None,
    *,
    context: dict | None = None,
    guard: Callable[[], bool] | str | dict | None = None,
    effects: list[Effect] | None = None,
    input: Any = None,
    reenter: bool = False,
) -> dict:
    config = {
        "target": target,
        "context": context,
        "guard": guard,
        "effects": effects,
        "input": input,
    }
    if reenter:
        config["reenter"] = True
    return {key: value for key, value in config.items() if value is not None}


def state(
    *,
    on: dict[str, Branch] | None = None,
    entry: Actions | None = None,
    exit: Actions | None = None,
    initial: str | None = None,
    states: dict[str, dict] | None = None,
    type: Literal["atomic", "compound", "final", "history", "parallel", "choice"] | None = None,
    id: str | None = None,
    tags: list[str] | None = None,
    after: dict[int | str, Branch] | None = None,
    always: Branch | None = None,
    invoke: dict | list[dict] | None = None,
    on_done: Branch | None = None,
    on_error: Branch | None = None,
    timeout: str | int | None = None,
    on_timeout: Branch | None = None,
    output: Any = None,
    history: Literal["deep", "shallow"] | None = None,
    target: str | None = None,
    choice: Callable[[Scope], dict] | None = None,
    route: bool | dict | Callable[[Scope], bool | dict | None] | None = None,
    description: str | None = None,
    meta: dict | None = None,
) -> dict:
    config = {
        "on": on,
        "entry": entry,
        "exit": exit,
        "initial": initial,
        "states": states,
        "type": type,
        "id": id,
        "tags": tags,
        "after": after,
        "always": always,
        "invoke": invoke,
        "onDone": on_done,
        "onError": on_error,
        "timeout": timeout,
        "onTimeout": on_timeout,
        "output": output,
        "history": history,
        "target": target,
        "choice": choice,
        "route": route,
        "description": description,
        "meta": meta,
    }
    return {key: value for key, value in config.items() if value is not None}
