"""Statechart and monitor scenarios from Sismic's YAML examples and tests."""

from xstate import Machine, state, transition

from .case import Case

ROOT = "https://github.com/AlexandreDecan/sismic/blob/f429973ef3e98d064167762d40195345c677bbf4/"
EXAMPLES = ROOT + "docs/examples/"
FIXTURES = ROOT + "tests/yaml/"


def after(state_id, ms):
    return {"type": "xstate.after", "stateId": state_id, "delay": ms}


def select_floor(scope, enq):
    return transition(context={"destination": scope.event["floor"]})


def close_doors(scope, enq):
    if scope.context["destination"] != scope.context["current"]:
        return transition("doorsClosed", context={"doors_open": False})


def travel(scope, enq):
    distance = scope.context["destination"] - scope.context["current"]
    if distance:
        return transition("movingUp" if distance > 0 else "movingDown")
    return transition("doorsOpen", context={"doors_open": True})


def move(delta):
    return state(
        entry=lambda scope, enq: transition(context={"current": scope.context["current"] + delta}),
        always=transition("doorsClosed"),
    )


elevator = Machine(
    {
        "context": {"current": 0, "destination": 0, "doors_open": True},
        "type": "parallel",
        "states": {
            "movingElevator": state(
                initial="doorsOpen",
                states={
                    "doorsOpen": state(
                        always=close_doors,
                        after={
                            10000: lambda scope, enq: (
                                transition(
                                    "doorsClosed", context={"destination": 0, "doors_open": False}
                                )
                                if scope.context["current"] > 0
                                else None
                            )
                        },
                    ),
                    "doorsClosed": state(always=travel),
                    "movingUp": move(1),
                    "movingDown": move(-1),
                },
            ),
            "floorListener": state(
                initial="floorSelecting",
                states={"floorSelecting": state(on={"floorSelected": select_floor})},
            ),
        },
    }
)
parked = {"movingElevator": "doorsOpen", "floorListener": "floorSelecting"}


def button(floor):
    def press(scope, enq):
        enq.emit({"type": "floorSelected", "floor": floor})
        return transition(context={"selected": floor})

    return state(on={f"button_{floor}_pushed": press})


buttons = Machine({"type": "parallel", "states": {f"button_{n}": button(n) for n in range(4)}})
panel: dict[str, dict] = {f"button_{n}": {} for n in range(4)}


def count_floor(scope, enq):
    delta = {"movingUp": 1, "movingDown": -1}.get(scope.event["state"])
    if delta:
        return transition(context={"floor": scope.context["floor"] + delta})


def movement(scope, enq):
    if scope.event["state"] == "moving":
        return transition("moving" if scope.event["type"] == "state entered" else "standing")


floor_watch = Machine(
    {
        "context": {"floor": 0},
        "initial": "standing",
        "states": {
            "standing": state(
                on={"state entered": movement},
                always=lambda s, enq: transition("fail") if s.context["floor"] == 7 else None,
            ),
            "moving": state(on={"state entered": count_floor, "state exited": movement}),
            "fail": state(type="final"),
        },
    }
)
timeout_watch = Machine(
    {
        "context": {"floor": 0},
        "initial": "active",
        "states": {
            "active": state(
                type="parallel",
                states={
                    "guess floor": state(on={"state entered": count_floor}),
                    "check timeout": state(
                        initial="standing",
                        states={
                            "standing": state(
                                on={"state entered": movement},
                                after={
                                    12000: lambda s, enq: (
                                        transition("timeout") if s.context["floor"] else None
                                    )
                                },
                            ),
                            "moving": state(on={"state exited": movement}),
                            "timeout": state(type="final"),
                        },
                    ),
                },
            )
        },
    }
)
depart = {"type": "state entered", "state": "moving"}
up = {"type": "state entered", "state": "movingUp"}
arrive = {"type": "state exited", "state": "moving"}


def watch(status):
    return {"active": {"guess floor": {}, "check timeout": status}}


def tick(delta):
    return lambda scope, enq: transition(context={"timer": scope.context["timer"] + delta})


