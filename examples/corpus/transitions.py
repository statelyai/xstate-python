"""Ports of the pytransitions examples, with generated triggers written explicitly."""

from xstate import Machine, state, transition

from .case import Case

REPO = "https://github.com/pytransitions/transitions/blob/bd42b38f3627e6bca7274fb4d9af2e105f75da7c"
README = f"{REPO}/README.md"
PLAYGROUND = f"{REPO}/examples/Playground.ipynb"
FAQ = f"{REPO}/examples/Frequently%20asked%20questions.ipynb"
GUI = "https://github.com/pytransitions/transitions-gui/blob/8cbb247d30ae0e8858eaaa3a91cb149922912860/examples"
FINAL = state(type="final")


def rescue(scope, enq):
    return transition("sweaty", context={"kittens_rescued": scope.context["kittens_rescued"] + 1})


def clean_up(scope, enq):
    return transition("asleep" if scope.event["exhausted"] else "hanging out")


def intervene(scope, enq):
    if scope.event["offender_speed"] > scope.context["speed"]:
        return transition("offender_gone")
    return transition("offender_caught")


def try_melt(scope, enq):
    return transition(
        "liquid" if scope.event["hot"] else None,
        context={"attempts": scope.context["attempts"] + 1},
    )


def change_shape(scope, enq):
    return {"context": {"changes": scope.context["changes"] + 1}}


def collect():
    counter = state(
        initial="1",
        states={
            "1": state(on={"increase": transition("2")}),
            "2": state(on={"increase": transition("3"), "decrease": transition("1")}),
            "3": state(on={"decrease": transition("2"), "done": transition("done")}),
            "done": FINAL,
        },
        on={"reset": transition(".1")},
        on_done=transition("waiting"),
    )
    return Machine(
        {
            "initial": "waiting",
            "on": {"collect": transition(".collecting"), "wait": transition(".waiting")},
            "states": {
                "waiting": {},
                "collecting": state(on={"count": transition("counting")}),
                "counting": counter,
            },
        }
    )


def join_group(scope, enq):
    return {"context": {"entourage": scope.context["entourage"] + 1}}


def finish_step(scope, enq):
    return transition("start", context={"moves_done": scope.context["moves_done"] + 1})


def shuffle(scope, enq):
    return transition({1: "B", 2: "C", 3: "D"}[scope.event["value"]])


def provision():
    boot: dict = {"ready": transition("os_ready"), "boot": transition("booting")}
    checks: dict = {"run_checks": transition("testing"), "provision": transition("provisioning")}
    return Machine(
        {
            "initial": "new",
            "on": {"fail": transition(".failed")},
            "states": {
                "new": state(on={"approve": transition("approved")}),
                "approved": state(
                    on={"add_to_iv": transition("in_iv"), "finish": transition("finished")}
                ),
                "in_iv": state(
                    on={"create": transition("initializing"), "init": transition("initializing")}
                ),
                "initializing": state(on=boot),
                "booting": state(on=boot),
                "os_ready": state(on=checks),
                "provisioning": state(on={"provisioning_done": transition("os_ready")}),
                "testing": state(on={"approve": transition("approved")}),
                "failed": state(
                    tags=["error", "urgent"],
                    on={
                        **checks,
                        "add_to_iv": transition("in_iv"),
                        "create": transition("initializing"),
                    },
                ),
                "finished": {},
            },
        }
    )


def labels(first, second, third):
    return state(
        initial=first,
        states={
            first: state(on={"inc": transition(second)}),
            second: state(on={"inc": transition(third)}),
            third: {},
        },
    )


