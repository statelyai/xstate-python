"""Statesman lifecycle scenarios and examples from the Servo optimizer test double."""

from xstate import Machine, state, transition

from .case import Case

ROOT = "https://github.com/opsani/statesman/blob/e898d36eeb5c67a71ee2614c54a2482fd9178f6c/"
README = ROOT + "README.md"
TESTS = ROOT + "statesman_test.py"
SERVO = (
    "https://github.com/opsani/servox/blob/6e3d2223150bd329dccf9555fdc2ab0e2adfac0b/tests/fake.py"
)


def start(scope, enq):
    return transition(
        "starting", context={"command": scope.event["command"], "pid": 31337, "logs": []}
    )


def stop(scope, enq):
    enq.raise_event("terminate")
    return transition("stopping", context={"logs": [*scope.context["logs"], "stopping"]})


lifecycle = Machine(
    {
        "initial": "uninitialized",
        "states": {
            "uninitialized": state(on={"start": start}),
            "starting": state(on={"run": transition("running", context={"logs": ["running"]})}),
            "running": state(on={"stop": stop}),
            "stopping": state(
                on={
                    "terminate": lambda s, enq: transition(
                        "stopped",
                        context={
                            "logs": [*s.context["logs"], "terminated"],
                            "command": None,
                            "pid": None,
                        },
                    )
                }
            ),
            "stopped": state(),
        },
    }
)


def count(field):
    return lambda s, enq: transition(context={field: s.context.get(field, 0) + 1})


def checkable(name, on=None):
    return state(entry=count("entries"), on={**(on or {}), "check": transition(name, reenter=True)})


any_state = Machine(
    {
        "initial": "uninitialized",
        "on": {"abort": transition(".aborted")},
        "states": {
            "uninitialized": state(on={"start": transition("waiting")}),
            "waiting": checkable("waiting", {"run": transition("running")}),
            "running": checkable("running", {"stop": transition("stopped")}),
            "stopped": checkable("stopped"),
            "aborted": checkable("aborted"),
        },
    }
)


def record_fields(target, *fields):
    def handle(scope, enq):
        return transition(target, context={k: scope.event[k] for k in fields})

    return handle


def remember(scope, enq):
    name = scope.event["state"]
    return transition("." + name, context={"history": [*scope.context["history"], name]})


history = Machine(
    {
        "context": {"history": []},
        "initial": "ready",
        "on": {"enter": remember},
        "states": {
            key: state()
            for key in (
                "ready",
                "analyzing",
                "awaiting_description",
                "awaiting_measurement",
                "awaiting_adjustment",
                "done",
                "failed",
            )
        },
    }
)


def enter(name):
    return {"type": "enter", "state": name}


requests = {
    "request_description": transition("awaiting_description"),
    "request_measurement": record_fields("awaiting_measurement", "metrics"),
    "recommend_adjustments": record_fields("awaiting_adjustment", "adjustments"),
}
request_chart = Machine(
    {
        "initial": "ready",
        "states": {
            "ready": state(on=requests),
            "analyzing": state(on=requests),
            "awaiting_description": state(),
            "awaiting_measurement": state(),
            "awaiting_adjustment": state(),
        },
    }
)


def named_entry(scope, enq):
    return transition(context={"args": [scope.event["count"], scope.event["foo"]]})


def finish(scope, enq):
    for index, result in enumerate(scope.event["guards"], start=1):
        if result is False:
            return transition(context={"checked": index})
    return transition("stopping", context={"checked": len(scope.event["guards"])})


def append(label):
    return lambda scope, enq: transition(context={"log": [*scope.context["log"], label]})


def terminal(scope, enq):
    enq.raise_event("after_terminate")
    return transition("stopped", context={"log": [*scope.context["log"], "terminate"]})


def run_next(scope, enq):
    events = scope.context["remaining"]
    if not events:
        return None
    enq.raise_event(events[0])
    return transition(context={"remaining": events[1:]})