microwave = Machine(
    {
        "context": {"timer": 0},
        "initial": "door closed",
        "on": {"cooking_stop": transition(context={"timer": 0})},
        "states": {
            "door closed": state(
                initial="closed without item",
                states={
                    "closed without item": state(
                        on={"door_opened": transition("#door opened.opened without item")}
                    ),
                    "closed with item": state(
                        initial="program mode",
                        on={
                            "timer_inc": tick(1),
                            "timer_dec": lambda s, enq: (
                                transition(context={"timer": s.context["timer"] - 1})
                                if s.context["timer"] >= 0
                                else None
                            ),
                            "timer_reset": transition(context={"timer": 0}),
                            "door_opened": transition("#door opened.opened with item"),
                        },
                        states={
                            "program mode": state(
                                initial="not ready",
                                states={
                                    "not ready": state(
                                        always=lambda s, enq: (
                                            transition("ready") if s.context["timer"] > 0 else None
                                        )
                                    ),
                                    "ready": state(
                                        always=lambda s, enq: (
                                            transition("not ready")
                                            if not s.context["timer"]
                                            else None
                                        ),
                                        on={"cooking_start": transition("#cook")},
                                    ),
                                },
                            ),
                            "cooking mode": state(
                                id="cook",
                                entry=lambda s, enq: enq.emit("heating_on"),
                                exit=lambda s, enq: enq.emit("heating_off"),
                                on={"timer_tick": tick(-1)},
                                always=lambda s, enq: (
                                    transition("program mode") if not s.context["timer"] else None
                                ),
                            ),
                        },
                    ),
                },
            ),
            "door opened": state(
                initial="opened without item",
                states={
                    "opened without item": state(
                        on={
                            "item_placed": transition("opened with item"),
                            "door_closed": transition("#door closed"),
                        }
                    ),
                    "opened with item": state(
                        on={
                            "item_removed": transition("opened without item"),
                            "door_closed": transition("#door closed.closed with item"),
                        }
                    ),
                },
            ),
        },
    }
)


def loaded(mode):
    return {"door closed": {"closed with item": mode}}


heating_start = Machine(
    {
        "initial": "door is closed",
        "states": {
            "door is closed": state(on={"door_opened": transition("door is opened")}),
            "door is opened": state(
                on={
                    "door_closed": transition("door is closed"),
                    "heating_on": transition("failure"),
                }
            ),
            "failure": state(type="final"),
        },
    }
)
heating_stop = Machine(
    {
        "initial": "heating is off",
        "states": {
            "heating is off": state(on={"heating_on": transition("heating is on")}),
            "heating is on": state(
                on={
                    "heating_off": transition("heating is off"),
                    "door_opened": transition("heating is on while door is opened"),
                }
            ),
            "heating is on while door is opened": state(
                on={
                    "heating_off": transition("heating is off"),
                    "timer_tick": transition("failure"),
                }
            ),
            "failure": state(type="final"),
        },
    }
)


def elapsed(scope, enq):
    return transition(
        "running", reenter=True, context={"elapsed_time": scope.context["elapsed_time"] + 1}
    )


stopwatch = Machine(
    {
        "type": "parallel",
        "context": {"elapsed_time": 0},
        "states": {
            "timer": state(
                initial="stopped",
                on={"reset": transition(context={"elapsed_time": 0})},
                states={
                    "stopped": state(on={"start": transition("running")}),
                    "running": state(on={"stop": transition("stopped")}, after={1000: elapsed}),
                },
            ),
            "display": state(
                initial="actual time",
                states={
                    "actual time": state(on={"split": transition("lap time")}),
                    "lap time": state(on={"split": transition("actual time")}),
                },
            ),
        },
    }
)
running = {"timer": "running", "display": "actual time"}
split = {"timer": "running", "display": "lap time"}


def append(text):
    return lambda s, enq: transition(context={"output": s.context["output"] + text})


def style(name):
    key = name[0]
    return state(
        initial="off",
        states={
            "off": state(on={event: transition("on") for event in ("toggle", f"toggle_{name}")}),
            "on": state(
                entry=append(f"[{key}]"),
                exit=append(f"[/{key}]"),
                on={event: transition("off") for event in ("toggle", f"toggle_{name}")},
            ),
        },
    )


writer = Machine(
    {
        "initial": "active",
        "context": {"output": ""},
        "states": {
            "active": state(
                type="parallel",
                states={
                    "listening": state(
                        on={
                            "leave": transition("#finished"),
                            "keyPress": lambda s, enq: transition(
                                context={"output": s.context["output"] + s.event["key"]}
                            ),
                        }
                    ),
                    "options": state(
                        type="parallel", states={"bold": style("bold"), "italic": style("italic")}
                    ),
                },
            ),
            "finished": state(type="final"),
        },
    }
)
styled = {"active": {"listening": {}, "options": {"bold": "on", "italic": "on"}}}


