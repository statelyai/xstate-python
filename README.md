# XState for Python

Define a statechart in Python or load an XState v6 JSON definition. Replay events in a test, run a local actor, or connect a workflow host.

This rewrite targets `xstate@6.0.0-beta.12`. It changes the previous Python API. See [compatibility and limits](docs/compatibility.md) before migrating.

## Install from source

Use Python 3.11 or later. The core uses the standard library.

```sh
python -m pip install .
```

## Define a machine

A handler receives the current context and the event. Return a transition to accept the event or `None` to let a parent handle it. Context updates replace the specified top-level fields.

```python
from xstate import Actor, Machine, Scope, state, transition


def submit(scope: Scope) -> dict | None:
    if scope.event["quantity"] < 1:
        return None
    return transition("accepted", context={"quantity": scope.event["quantity"]})


order = Machine(
    {
        "id": "order",
        "version": "1",
        "initial": "draft",
        "states": {
            "draft": state(on={"submit": submit}),
            "accepted": state(type="final", output=lambda s: s.context["quantity"]),
        },
    }
)

with Actor(order) as actor:
    assert not actor.snapshot.can({"type": "submit", "quantity": 0})
    actor.send({"type": "submit", "quantity": 3})
    assert actor.snapshot.output == 3
```

The context manager starts the actor and stops it on exit. Use `actor.subscribe(fn)` for snapshots and `actor.on("receipt", fn)` for emitted events. Each returns a subscription with `unsubscribe()`. Use `actor.select(lambda s: s.value).subscribe(fn)` to receive only changes to the state value. An invoked async generator can yield events to the parent until it completes or its state exits.

## Import XState JSON

Pass the output of JavaScript's `machineToJSON` as a dictionary, string, or bytes. The JSON form uses XState's field names, including `onDone` and `onError`.

```python
from pathlib import Path
from xstate import Machine

order = Machine.from_json(Path("examples/order.json").read_bytes())
pending, effects = order.initial()
packing, effects = order.transition(pending, "pay")
assert pending.matches("pending")
assert packing.matches("packing")
assert order.run(["pay", "ship"]).output == {"shipped": True}
```

Pass implementations as `actions=`, `guards=`, `actors=`, or `delays=` dictionaries. Named actions and guards take `(scope, params)`. Invoked functions take one input. Replace JavaScript expressions with named sources before import. The loader rejects `@code` and `@expr` and reports the field path. Use `machine.to_json()` for data-only definitions.

## Run effects

Keep transition functions deterministic. Treat the configuration, event, and snapshot data as read-only. The pure methods return effects for inspection. An actor executes them after the transition settles.

```python
from xstate import Actor, Machine, SimulatedClock, emit, state, transition

reminder = Machine(
    {
        "initial": "waiting",
        "states": {
            "waiting": state(after={1000: transition("sent", effects=[emit("remind")])}),
            "sent": state(type="final"),
        },
    }
)

clock = SimulatedClock()
received = []
with Actor(reminder, clock=clock) as actor:
    actor.on("remind", received.append)
    clock.advance(1000)
    assert received == [{"type": "remind"}]
```

Use `raise_event` for internal events in the same step. Use `send` for mailbox delivery and `schedule` with `cancel` for named timers. Delays use milliseconds. An invocation stops when its state exits. A child created with `spawn` runs until completion, explicit `stop`, or parent shutdown.

Start async invocations inside a running asyncio loop. Await `actor.result(timeout=5)` for final output or `actor.wait_for(predicate, timeout=5)` for a snapshot. These wait timeouts use seconds. See [the async download example](examples/download.py) and [callback cleanup tests](tests/test_actor.py).

## Save and resume

Use `machine.restore(snapshot.to_dict())` to resume pure calculations. For running actors, include children and timers.

```python
import json
from xstate import Actor, Machine

review = Machine({"id": "review", "version": "1", "on": {"edit": {"context": {"dirty": True}}}})
with Actor(review) as actor:
    actor.send("edit")
    saved = json.dumps(actor.get_persisted_snapshot())

with Actor.restore(review, json.loads(saved)) as resumed:
    assert resumed.snapshot.context["dirty"]
```

Use JSON-compatible values and assign a machine ID and version. Change the version when checkpoints require migration. Pending function calls restart on restore. Use idempotent handlers or [a durable host](docs/durable.md) for external work.

## Test behavior

- [Explore shortest paths](examples/order.py) with explicit event examples. The search raises if it exceeds its snapshot limit.
- [Branch a system](tests/test_system.py) with `System.initial(machine)`. Call `system.send(event)` or `system.advance(milliseconds)` to return a new system and its external effects.
- [Run the beta comparison](CONTRIBUTING.md) to compare Python snapshots with JavaScript.
- [Run Ray, Pykka, or Temporal](docs/durable.md) with the corresponding optional dependency.