sequencer = Machine(
    {
        "context": {
            "remaining": [
                {"type": "start", "name": "Foo"},
                {"type": "run", "count": 5, "another": "whatever"},
                "stop",
                "terminate",
                "enter_starting",
            ]
        },
        "on": {"next_transition": run_next},
        "initial": "stopped",
        "states": {
            "stopped": state(
                on={
                    "start": record_fields("starting", "name"),
                    "enter_starting": transition("starting"),
                }
            ),
            "starting": state(on={"run": record_fields("running", "count", "another")}),
            "running": state(on={"stop": transition("stopping", context={"reason": "Foo"})}),
            "stopping": state(on={"terminate": transition("stopped")}),
        },
    }
)


def report_progress(scope, enq):
    value = scope.event.get("progress")
    if not isinstance(value, int) or value >= 100:
        return transition("analyzing")
    previous = scope.context.get("progress")
    if previous is not None and value < previous:
        return {"reject": [{"type": "progress.regressed"}]}
    return transition(context={"progress": value})


def optimizer():
    operations = {
        "request_description": transition("awaiting_description"),
        "request_measurement": transition("awaiting_measurement"),
        "recommend_adjustments": transition("awaiting_adjustment"),
    }
    reset = {
        "description": None,
        "connected": False,
        "progress": None,
        "error": None,
        "command": None,
    }
    sleep = state(entry=transition(context={"command": "sleep"}))
    return Machine(
        {
            "initial": "ready",
            "on": {
                "reset": transition(".ready"),
                "say_hello": transition(context={"connected": True}),
                "say_goodbye": transition(context={"connected": False}),
                "done": transition(".done"),
                "fail": record_fields(".failed", "error"),
            },
            "states": {
                "ready": state(entry=transition(context=reset), on={**operations}),
                "analyzing": state(
                    entry=transition(context={"progress": None, "command": None}), on={**operations}
                ),
                "awaiting_description": state(
                    entry=transition(context={"command": "describe"}),
                    on={"submit_description": record_fields("analyzing", "description")},
                ),
                "awaiting_measurement": state(
                    entry=transition(context={"command": "measure"}),
                    on={"submit_measurement": report_progress},
                ),
                "awaiting_adjustment": state(
                    entry=transition(context={"command": "adjust"}),
                    on={"complete_adjustments": report_progress},
                ),
                "done": sleep,
                "failed": sleep,
            },
        }
    )


servo = optimizer()

