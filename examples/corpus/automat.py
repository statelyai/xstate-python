"""Automat tutorial machines and behavioral tests translated to XState."""

from xstate import Machine, state, transition

from .case import Case

ROOT = "https://github.com/glyph/automat/blob/dfcb74cad3622113fb6a89d75ce823ecf5ecbd88/"
TYPED = ROOT + "src/automat/_test/test_type_based.py"
METHODS = ROOT + "src/automat/_test/test_methodical.py"


def example(name, lines):
    return ROOT + f"docs/examples/{name}.py#L{lines}"


def select_food(scope, enq):
    door = scope.event["door"]
    price = {1: 5, 2: 3, 3: 200}[door]
    if price > scope.context["balance"]:
        return transition(context={"declined": True})
    enq.raise_event({"type": "_dispenseFood", "door": door})
    return transition(context={"balance": scope.context["balance"] - price, "declined": False})


def supply(scope, enq):
    loaded = scope.context["loaded"] + [scope.event["type"]]
    if set(loaded) == {"put_in_beans", "put_in_water", "put_in_carafe"}:
        enq.raise_event("_ready")
    return transition(context={"loaded": loaded})


def remember_remote(scope, enq):
    return transition(context={"remote": scope.event["remoteID"]})


def feedback(scope, enq):
    enq.raise_event("behavior2")
    return transition(context={"log": ["start 1", "end 1"]})


def startup(scope, enq):
    enq.raise_event("later")
    return transition("second", context={"order": ["startup", "startup done"]})