CASES = [
    Case(
        "rescue-journal",
        "Rescue journal",
        f"{README}#L72-L132",
        "A distress call interrupts the daily routine. The cleanup event supplies the exhaustion decision that the original chooses randomly.",
        Machine(
            {
                "initial": "asleep",
                "context": {"kittens_rescued": 0},
                "on": {
                    "distress_call": transition(".saving the world"),
                    "nap": transition(".asleep"),
                },
                "states": {
                    "asleep": state(on={"wake_up": transition("hanging out")}),
                    "hanging out": state(on={"work_out": transition("hungry")}),
                    "hungry": state(on={"eat": transition("hanging out")}),
                    "saving the world": state(on={"complete_mission": rescue}),
                    "sweaty": state(on={"clean_up": clean_up}),
                },
            }
        ),
        [
            ("wake_up", "hanging out"),
            ("work_out", "hungry"),
            ("distress_call", "saving the world"),
            ("complete_mission", "sweaty", {"kittens_rescued": 1}),
            ({"type": "clean_up", "exhausted": True}, "asleep"),
        ],
    ),
    Case(
        "phase-changes",
        "Phase changes",
        f"{README}#L246-L270",
        "Melt, evaporate and ionize the same sample. Sublimation provides a direct path from solid to gas.",
        Machine(
            {
                "initial": "solid",
                "states": {
                    "solid": state(
                        on={"melt": transition("liquid"), "sublimate": transition("gas")}
                    ),
                    "liquid": state(on={"evaporate": transition("gas")}),
                    "gas": state(on={"ionize": transition("plasma")}),
                    "plasma": {},
                },
            }
        ),
        [("melt", "liquid"), ("evaporate", "gas"), ("ionize", "plasma")],
    ),
    Case(
        "rescue-outcome",
        "Alternative final states",
        f"{README}#L380-L413",
        "Compare two speeds to select the final state. The trace checks the result instead of printing the final callback.",
        Machine(
            {
                "initial": "idling",
                "context": {"speed": 10},
                "states": {
                    "idling": state(on={"called": transition("rescuing_kitten")}),
                    "rescuing_kitten": state(on={"intervene": intervene}),
                    "offender_gone": FINAL,
                    "offender_caught": FINAL,
                },
            }
        ),
        [
            ("called", "rescuing_kitten"),
            ({"type": "intervene", "offender_speed": 15}, "offender_gone"),
        ],
    ),
    Case(
        "enum-light",
        "Traffic signal fault",
        f"{README}#L459-L478",
        "Enum names identify the states. The root handles a fault from any color.",
        Machine(
            {
                "initial": "RED",
                "on": {"error": transition(".ERROR")},
                "states": {
                    "RED": state(on={"proceed": transition("YELLOW")}),
                    "YELLOW": state(on={"proceed": transition("GREEN")}),
                    "GREEN": {},
                    "ERROR": {},
                },
            }
        ),
        [("proceed", "YELLOW"), ("proceed", "GREEN"), ("error", "ERROR")],
    ),
    Case(
        "multi-source",
        "First matching destination",
        f"{README}#L607-L624",
        "Three phases share one destination. The first matching plasma branch wins, so the unreachable gas branch is omitted.",
        Machine(
            {
                "initial": "solid",
                "on": {"to_liquid": transition(".liquid")},
                "states": {
                    **{
                        phase: state(on={"transmogrify": transition("plasma")})
                        for phase in ("solid", "liquid", "gas")
                    },
                    "plasma": state(on={"transmogrify": transition("solid")}),
                },
            }
        ),
        [("to_liquid", "liquid"), ("transmogrify", "plasma"), ("transmogrify", "solid")],
    ),
    Case(
        "touch",
        "Reentry and internal changes",
        f"{README}#L626-L645",
        "Count changes of shape on both events. An entry counter distinguishes a reflexive touch from an internal update.",
        Machine(
            {
                "initial": "liquid",
                "context": {"entries": 0, "changes": 0},
                "states": {
                    name: state(
                        entry=lambda scope, enq: {
                            "context": {"entries": scope.context["entries"] + 1}
                        },
                        on={
                            "touch": {
                                "target": name,
                                "reenter": True,
                                "context": lambda scope: {"changes": scope.context["changes"] + 1},
                            },
                            **({"internal": change_shape} if name != "plasma" else {}),
                        },
                    )
                    for name in ("liquid", "gas", "plasma")
                },
                "on": {"to_gas": transition(".gas"), "to_plasma": transition(".plasma")},
            }
        ),
        [
            ("internal", "liquid", {"entries": 1, "changes": 1}),
            ("touch", "liquid", {"entries": 2, "changes": 2}),
            ("to_gas", "gas", {"entries": 3}),
            ("internal", "gas", {"entries": 3, "changes": 3}),
        ],
    ),
    Case(
        "queued-entry",
        "Queue a second transition on entry",
        f"{README}#L688-L739",
        "Entering B queues a move to C. Record both entries in context to check their order in one settled step.",
        Machine(
            {
                "initial": "A",
                "context": {"visited": []},
                "states": {
                    "A": state(on={"advance": transition("B")}),
                    "B": state(
                        entry={
                            "context": {"visited": ["B"]},
                            "actions": [{"type": "@xstate.raise", "event": {"type": "to_C"}}],
                        },
                        on={"to_C": transition("C")},
                    ),
                    "C": state(
                        entry=lambda scope, enq: {
                            "context": {"visited": [*scope.context["visited"], "C"]}
                        }
                    ),
                },
            }
        ),
        [("advance", "C", {"visited": ["B", "C"]})],
    ),
    Case(
        "melt-attempts",
        "Count unsuccessful heating attempts",
        f"{README}#L842-L869",
        "Replace the random preparation callback with hot flags. A targetless transition preserves each unsuccessful attempt in context.",
        Machine(
            {
                "initial": "solid",
                "context": {"attempts": 0},
                "states": {"solid": state(on={"melt": try_melt}), "liquid": {}},
            }
        ),
        [
            ({"type": "melt", "hot": False}, "solid", {"attempts": 1}),
            ({"type": "melt", "hot": False}, "solid", {"attempts": 2}),
            ({"type": "melt", "hot": False}, "solid", {"attempts": 3}),
            ({"type": "melt", "hot": True}, "liquid", {"attempts": 4}),
        ],
    ),
    Case(
        "guarded-loop",
        "Guard the last edge of a cycle",
        f"{REPO}/tests/test_core.py#L1069-L1084",
        "The upstream ordered transition test changes a property at the end of the sequence. Supply the property on the event.",
        Machine(
            {
                "initial": "beginning",
                "states": {
                    "beginning": state(on={"next_state": transition("middle")}),
                    "middle": state(on={"next_state": transition("end")}),
                    "end": state(
                        on={
                            "next_state": lambda scope, enq: (
                                transition("beginning") if scope.event.get("blocker") else None
                            )
                        }
                    ),
                },
            }
        ),
        [
            ("next_state", "middle"),
            ("next_state", "end"),
            ("next_state", "end"),
            ({"type": "next_state", "blocker": True}, "beginning"),
        ],
    ),
    Case(
        "coffee-walk",
        "Caffeinated walking",
        f"{README}#L1417-L1462",
        "Use the version with an explicit initial child. A stop while running has no handler, and relax exits the entire compound state.",
        Machine(
            {
                "initial": "standing",
                "on": {"drink": transition(".caffeinated")},
                "states": {
                    "standing": state(on={"walk": transition("walking")}),
                    "walking": state(on={"stop": transition("standing")}),
                    "caffeinated": state(
                        initial="dithering",
                        states={
                            "dithering": state(on={"walk": transition("running")}),
                            "running": {},
                        },
                        on={"relax": transition("standing")},
                    ),
                },
            }
        ),
        [
            ("walk", "walking"),
            ("stop", "standing"),
            ("drink", {"caffeinated": "dithering"}),
            ("walk", {"caffeinated": "running"}),
            ("stop", {"caffeinated": "running"}),
            ("relax", "standing"),
        ],
    ),
    Case(
        "parallel-reset",
        "Exit two regions from one child",
        f"{README}#L1561-L1587",
        "One go event advances two regions. The reset in C_1_b exits C and its other active region.",
        Machine(
            {
                "initial": "A",
                "states": {
                    "A": state(on={"to_C": transition("C")}),
                    "B": state(id="B"),
                    "C": state(
                        type="parallel",
                        states={
                            "1": state(
                                initial="a",
                                states={
                                    "a": state(on={"go": transition("b")}),
                                    "b": state(on={"reset": transition("#B")}),
                                    "c": {},
                                },
                            ),
                            "2": state(
                                initial="z",
                                states={"x": {}, "y": {}, "z": state(on={"go": transition("x")})},
                            ),
                        },
                    ),
                },
            }
        ),
        [
            ("to_C", {"C": {"1": "a", "2": "z"}}),
            ("go", {"C": {"1": "b", "2": "x"}}),
            ("reset", "B"),
        ],
    ),
    Case(
        "final-callback",
        "Notify when the last region finishes",
        f"{README}#L1611-L1657",
        "X finishes on entry. The parent records completion after Y and Z finish, replacing the source print callback.",
        Machine(
            {
                "initial": "A",
                "context": {"complete": False},
                "states": {
                    "A": state(on={"to_B": transition("B")}),
                    "B": state(
                        type="parallel",
                        states={
                            "X": FINAL,
                            "Y": state(
                                initial="yI",
                                states={
                                    "yI": state(on={"final_Y": transition("yII")}),
                                    "yII": FINAL,
                                },
                            ),
                            "Z": state(
                                initial="zI",
                                states={
                                    "zI": state(on={"final_Z": transition("zII")}),
                                    "zII": FINAL,
                                },
                            ),
                        },
                        on_done=transition(context={"complete": True}),
                    ),
                },
            }
        ),
        [
            ("to_B", {"B": {"X": {}, "Y": "yI", "Z": "zI"}}),
            ("final_Y", {"B": {"X": {}, "Y": "yII", "Z": "zI"}}, {"complete": False}),
            ("final_Z", {"B": {"X": {}, "Y": "yII", "Z": "zII"}}, {"complete": True}),
        ],
    ),
    Case(
        "collector",
        "Return from an embedded counter",
        f"{README}#L1669-L1717",
        "The remapped done edge returns to waiting. A compound state handles the nested counter and its reset.",
        collect(),
        [
            ("collect", "collecting"),
            ("count", {"counting": "1"}),
            ("increase", {"counting": "2"}),
            ("decrease", {"counting": "1"}),
            ("increase", {"counting": "2"}),
            ("increase", {"counting": "3"}),
            ("done", "waiting"),
        ],
    ),
    Case(
        "entourage",
        "Restart a departure timer",
        f"{README}#L2126-L2156",
        "Each join reenters waiting and increases the group size. The trace supplies the timer event directly after the last join.",
        Machine(
            {
                "initial": "preparing",
                "context": {"entourage": 0},
                "states": {
                    "preparing": state(tags=["home", "busy"], on={"done": transition("waiting")}),
                    "waiting": state(
                        entry=join_group,
                        on={"join": transition("waiting", reenter=True), "go": transition("away")},
                        after={1000: transition("away")},
                    ),
                    "away": {},
                },
            }
        ),
        [
            ("done", "waiting", {"entourage": 1}),
            ("join", "waiting", {"entourage": 2}),
            ("join", "waiting", {"entourage": 3}),
            (
                {"type": "xstate.after", "stateId": "waiting", "delay": 1000},
                "away",
                {"entourage": 3},
            ),
        ],
    ),
    Case(
        "dancer",
        "Count completed dance sequences",
        f"{PLAYGROUND}#L128-L155",
        "Replay one dancer without sleeps. Preserve the notebook's spelling of each step and count only returns to start.",
        Machine(
            {
                "initial": "start",
                "context": {"moves_done": 0},
                "states": {
                    "start": state(on={"step": transition("left_food_left")}),
                    "left_food_left": state(on={"step": transition("left")}),
                    "left": state(on={"step": transition("right_food_right")}),
                    "right_food_right": state(on={"step": finish_step}),
                },
            }
        ),
        [
            ("step", "left_food_left"),
            ("step", "left"),
            ("step", "right_food_right"),
            ("step", "start", {"moves_done": 1}),
        ],
    ),
    Case(
        "shuffle",
        "Select a dynamic destination",
        f"{FAQ}#L450-L492",
        "The source subclasses Transition to choose the destination. A Python handler can select it from the supplied integer.",
        Machine(
            {
                "initial": "A",
                "states": {"A": state(on={"shuffle": shuffle}), "B": {}, "C": {}, "D": {}},
            }
        ),
        [({"type": "shuffle", "value": 2}, "C")],
    ),
    Case(
        "boot-dependency",
        "Wait for another machine to boot",
        f"{FAQ}#L727-L785",
        "Replay the second machine's inbox. A notification from the first sets ready and enables subsequent reboots.",
        Machine(
            {
                "initial": "off",
                "context": {"ready": False, "boots": 0},
                "on": {
                    "boot": lambda scope, enq: (
                        transition(".started", reenter=True) if scope.context["ready"] else None
                    )
                },
                "states": {
                    "off": state(
                        on={"Machine1Started": transition("started", context={"ready": True})}
                    ),
                    "started": state(
                        entry=lambda scope, enq: {"context": {"boots": scope.context["boots"] + 1}}
                    ),
                },
            }
        ),
        [
            ("boot", "off", {"ready": False}),
            ("Machine1Started", "started", {"ready": True, "boots": 1}),
            ("boot", "started", {"boots": 2}),
        ],
    ),
    Case(
        "provisioning",
        "Recover from failed provisioning",
        f"{PLAYGROUND}#L185-L223",
        "Use the notebook's constant successful approval check. Omit graph rendering, unreachable states and external callbacks.",
        provision(),
        [
            ("approve", "approved"),
            ("add_to_iv", "in_iv"),
            ("init", "initializing"),
            ("boot", "booting"),
            ("ready", "os_ready"),
            ("provision", "provisioning"),
            ("fail", "failed"),
            ("provision", "provisioning"),
            ("provisioning_done", "os_ready"),
            ("run_checks", "testing"),
            ("approve", "approved"),
            ("finish", "finished"),
        ],
    ),
    Case(
        "parallel-labels",
        "Parallel label sequences",
        f"{GUI}/parallel.py#L14-L36",
        "In the official GUI example, both children handle inc until they exhaust their sequences. The parent handles the next inc.",
        Machine(
            {
                "initial": "preparing",
                "states": {
                    "preparing": state(on={"inc": transition("style")}),
                    "style": state(
                        type="parallel",
                        states={
                            "numbers": labels("one", "two", "three"),
                            "greek": labels("alpha", "beta", "gamma"),
                        },
                        on={"inc": transition("preparing")},
                    ),
                },
            }
        ),
        [
            ("inc", {"style": {"numbers": "one", "greek": "alpha"}}),
            ("inc", {"style": {"numbers": "two", "greek": "beta"}}),
            ("inc", {"style": {"numbers": "three", "greek": "gamma"}}),
            ("inc", "preparing"),
        ],
    ),
    Case(
        "building-door",
        "Door lifecycle",
        f"{GUI}/multiple.py#L61-L79",
        "The official GUI example applies one machine to several buildings. This trace follows a single door through a complete cycle.",
        Machine(
            {
                "initial": "Locked",
                "states": {
                    "Locked": state(on={"unlock": transition("Unlocked")}),
                    "Unlocked": state(
                        on={"open": transition("Open"), "lock": transition("Locked")}
                    ),
                    "Open": state(on={"close": transition("Unlocked")}),
                },
            }
        ),
        [("unlock", "Unlocked"), ("open", "Open"), ("close", "Unlocked"), ("lock", "Locked")],
    ),
]