CASES = [
    Case(
        "process",
        "Run a command and chain termination after stop",
        README + "#L46-L112",
        "Represent the initial null state explicitly. Raise terminate in the same step and retain abbreviated log entries.",
        lifecycle,
        [
            (
                {"type": "start", "command": "ls -al"},
                "starting",
                {"pid": 31337, "command": "ls -al"},
            ),
            ("run", "running", {"logs": ["running"]}),
            (
                "stop",
                "stopped",
                {"command": None, "pid": None, "logs": ["running", "stopping", "terminated"]},
            ),
        ],
    ),
    Case(
        "abort",
        "Abort from any active state",
        README + "#L391-L428",
        "Implement the any-state abort as a root transition. The invalid stop after abort leaves the snapshot unchanged.",
        any_state,
        [("start", "waiting"), ("run", "running"), ("abort", "aborted"), ("stop", "aborted")],
    ),
    Case(
        "active-check",
        "Reenter whichever state is active",
        README + "#L410-L420",
        "Reuse the abort example. The active-state sentinel becomes a reentering transition on each state, with a counter in place of printing.",
        any_state,
        [
            ("start", "waiting", {"entries": 1}),
            ("check", "waiting", {"entries": 2}),
            ("run", "running", {"entries": 3}),
            ("check", "running", {"entries": 4}),
            ("stop", "stopped", {"entries": 5}),
        ],
    ),
    Case(
        "refused-run",
        "Keep a process in startup when its guard fails",
        README + "#L465-L485",
        "The source guard always declines run. Record the entry announcement and omit the unreachable random termination branch.",
        Machine(
            {
                "initial": "stopped",
                "states": {
                    "stopped": state(on={"start": transition("starting")}),
                    "starting": state(
                        entry=count("announcements"),
                        on={"run": transition("running", guard=lambda: False)},
                    ),
                    "running": state(),
                },
            }
        ),
        [("start", "starting", {"announcements": 1}), ("run", "starting", {"announcements": 1})],
    ),
    Case(
        "process-arguments",
        "Pass different payloads at each stage",
        README + "#L538-L581",
        "Make the arguments visible in context. Replace signature matching with explicit reads of the event payload.",
        Machine(
            {
                "initial": "stopped",
                "states": {
                    "stopped": state(on={"start": record_fields("starting", "process_name")}),
                    "starting": state(on={"run": record_fields("running", "uid", "gid")}),
                    "running": state(on={"stop": record_fields("stopping", "args", "all", "this")}),
                    "stopping": state(),
                },
            }
        ),
        [
            ({"type": "start", "process_name": "servox"}, "starting", {"process_name": "servox"}),
            ({"type": "run", "uid": 0, "gid": 31337}, "running", {"uid": 0, "gid": 31337}),
            (
                {"type": "stop", "args": ["one", "two"], "all": True, "this": "That"},
                "stopping",
                {"all": True, "args": ["one", "two"], "this": "That"},
            ),
        ],
    ),
    Case(
        "analysis-history",
        "Record the analysis state sequence",
        README + "#L675-L705",
        "Store the destination names from direct entry calls. The source history contains full transition objects.",
        history,
        [
            (enter("analyzing"), "analyzing"),
            (enter("awaiting_measurement"), "awaiting_measurement"),
            (enter("done"), "done"),
            (
                enter("failed"),
                "failed",
                {"history": ["analyzing", "awaiting_measurement", "done", "failed"]},
            ),
        ],
    ),
    Case(
        "request-sources",
        "Enforce the optimizer request source list",
        README + "#L726-L762",
        "The README queues consecutive requests but only ready and analyzing accept them. Here a second request stays unhandled until an analysis response exists.",
        request_chart,
        [
            (
                {"type": "request_measurement", "metrics": ["latency"]},
                "awaiting_measurement",
                {"metrics": ["latency"]},
            ),
            ({"type": "recommend_adjustments", "adjustments": ["cpu"]}, "awaiting_measurement"),
        ],
    ),
    Case(
        "entry-payload",
        "Deliver parameters to a state entry handler",
        TESTS + "#L248-L260",
        "Expose the positional count and keyword value in context when stopping begins. The source asserts them inside the callback.",
        Machine(
            {
                "initial": "starting",
                "states": {
                    "starting": state(on={"enter": transition("stopping")}),
                    "stopping": state(entry=named_entry),
                },
            }
        ),
        [({"type": "enter", "count": 1234, "foo": "Bar"}, "stopping", {"args": [1234, "Bar"]})],
    ),
    Case(
        "internal-vs-self",
        "Compare an internal update with self-reentry",
        TESTS + "#L263-L318",
        "Begin in stopping. Count initial entry separately and compare the two transition modes in one trace.",
        Machine(
            {
                "initial": "stopping",
                "context": {"exits": 0},
                "states": {
                    "stopping": state(
                        entry=count("entries"),
                        exit=count("exits"),
                        on={
                            "internal": transition(),
                            "self": transition("stopping", reenter=True),
                        },
                    ),
                },
            }
        ),
        [
            ("internal", "stopping", {"entries": 1, "exits": 0}),
            ("self", "stopping", {"entries": 2, "exits": 1}),
        ],
    ),
    Case(
        "finish-results",
        "Expose a transition callback result",
        TESTS + "#L328-L356",
        "Follow the explicit transition target starting. Store the fixture's result list on the snapshot because queued action return values are ignored.",
        Machine(
            {
                "initial": "stopping",
                "states": {
                    "stopping": state(
                        on={"finish": transition("starting", context={"results": [31337]})}
                    ),
                    "starting": state(),
                },
            }
        ),
        [("finish", "starting", {"results": [31337]})],
    ),
    Case(
        "initial-entry",
        "Permit direct entry only during initialization",
        TESTS + "#L584-L594",
        "Map an initial-only entry policy to a transient permission on the uninitialized state. Later calls stay unhandled instead of raising.",
        Machine(
            {
                "initial": "uninitialized",
                "states": {
                    "uninitialized": state(
                        on={"enter": lambda s, enq: transition(s.event["state"])}
                    ),
                    "starting": state(),
                    "stopping": state(),
                },
            }
        ),
        [(enter("starting"), "starting"), (enter("stopping"), "starting")],
    ),
    Case(
        "reset-cycle",
        "Cycle between programmatically registered states",
        TESTS + "#L678-L702",
        "Start in the fixture’s starting state. Exercise both named events and a finish attempt from an incompatible state.",
        Machine(
            {
                "initial": "starting",
                "states": {
                    "starting": state(on={"finish": transition("stopping")}),
                    "stopping": state(on={"reset": transition("starting")}),
                },
            }
        ),
        [("finish", "stopping"), ("finish", "stopping"), ("reset", "starting")],
    ),
    Case(
        "guard-order",
        "Stop evaluating guards at the first refusal",
        TESTS + "#L987-L998",
        "Provide the guard outcomes in the event. A targetless patch records how many ran, and a second attempt demonstrates success.",
        Machine(
            {
                "initial": "starting",
                "states": {
                    "starting": state(on={"finish": finish}),
                    "stopping": state(),
                },
            }
        ),
        [
            ({"type": "finish", "guards": [False, True]}, "starting", {"checked": 1}),
            ({"type": "finish", "guards": [True, True]}, "stopping", {"checked": 2}),
        ],
    ),
    Case(
        "callback-order",
        "Track termination, stopped entry and the after-event hook",
        TESTS + "#L1158-L1193",
        "Start at stopping. An internal follow-up event records the after-event hook after the entry handler has run.",
        Machine(
            {
                "initial": "stopping",
                "context": {"log": []},
                "states": {
                    "stopping": state(on={"terminate": terminal}),
                    "stopped": state(
                        entry=append("enter stopped"),
                        on={"after_terminate": append("after terminate")},
                    ),
                },
            }
        ),
        [("terminate", "stopped", {"log": ["terminate", "enter stopped", "after terminate"]})],
    ),
    Case(
        "sequence",
        "Consume a fixed queue of lifecycle operations",
        TESTS + "#L1355-L1403",
        "Queue event data instead of coroutine objects. Each next_transition advances one item and an exhausted queue stays idle.",
        sequencer,
        [
            ("next_transition", "starting", {"name": "Foo"}),
            ("next_transition", "running", {"count": 5, "another": "whatever"}),
            ("next_transition", "stopping", {"reason": "Foo"}),
            ("next_transition", "stopped"),
            ("next_transition", "starting", {"remaining": []}),
            ("next_transition", "starting", {"remaining": []}),
        ],
    ),
    Case(
        "servo-description",
        "Receive a connected servo’s description",
        SERVO + "#L110-L188",
        "Use Servo’s optimizer test double. Internal greeting and farewell events preserve the pending operation. The description is plain data.",
        servo,
        [
            ("say_hello", "ready", {"connected": True}),
            ("request_description", "awaiting_description", {"command": "describe"}),
            ("say_goodbye", "awaiting_description", {"connected": False}),
            (
                {"type": "submit_description", "description": {"cpu": 2}},
                "analyzing",
                {"command": None, "description": {"cpu": 2}},
            ),
        ],
    ),
    Case(
        "servo-progress",
        "Accept incremental measurements and reject regressions",
        SERVO + "#L157-L213",
        "Reuse the Servo test double. A backward report yields an XState rejection instead of raising a validation exception.",
        servo,
        [
            ("request_measurement", "awaiting_measurement", {"command": "measure"}),
            (
                {"type": "submit_measurement", "progress": 60},
                "awaiting_measurement",
                {"progress": 60},
            ),
            (
                {"type": "submit_measurement", "progress": 35},
                "awaiting_measurement",
                {"progress": 60},
            ),
            (
                {"type": "submit_measurement", "progress": None},
                "analyzing",
                {"progress": None, "command": None},
            ),
        ],
    ),
    Case(
        "servo-recovery",
        "Fail an adjustment, reset and finish a second attempt",
        SERVO + "#L218-L256",
        "Reuse the Servo test double. Record the error as text, reduce command responses to names and omit adjustment descriptors.",
        servo,
        [
            ("recommend_adjustments", "awaiting_adjustment", {"command": "adjust"}),
            (
                {"type": "fail", "error": "offline"},
                "failed",
                {"command": "sleep", "error": "offline"},
            ),
            ("reset", "ready", {"error": None, "command": None}),
            ("recommend_adjustments", "awaiting_adjustment"),
            ("complete_adjustments", "analyzing"),
            ("done", "done", {"command": "sleep"}),
        ],
    ),
]