CASES = [
    Case(
        "food-slot",
        "Restock a vending slot",
        example("automat_example", "34-L119"),
        "Expose the constructor’s start event explicitly. Track the lock and empty light in context.",
        Machine(
            {
                "initial": "initial",
                "states": {
                    "initial": state(
                        on={"start": transition("empty", context={"locked": True, "light": True})}
                    ),
                    "empty": state(on={"food": transition("ready", context={"light": False})}),
                    "ready": state(on={"coin": transition("serving", context={"locked": False})}),
                    "serving": state(
                        on={
                            "closeDoor": transition(
                                "empty", context={"locked": True, "light": True}
                            )
                        }
                    ),
                },
            }
        ),
        [
            ("start", "empty"),
            ("food", "ready", {"light": False}),
            ("coin", "serving", {"locked": False}),
            ("closeDoor", "empty", {"locked": True, "light": True}),
        ],
    ),
    Case(
        "payment",
        "Retry a card purchase",
        example("automat_card", "69-L116"),
        "Use the example account balance and menu. A successful deduction raises a dispense event.",
        Machine(
            {
                "initial": "idle",
                "context": {"balance": 100},
                "states": {
                    "idle": state(
                        on={
                            "swipeCard": lambda s, enq: transition(
                                "choosing", input=s.event["account"]
                            )
                        }
                    ),
                    "choosing": state(
                        on={
                            "selectFood": select_food,
                            "_dispenseFood": lambda s, enq: transition(
                                "idle", context={"door": s.event["door"], "charged": s.input}
                            ),
                        }
                    ),
                },
            }
        ),
        [
            ({"type": "swipeCard", "account": "alice"}, "choosing"),
            ({"type": "selectFood", "door": 3}, "choosing", {"declined": True}),
            (
                {"type": "selectFood", "door": 1},
                "idle",
                {"balance": 95, "door": 1, "charged": "alice"},
            ),
        ],
    ),
    Case(
        "brewer",
        "Remember coffee beans",
        example("io_coffee_example", "24-L48"),
        "Expose the beans used for the last cup in context in place of a return string.",
        Machine(
            {
                "initial": "dont_have_beans",
                "states": {
                    "dont_have_beans": state(
                        on={
                            "put_in_beans": lambda s, enq: transition(
                                "have_beans", input=s.event["beans"]
                            )
                        }
                    ),
                    "have_beans": state(
                        on={
                            "brew_button": lambda s, enq: transition(
                                "dont_have_beans", context={"cup": s.input}
                            )
                        }
                    ),
                },
            }
        ),
        [
            ({"type": "put_in_beans", "beans": "Arabica"}, "have_beans"),
            ("brew_button", "dont_have_beans", {"cup": "Arabica"}),
        ],
    ),
    Case(
        "ready-check",
        "Wait for all brewing supplies",
        example("coffee_expanded", "117-L174"),
        "Model supply presence and brew light. The trace uses one empty carafe and one brewing cycle.",
        Machine(
            {
                "initial": "not_ready",
                "context": {"loaded": []},
                "states": {
                    "not_ready": state(
                        on={
                            "put_in_beans": supply,
                            "put_in_water": supply,
                            "put_in_carafe": supply,
                            "_ready": transition("ready"),
                        }
                    ),
                    "ready": state(
                        on={"brew_button": transition("brewing", context={"light": True})}
                    ),
                    "brewing": state(
                        on={
                            "wait_a_while": transition(
                                "not_ready", context={"light": False, "loaded": []}
                            )
                        }
                    ),
                },
            }
        ),
        [
            ("put_in_beans", "not_ready"),
            ("put_in_water", "not_ready"),
            ("put_in_carafe", "ready"),
            ("brew_button", "brewing", {"light": True}),
            ("wait_a_while", "not_ready", {"light": False}),
        ],
    ),
    Case(
        "garage",
        "Stop the garage motor at each sensor",
        example("garage_door", "67-L95"),
        "Record motor commands. A sensor event stops each direction of travel.",
        Machine(
            {
                "initial": "closed",
                "states": {
                    "closed": state(
                        on={"pushButton": transition("opening", context={"motor": "up"})}
                    ),
                    "opening": state(
                        on={"openSensor": transition("opened", context={"motor": "stop"})}
                    ),
                    "opened": state(
                        on={"pushButton": transition("closing", context={"motor": "down"})}
                    ),
                    "closing": state(
                        on={"closeSensor": transition("closed", context={"motor": "stop"})}
                    ),
                },
            }
        ),
        [
            ("pushButton", "opening", {"motor": "up"}),
            ("openSensor", "opened", {"motor": "stop"}),
            ("pushButton", "closing", {"motor": "down"}),
            ("closeSensor", "closed", {"motor": "stop"}),
        ],
    ),
    Case(
        "remote",
        "Ignore a second remote while opening",
        example("garage_door_security", "75-L122"),
        "Track the accepted remote ID. The unsupported press is unhandled in Python XState, while Automat raises NoTransition.",
        Machine(
            {
                "initial": "closed",
                "states": {
                    "closed": state(on={"pushButton": transition("opening")}),
                    "opening": state(
                        entry=remember_remote, on={"openSensor": transition("opened")}
                    ),
                    "opened": state(
                        on={"pushButton": transition("closing", context={"beep": True})}
                    ),
                    "closing": state(
                        entry=remember_remote, on={"closeSensor": transition("closed")}
                    ),
                },
            }
        ),
        [
            ({"type": "pushButton", "remoteID": "alice"}, "opening"),
            ({"type": "pushButton", "remoteID": "bob"}, "opening", {"remote": "alice"}),
            ("openSensor", "opened"),
            (
                {"type": "pushButton", "remoteID": "carol"},
                "closing",
                {"remote": "carol", "beep": True},
            ),
            ("closeSensor", "closed"),
        ],
    ),
    Case(
        "switch",
        "Read the power state",
        example("lightswitch", "9-L49"),
        "The query loops in place. Its return value becomes the last reading.",
        Machine(
            {
                "initial": "off",
                "states": {
                    "off": state(
                        on={
                            "flip": transition("on"),
                            "query_power": transition(context={"reading": False}),
                        }
                    ),
                    "on": state(
                        on={
                            "flip": transition("off"),
                            "query_power": transition(context={"reading": True}),
                        }
                    ),
                },
            }
        ),
        [
            ("query_power", "off", {"reading": False}),
            ("flip", "on"),
            ("query_power", "on", {"reading": True}),
            ("flip", "off"),
        ],
    ),
    Case(
        "turnstile",
        "Refuse an unpaid turn",
        example("turnstile_typified", "25-L39"),
        "Record the denial and consume one fare on the next arm rotation.",
        Machine(
            {
                "initial": "Locked",
                "states": {
                    "Locked": state(
                        on={
                            "arm_turned": transition(context={"denied": True}),
                            "fare_paid": transition("Unlocked", context={"denied": False}),
                        }
                    ),
                    "Unlocked": state(on={"arm_turned": transition("Locked")}),
                },
            }
        ),
        [
            ("arm_turned", "Locked", {"denied": True}),
            ("fare_paid", "Unlocked"),
            ("arm_turned", "Locked", {"denied": False}),
        ],
    ),
    Case(
        "connector",
        "Send while disconnected",
        example("dont_get_state", "23-L41"),
        "The source starts disconnected and has no connect input. Capture the two output policies in context.",
        Machine(
            {
                "initial": "disconnected",
                "states": {
                    "disconnected": state(on={"sendMessage": transition(context={"sent": False})}),
                    "connector": state(on={"sendMessage": transition(context={"sent": True})}),
                },
            }
        ),
        [("sendMessage", "disconnected", {"sent": False})],
    ),
    Case(
        "serialize",
        "Serialize optional state data",
        example("serialize_machine", "23-L46"),
        "An explicit query records the core value and any state-local datum as a JSON pair.",
        Machine(
            {
                "initial": "start",
                "context": {"core": 4},
                "states": {
                    "start": state(on={"next": transition("nodata")}),
                    "nodata": state(
                        on={
                            "serialize": lambda s, enq: transition(
                                context={"pair": [s.context["core"], None]}
                            ),
                            "data": lambda s, enq: transition("data", input=s.event["datum"]),
                        }
                    ),
                    "data": state(
                        on={
                            "serialize": lambda s, enq: transition(
                                context={"pair": [s.context["core"], s.input]}
                            )
                        }
                    ),
                },
            }
        ),
        [
            ("next", "nodata"),
            ("serialize", "nodata", {"pair": [4, None]}),
            ({"type": "data", "datum": "hello"}, "data"),
            ("serialize", "data", {"pair": [4, "hello"]}),
        ],
    ),
    Case(
        "feedback",
        "Defer a nested behavior",
        example("feedback_debugging", "13-L30"),
        "A raised event appends its output after the first handler returns.",
        Machine(
            {
                "initial": "start",
                "states": {
                    "start": state(
                        on={
                            "behavior1": feedback,
                            "behavior2": lambda s, enq: transition(
                                context={"log": [*s.context["log"], "2"]}
                            ),
                        }
                    )
                },
            }
        ),
        [("behavior1", "start", {"log": ["start 1", "end 1", "2"]})],
    ),
    Case(
        "counter",
        "Reset the counter on each start",
        TYPED + "#L114-L138",
        "Store the count on entry and snapshot the return value on stop.",
        Machine(
            {
                "initial": "initial",
                "states": {
                    "initial": state(on={"start": transition("counting")}),
                    "counting": state(
                        entry={"context": {"count": 0}},
                        on={
                            "increment": lambda s, enq: transition(
                                context={"count": s.context["count"] + 1}
                            ),
                            "stop": lambda s, enq: transition(
                                "initial", context={"last": s.context["count"]}
                            ),
                        },
                    ),
                },
            }
        ),
        [
            ("start", "counting"),
            ("increment", "counting"),
            ("increment", "counting"),
            ("stop", "initial", {"last": 2}),
            ("start", "counting"),
            ("increment", "counting"),
            ("stop", "initial", {"last": 1}),
        ],
    ),
    Case(
        "data-factory",
        "Change the meaning of value",
        TYPED + "#L184-L221",
        "The first state doubles a number. The second grows a list by three items per call and reports its length.",
        Machine(
            {
                "initial": "initial",
                "states": {
                    "initial": state(on={"change": transition("counting", context={"value": 1})}),
                    "counting": state(
                        on={
                            "value": lambda s, enq: transition(
                                context={"value": s.context["value"] * 2}
                            ),
                            "change": transition("appending", context={"items": []}),
                        }
                    ),
                    "appending": state(
                        on={
                            "value": lambda s, enq: transition(
                                context={
                                    "items": s.context["items"] + list("abc"),
                                    "value": len(s.context["items"]) + 3,
                                }
                            )
                        }
                    ),
                },
            }
        ),
        [
            ("change", "counting"),
            ("value", "counting", {"value": 2}),
            ("value", "counting", {"value": 4}),
            ("change", "appending"),
            ("value", "appending", {"value": 3}),
            ("value", "appending", {"value": 6}),
        ],
    ),
    Case(
        "reentrancy",
        "Queue work for the destination state",
        TYPED + "#L267-L308",
        "The later event runs in the second state after startup completes.",
        Machine(
            {
                "initial": "initial",
                "states": {
                    "initial": state(on={"start": startup}),
                    "second": state(
                        on={
                            "later": lambda s, enq: transition(
                                context={"order": [*s.context["order"], "later"]}
                            )
                        }
                    ),
                },
            }
        ),
        [("start", "second", {"order": ["startup", "startup done", "later"]})],
    ),
    Case(
        "alternate",
        "Resume with an alternate initial state",
        TYPED + "#L392-L436",
        "Start in three with a supplied value of four, as in the alternate constructor test.",
        Machine(
            {
                "initial": {"target": "three", "input": 4},
                "states": {
                    "one": state(
                        on={"change": transition("two"), "value": transition(context={"result": 1})}
                    ),
                    "two": state(
                        on={
                            "change": transition("three", input=0),
                            "value": transition(context={"result": 2}),
                        }
                    ),
                    "three": state(
                        on={
                            "value": lambda s, enq: transition(
                                context={"result": 3 + (s.input or 0)}
                            )
                        }
                    ),
                },
            }
        ),
        [("value", "three", {"result": 7})],
    ),
    Case(
        "independent",
        "Two machines on one instance",
        METHODS + "#L119-L159",
        "Parallel regions stand in for two MethodicalMachine descriptors with separate outputs.",
        Machine(
            {
                "type": "parallel",
                "states": {
                    "initialA": state(on={"inputA": transition(context={"a": "A"})}),
                    "initialB": state(on={"inputB": transition(context={"b": "B"})}),
                },
            }
        ),
        [
            ("inputA", {"initialA": {}, "initialB": {}}, {"a": "A"}),
            ("inputB", {"initialA": {}, "initialB": {}}, {"a": "A", "b": "B"}),
        ],
    ),
]