def process(n):
    advance = f"next{n}"
    return state(
        initial=f"s{n}1",
        states={
            f"s{n}1": state(on={advance: transition(f"s{n}2")}),
            f"s{n}2": state(on={advance: transition(f"s{n}3"), f"error{n}": transition("#pause")}),
            f"s{n}3": state(type="final"),
        },
    )


deep = Machine(
    {
        "initial": "active",
        "states": {
            "active": state(
                initial="concurrent_processes",
                on={"pause": transition("pause")},
                states={
                    "concurrent_processes": state(
                        type="parallel", states={"process_1": process(1), "process_2": process(2)}
                    ),
                    "resume": state(type="history", history="deep", target="concurrent_processes"),
                },
            ),
            "pause": state(
                on={"continue": transition("active.resume"), "stop": transition("stop")}
            ),
            "stop": state(type="final"),
        },
    }
)


def processes(first, second):
    return {"active": {"concurrent_processes": {"process_1": first, "process_2": second}}}


def parallel_pair(n):
    return state(
        initial=f"initial{n}",
        states={
            f"initial{n}": state(on={"nextA": transition(f"a{n}")}),
            f"a{n}": state(on={"nextB": transition(f"b{n}")}),
            f"b{n}": state(on={"reset1": transition("initial1" if n == 1 else "c2")}),
            f"c{n}": state(),
        },
    )


def region(n):
    second_event = "next" if n % 2 else "click"
    return state(
        initial=f"i{n}",
        states={
            f"i{n}": state(on={"next": transition(f"j{n}")}),
            f"j{n}": state(on={second_event: transition(f"k{n}")}),
            f"k{n}": state(),
        },
    )


def nested(*keys):
    return {"s1": {"p1": {"r1": keys[0], "r2": keys[1]}, "p2": {"r3": keys[2], "r4": keys[3]}}}


def final_region(n):
    return state(
        initial=f"p{n}a",
        states={
            f"p{n}a": state(on={f"p{n}-final": transition(f"p{n}-final")}),
            f"p{n}-final": state(type="final"),
        },
    )


CASES = [
    Case(
        "elevator",
        "Select floors and return to ground",
        EXAMPLES + "elevator/elevator.yaml#L3-L52",
        "Movement settles one floor at a time. The direction states sit directly under movingElevator and the trace supplies the ten-second timer.",
        elevator,
        [
            ({"type": "floorSelected", "floor": 7}, parked, {"current": 7, "doors_open": True}),
            ({"type": "floorSelected", "floor": 4}, parked, {"current": 4}),
            (after("movingElevator.doorsOpen", 10000), parked, {"current": 0, "destination": 0}),
        ],
    ),
    Case(
        "elevator-buttons",
        "Emit a selection from four independent buttons",
        EXAMPLES + "elevator/elevator_buttons.yaml#L7-L23",
        "Each button emits floorSelected. Context records the payload instead of wiring a second interpreter.",
        buttons,
        [("button_3_pushed", panel, {"selected": 3}), ("button_0_pushed", panel, {"selected": 0})],
    ),
    Case(
        "forbidden-floor",
        "Detect an arrival at the seventh floor",
        EXAMPLES + "elevator/tester_elevator_7th_floor_never_reached.yaml#L3-L27",
        "Drive the property monitor with state entry and exit notifications. Passing floor seven does not fail until the elevator stops there.",
        floor_watch,
        [
            (depart, "moving"),
            *[(up, "moving", {"floor": i}) for i in range(1, 8)],
            (arrive, "fail"),
        ],
    ),
    Case(
        "return-deadline",
        "Detect a missed ground-floor deadline",
        EXAMPLES + "elevator/tester_elevator_moves_after_10s.yaml#L3-L34",
        "One region estimates the floor while the other checks the twelve-second deadline. The trace supplies monitor events directly.",
        timeout_watch,
        [
            (depart, watch("moving")),
            (up, watch("moving"), {"floor": 1}),
            (arrive, watch("standing")),
            (after("active.check timeout.standing", 12000), watch("timeout")),
        ],
    ),
    Case(
        "microwave",
        "Load, program and interrupt a cooking cycle",
        EXAMPLES + "microwave/microwave.yaml#L19-L110",
        "Retain the door, item and timer logic. Omit the power controls, display, lamp and turntable.",
        microwave,
        [
            ("door_opened", {"door opened": "opened without item"}),
            ("item_placed", {"door opened": "opened with item"}),
            ("door_closed", loaded({"program mode": "not ready"})),
            ("cooking_start", loaded({"program mode": "not ready"})),
            ("timer_inc", loaded({"program mode": "ready"}), {"timer": 1}),
            ("timer_dec", loaded({"program mode": "not ready"}), {"timer": 0}),
            ("timer_inc", loaded({"program mode": "ready"}), {"timer": 1}),
            ("cooking_start", loaded("cooking mode")),
            ("door_opened", {"door opened": "opened with item"}),
            ("item_removed", {"door opened": "opened without item"}),
        ],
    ),
    Case(
        "heating-start",
        "Reject heating with an open door",
        EXAMPLES + "microwave/heating_on_property.yaml#L5-L21",
        "Use the observed event names directly in place of Sismic event envelopes. This trace intentionally violates the property.",
        heating_start,
        [
            ("door_opened", "door is opened"),
            ("door_closed", "door is closed"),
            ("door_opened", "door is opened"),
            ("heating_on", "failure"),
        ],
    ),
    Case(
        "heating-stop",
        "Check the response deadline after opening the door",
        EXAMPLES + "microwave/heating_off_property.yaml#L8-L32",
        "The monitor allows heating_off until the next timer_tick. Replay a timely shutdown and then a late one.",
        heating_stop,
        [
            ("heating_on", "heating is on"),
            ("door_opened", "heating is on while door is opened"),
            ("heating_off", "heating is off"),
            ("heating_on", "heating is on"),
            ("door_opened", "heating is on while door is opened"),
            ("timer_tick", "failure"),
        ],
    ),
    Case(
        "stopwatch",
        "Keep counting during a lap display",
        EXAMPLES + "stopwatch/stopwatch.yaml#L14-L49",
        "The timer and display operate in parallel. Replay one-second deliveries and omit the periodic GUI refresh.",
        stopwatch,
        [
            ("start", running),
            ("split", split),
            (after("timer.running", 1000), split, {"elapsed_time": 1}),
            ("split", running),
            ("stop", {"timer": "stopped", "display": "actual time"}),
            ("reset", {"timer": "stopped", "display": "actual time"}, {"elapsed_time": 0}),
        ],
    ),
    Case(
        "writer",
        "Toggle nested formatting regions together",
        EXAMPLES + "writer_options.yaml#L3-L56",
        "The listener appends typed characters. On leave, XState closes italic first and Sismic closes bold first.",
        writer,
        [
            ("toggle", styled, {"output": "[b][i]"}),
            ({"type": "keyPress", "key": "X"}, styled),
            ("leave", "finished", {"output": "[b][i]X[/i][/b]"}),
        ],
    ),
    Case(
        "transient-hop",
        "Skip an eventless intermediate state",
        FIXTURES + "simple.yaml#L5-L24",
        "Follow the loop through s2 and then finish. Only stable snapshots appear in the trace.",
        Machine(
            {
                "initial": "s1",
                "states": {
                    "s1": state(on={"goto s2": transition("s2")}),
                    "s2": state(always=transition("s3")),
                    "s3": state(
                        on={
                            "goto s1": transition("s1"),
                            "goto s2": transition("s2"),
                            "goto final": transition("final"),
                        }
                    ),
                    "final": state(type="final"),
                },
            }
        ),
        [("goto s2", "s3"), ("goto s1", "s1"), ("goto s2", "s3"), ("goto final", "final")],
    ),
    Case(
        "composite",
        "Handle clicks at different depths",
        FIXTURES + "composite.yaml#L5-L30",
        "A nested final state leaves its parent available for click and close.",
        Machine(
            {
                "initial": "s1",
                "states": {
                    "s1": state(
                        initial="s1a",
                        on={"close": transition("s2")},
                        states={
                            "s1a": state(on={"click": transition("s1b")}),
                            "s1b": state(
                                initial="s1b1",
                                on={"click": transition("s1a")},
                                states={
                                    "s1b1": state(on={"validate": transition("s1b2")}),
                                    "s1b2": state(type="final"),
                                },
                            ),
                        },
                    ),
                    "s2": state(type="final"),
                },
            }
        ),
        [
            ("click", {"s1": {"s1b": "s1b1"}}),
            ("validate", {"s1": {"s1b": "s1b2"}}),
            ("click", {"s1": "s1a"}),
            ("close", "s2"),
        ],
    ),
    Case(
        "shallow-history",
        "Resume a paused three-state loop",
        FIXTURES + "history.yaml#L9-L40",
        "Use an explicit history fallback for the first visit.",
        Machine(
            {
                "initial": "loop",
                "states": {
                    "loop": state(
                        initial="resume",
                        on={"pause": transition("pause")},
                        states={
                            "resume": state(type="history", target="s1"),
                            "s1": state(on={"next": transition("s2")}),
                            "s2": state(on={"next": transition("s3")}),
                            "s3": state(on={"next": transition("s1")}),
                        },
                    ),
                    "pause": state(
                        on={"continue": transition("loop.resume"), "stop": transition("stop")}
                    ),
                    "stop": state(type="final"),
                },
            }
        ),
        [
            ("next", {"loop": "s2"}),
            ("pause", "pause"),
            ("continue", {"loop": "s2"}),
            ("next", {"loop": "s3"}),
            ("next", {"loop": "s1"}),
        ],
    ),
    Case(
        "deep-history",
        "Restore two interrupted parallel processes",
        FIXTURES + "deep_history.yaml#L9-L59",
        "A regional error pauses both processes. Deep history restores their individual progress.",
        deep,
        [
            ("next1", processes("s12", "s21")),
            ("error1", "pause"),
            ("continue", processes("s12", "s21")),
            ("next2", processes("s12", "s22")),
            ("pause", "pause"),
            ("stop", "stop"),
        ],
    ),
    Case(
        "parallel-reset",
        "Reset one region and advance the other",
        FIXTURES + "parallel.yaml#L7-L56",
        "Port the nextA, nextB and reset1 path. Omit the intentionally conflicting transitions.",
        Machine(
            {
                "initial": "s1",
                "states": {
                    "s1": state(
                        type="parallel", states={"p1": parallel_pair(1), "p2": parallel_pair(2)}
                    )
                },
            }
        ),
        [
            ("nextA", {"s1": {"p1": "a1", "p2": "a2"}}),
            ("nextB", {"s1": {"p1": "b1", "p2": "b2"}}),
            ("reset1", {"s1": {"p1": "initial1", "p2": "c2"}}),
        ],
    ),
    Case(
        "nested-parallel",
        "Advance four nested regions on different events",
        FIXTURES + "nested_parallel.yaml#L6-L90",
        "Follow each region through its first two transitions. Omit later loops and resets.",
        Machine(
            {
                "initial": "s1",
                "states": {
                    "s1": state(
                        type="parallel",
                        states={
                            "p1": state(type="parallel", states={"r1": region(1), "r2": region(2)}),
                            "p2": state(type="parallel", states={"r3": region(3), "r4": region(4)}),
                        },
                    )
                },
            }
        ),
        [
            ("next", nested("j1", "j2", "j3", "j4")),
            ("next", nested("k1", "j2", "k3", "j4")),
            ("click", nested("k1", "k2", "k3", "k4")),
        ],
    ),
    Case(
        "parallel-final",
        "Finish parallel regions independently",
        FIXTURES + "final.yaml#L6-L44",
        "Focus on the parallel branch. Both leaves can finish while the enclosing compound machine remains active.",
        Machine(
            {
                "initial": "a",
                "states": {
                    "a": state(on={"parallel": transition("parallel")}),
                    "parallel": state(
                        type="parallel", states={"p1": final_region(1), "p2": final_region(2)}
                    ),
                },
            }
        ),
        [
            ("parallel", {"parallel": {"p1": "p1a", "p2": "p2a"}}),
            ("p1-final", {"parallel": {"p1": "p1-final", "p2": "p2a"}}),
            ("p2-final", {"parallel": {"p1": "p1-final", "p2": "p2-final"}}),
        ],
    ),
    Case(
        "timer-chain",
        "Advance through consecutive deadlines",
        FIXTURES + "timer.yaml#L5-L24",
        "Replay timer deliveries in milliseconds. In s3 there is no intervening activity, so an entry delay models the idle guard.",
        Machine(
            {
                "initial": "s1",
                "states": {
                    "s1": state(after={3000: transition("s2")}),
                    "s2": state(after={2000: transition("s3")}),
                    "s3": state(after={2000: transition("s4")}),
                    "s4": state(type="final"),
                },
            }
        ),
        [(after("s1", 3000), "s2"), (after("s2", 2000), "s3"), (after("s3", 2000), "s4")],
    ),
]
