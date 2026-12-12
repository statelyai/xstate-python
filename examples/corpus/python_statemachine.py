"""StateChart examples from fgmacedo/python-statemachine, expressed as XState machines."""

from xstate import Machine, state, transition

from .case import Case

REPO = (
    "https://github.com/fgmacedo/python-statemachine/blob/ec5d8173f740b37941818df13727db9d64ef498d"
)
EXAMPLES = f"{REPO}/tests/examples"
README = f"{REPO}/README.md"
FINAL = state(type="final")


def chain(first, *links):
    """Build a compound state that finishes at the last destination."""
    children = {}
    source = first
    for event, destination in links:
        children[source] = state(on={event: transition(destination)})
        source = destination
    children[source] = FINAL
    return state(initial=first, states=children)


def payment(scope, enq):
    paid = scope.context["paid"] + scope.event["amount"]
    return transition(
        "processing" if paid >= scope.context["total"] else None, context={"paid": paid}
    )


def add_item(scope, enq):
    return transition(context={"total": scope.context["total"] + scope.event["amount"]})


def guess(scope, enq):
    attempts = scope.context["guesses"]
    delta = scope.event["number"] - scope.context["answer"]
    if attempts >= 5:
        target = "lose"
    elif delta == 0:
        target = "won"
    else:
        target = "low" if delta < 0 else "high"
    return transition(target, context={"guesses": attempts + 1})


def idle(scope, enq):
    draw = scope.event["draw"]
    if draw < 70:
        return transition("shift_weight")
    return transition("adjust_hair" if draw < 90 else "bang_shield")


def sensor(hot=None, cool=None, threshold=20):
    def updated(scope, enq):
        temp = scope.event["temperature"]
        if temp > 25:
            return transition(hot)
        return transition(cool if temp < threshold else None)

    return state(on={"sensor_updated": updated})


def threshold(level, target):
    return lambda scope, enq: transition(target) if scope.context["ring_power"] >= level else None


def signup(scope, enq):
    if not scope.event["token"]:
        return {"reject": [{"type": "token.required"}]}
    return transition("signup_complete", context={"verified": True})


def fellowship(frodo, sam):
    return {"quest": {"frodo_path": frodo, "sam_path": sam}}


def war(frodo, aragorn, gandalf):
    return {"war": {"frodos_quest": frodo, "aragorns_path": aragorn, "gandalfs_defense": gandalf}}


def in_state(name):
    return {"type": "@xstate.stateIn", "params": {"stateId": "#" + name}}


def beacons():
    route = [
        "minas_tirith",
        "amon_din",
        "eilenach",
        "nardol",
        "erelas",
        "min_rimmon",
        "calenhad",
        "rohan_reached",
    ]
    keepers = {
        source: state(
            entry=lambda scope, enq: enq.raise_event("light_next"),
            on={"light_next": transition(target)},
        )
        for source, target in zip(route, route[1:])
    }
    keepers["rohan_reached"] = state(type="final", id="signal")
    return Machine(
        {
            "initial": "idle",
            "states": {
                "idle": state(on={"start": transition("quest")}),
                "quest": {
                    "type": "parallel",
                    "states": {
                        "beacons": state(initial=route[0], states=keepers),
                        "siege": state(
                            initial="holding",
                            states={
                                "holding": state(after={5000: transition("fallen")}),
                                "fallen": state(type="final", id="lost"),
                            },
                        ),
                    },
                    "always": [
                        transition("rohan_rides", guard=in_state("signal")),
                        transition("city_falls", guard=in_state("lost")),
                    ],
                },
                "rohan_rides": FINAL,
                "city_falls": FINAL,
            },
        }
    )


CASES = [
    Case(
        "coffee-order",
        "Coffee pickup",
        f"{REPO}/tests/machines/tutorial_coffee_order.py#L5-L13",
        "Prepare an order, mark it ready and record pickup. The tutorial uses class attributes for these steps.",
        Machine(
            chain("pending", ("start", "preparing"), ("finish", "ready"), ("pick_up", "picked_up"))
        ),
        [("start", "preparing"), ("finish", "ready"), ("pick_up", "picked_up")],
    ),
    Case(
        "traffic-light",
        "Traffic light with shared events",
        f"{EXAMPLES}/reusing_transitions_machine.py#L29-L52",
        "Each edge accepts its own event and the shared cycle event. The trace mixes both forms and omits logging.",
        Machine(
            {
                "initial": "green",
                "states": {
                    "green": state(
                        on={"slowdown": transition("yellow"), "cycle": transition("yellow")}
                    ),
                    "yellow": state(on={"stop": transition("red"), "cycle": transition("red")}),
                    "red": state(on={"go": transition("green"), "cycle": transition("green")}),
                },
            }
        ),
        [("slowdown", "yellow"), ("cycle", "red"), ("go", "green")],
    ),
    Case(
        "campaign",
        "Campaign production",
        f"{EXAMPLES}/enum_campaign_machine.py#L17-L34",
        "Use enum member names as state keys. Adding a job reenters the current production stage.",
        Machine(
            {
                "initial": "DRAFT",
                "states": {
                    "DRAFT": state(
                        on={
                            "add_job": transition("DRAFT", reenter=True),
                            "produce": transition("PRODUCING"),
                        }
                    ),
                    "PRODUCING": state(
                        on={
                            "add_job": transition("PRODUCING", reenter=True),
                            "deliver": transition("CLOSED"),
                        }
                    ),
                    "CLOSED": FINAL,
                },
            }
        ),
        [
            ("add_job", "DRAFT"),
            ("produce", "PRODUCING"),
            ("add_job", "PRODUCING"),
            ("deliver", "CLOSED"),
        ],
    ),
    Case(
        "air-conditioner",
        "Thermostat dead band",
        f"{EXAMPLES}/air_conditioner_machine.py#L24-L46",
        "Replay temperature samples instead of reading an async sensor. The standby cutoff differs from the cooling cutoff.",
        Machine(
            {
                "initial": "off",
                "states": {
                    "off": sensor(hot="cooling"),
                    "cooling": sensor(cool="standby"),
                    "standby": sensor(hot="cooling", cool="off", threshold=18),
                },
            }
        ),
        [
            ({"type": "sensor_updated", "temperature": t}, expected)
            for t, expected in [
                (25, "off"),
                (26, "cooling"),
                (20, "cooling"),
                (19, "standby"),
                (18, "standby"),
                (17, "off"),
            ]
        ],
    ),
    Case(
        "partial-payments",
        "Split payments",
        f"{EXAMPLES}/order_control_machine.py#L13-L49",
        "Accumulate the order total and payment sum in context. The source also stores every payment separately.",
        Machine(
            {
                "initial": "waiting_for_payment",
                "context": {"total": 0, "paid": 0},
                "states": {
                    "waiting_for_payment": state(
                        on={"add_to_order": add_item, "receive_payment": payment}
                    ),
                    "processing": state(on={"process_order": transition("shipping")}),
                    "shipping": state(on={"ship_order": transition("completed")}),
                    "completed": FINAL,
                },
            }
        ),
        [
            ({"type": "add_to_order", "amount": 7}, "waiting_for_payment", {"total": 7}),
            ({"type": "receive_payment", "amount": 3}, "waiting_for_payment", {"paid": 3}),
            ({"type": "receive_payment", "amount": 4}, "processing", {"paid": 7}),
            ("process_order", "shipping"),
            ("ship_order", "completed"),
        ],
    ),
    Case(
        "guess-number",
        "Number guessing",
        f"{EXAMPLES}/guess_the_number_machine.py#L17-L57",
        "Fix the answer at three for replay. Check the attempt limit before testing the next guess.",
        Machine(
            {
                "initial": "start",
                "context": {"guesses": 0, "answer": 3},
                "states": {
                    **{name: state(on={"guess": guess}) for name in ("start", "low", "high")},
                    "won": FINAL,
                    "lose": FINAL,
                },
            }
        ),
        [
            ({"type": "guess", "number": 1}, "low"),
            ({"type": "guess", "number": 5}, "high"),
            ({"type": "guess", "number": 3}, "won", {"guesses": 3}),
        ],
    ),
    Case(
        "user-status",
        "Account verification and rescission",
        f"{EXAMPLES}/user_machine.py#L66-L92",
        "Represent a missing token as a rejected event. The source raises an exception and binds status to a user model.",
        Machine(
            {
                "initial": "signup_incomplete",
                "context": {"verified": False},
                "states": {
                    "signup_incomplete": state(
                        on={"signup": signup, "reject": transition("signup_rejected")}
                    ),
                    "signup_complete": state(
                        on={
                            "enable": transition("operational_enabled"),
                            "reject": transition("signup_rejected"),
                        }
                    ),
                    "operational_enabled": state(
                        on={
                            "disable": transition("operational_disabled"),
                            "rescind": transition("operational_rescinded"),
                        }
                    ),
                    "operational_disabled": state(
                        on={"rescind": transition("operational_rescinded")}
                    ),
                    "signup_rejected": FINAL,
                    "operational_rescinded": FINAL,
                },
            }
        ),
        [
            ({"type": "signup", "token": ""}, "signup_incomplete", {"verified": False}),
            ({"type": "signup", "token": "demo"}, "signup_complete", {"verified": True}),
            ("enable", "operational_enabled"),
            ("disable", "operational_disabled"),
            ("rescind", "operational_rescinded"),
        ],
    ),
    Case(
        "weighted-idle",
        "Weighted idle animations",
        f"{EXAMPLES}/weighted_idle_machine.py#L19-L41",
        "Supply draws from zero to 99 as event data. This tests the three weight intervals independently of the random generator.",
        Machine(
            {
                "initial": "standing",
                "states": {
                    "standing": state(on={"idle": idle}),
                    **{
                        name: state(on={"finish": transition("standing")})
                        for name in ("shift_weight", "adjust_hair", "bang_shield")
                    },
                },
            }
        ),
        [
            ({"type": "idle", "draw": 69}, "shift_weight"),
            ("finish", "standing"),
            ({"type": "idle", "draw": 70}, "adjust_hair"),
            ("finish", "standing"),
            ({"type": "idle", "draw": 90}, "bang_shield"),
        ],
    ),
    Case(
        "score-review",
        "Score threshold",
        f"{README}#L109-L138",
        "Resolve the ordered approval and fallback branches in one function. A score below 70 follows the rejection path.",
        Machine(
            {
                "initial": "pending",
                "states": {
                    "pending": state(
                        on={
                            "review": lambda scope, enq: transition(
                                "approved" if scope.event.get("score", 0) >= 70 else "rejected"
                            )
                        }
                    ),
                    "approved": FINAL,
                    "rejected": FINAL,
                },
            }
        ),
        [({"type": "review", "score": 50}, "rejected")],
    ),
    Case(
        "document",
        "Document revisions",
        f"{README}#L155-L175",
        "Handle revisions in the editing substates and approval at their common parent.",
        Machine(
            {
                "initial": "editing",
                "states": {
                    "editing": state(
                        initial="draft",
                        states={
                            "draft": state(on={"submit": transition("review")}),
                            "review": state(on={"revise": transition("draft")}),
                        },
                        on={"approve": transition("published")},
                    ),
                    "published": FINAL,
                },
            }
        ),
        [
            ("submit", {"editing": "review"}),
            ("revise", {"editing": "draft"}),
            ("submit", {"editing": "review"}),
            ("approve", "published"),
        ],
    ),
    Case(
        "deployment",
        "Build and test join",
        f"{README}#L189-L212",
        "The build can finish first. Release starts only after both parallel regions finish.",
        Machine(
            {
                "initial": "deploy",
                "states": {
                    "deploy": state(
                        type="parallel",
                        states={
                            "build": chain("compiling", ("finish_build", "compiled")),
                            "tests": chain("running", ("finish_tests", "passed")),
                        },
                        on_done=transition("released"),
                    ),
                    "released": FINAL,
                },
            }
        ),
        [
            ("finish_build", {"deploy": {"build": "compiled", "tests": "running"}}),
            ("finish_tests", "released"),
        ],
    ),
    Case(
        "editor",
        "Restore the editor mode",
        f"{README}#L226-L244",
        "Leaving settings targets a shallow history node. A first visit defaults to source mode.",
        Machine(
            {
                "initial": "editor",
                "states": {
                    "editor": state(
                        initial="source",
                        states={
                            "source": state(on={"toggle": transition("visual")}),
                            "visual": state(on={"toggle": transition("source")}),
                            "h": state(type="history", target="source"),
                        },
                        on={"open_settings": transition("settings")},
                    ),
                    "settings": state(on={"back": transition("editor.h")}),
                },
            }
        ),
        [
            ("toggle", {"editor": "visual"}),
            ("open_settings", "settings"),
            ("back", {"editor": "visual"}),
        ],
    ),
    Case(
        "auto-counter",
        "Automatic completion at three",
        f"{README}#L260-L283",
        "Each internal increment updates context. The eventless transition sees the updated count in the same step.",
        Machine(
            {
                "initial": "counting",
                "context": {"count": 0},
                "states": {
                    "counting": state(
                        on={
                            "increment": lambda scope, enq: transition(
                                context={"count": scope.context["count"] + 1}
                            )
                        },
                        always=lambda scope, enq: (
                            transition("done") if scope.context["count"] >= 3 else None
                        ),
                    ),
                    "done": FINAL,
                },
            }
        ),
        [
            ("increment", "counting", {"count": 1}),
            ("increment", "counting", {"count": 2}),
            ("increment", "done", {"count": 3}),
        ],
    ),
    Case(
        "legal-review",
        "Legal and technical review",
        f"{EXAMPLES}/sqlite_persistent_model_machine.py#L204-L229",
        "Reject the whole document after one track approves. This port covers the decision and omits SQLite writes.",
        Machine(
            {
                "initial": "draft",
                "states": {
                    "draft": state(on={"submit": transition("review")}),
                    "review": state(
                        type="parallel",
                        states={
                            "legal_track": chain(
                                "legal_pending", ("approve_legal", "legal_approved")
                            ),
                            "tech_track": chain("tech_pending", ("approve_tech", "tech_approved")),
                        },
                        on={
                            "reject_legal": transition("rejected"),
                            "reject_tech": transition("rejected"),
                        },
                        on_done=transition("approved"),
                    ),
                    "approved": FINAL,
                    "rejected": FINAL,
                },
            }
        ),
        [
            ("submit", {"review": {"legal_track": "legal_pending", "tech_track": "tech_pending"}}),
            (
                "approve_legal",
                {"review": {"legal_track": "legal_approved", "tech_track": "tech_pending"}},
            ),
            ("reject_tech", "rejected"),
        ],
    ),
    Case(
        "compound-quest",
        "Compound quest",
        f"{EXAMPLES}/statechart_compound_machine.py#L18-L42",
        "Depart from a nested location. Completion of the second compound state advances the parent.",
        Machine(
            {
                "initial": "shire",
                "states": {
                    "shire": state(
                        initial="bag_end",
                        states={
                            "bag_end": state(on={"visit_pub": transition("green_dragon")}),
                            "green_dragon": {},
                        },
                        on={"depart_shire": transition("wilderness")},
                    ),
                    "wilderness": state(on={"arrive_rivendell": transition("rivendell")}),
                    "rivendell": {
                        **chain("council", ("begin_forging", "forging")),
                        "onDone": transition("destination"),
                    },
                    "destination": FINAL,
                },
            }
        ),
        [
            ("visit_pub", {"shire": "green_dragon"}),
            ("depart_shire", "wilderness"),
            ("arrive_rivendell", {"rivendell": "council"}),
            ("begin_forging", "destination"),
        ],
    ),
    Case(
        "ring-power",
        "Cascading threshold checks",
        f"{EXAMPLES}/statechart_eventless_machine.py#L31-L57",
        "Carry the new ring power on tick instead of mutating an instance attribute. A single tick can cross multiple thresholds.",
        Machine(
            {
                "initial": "resisting",
                "context": {"ring_power": 0},
                "on": {
                    "tick": lambda scope, enq: transition(
                        context={"ring_power": scope.event["power"]}
                    )
                },
                "states": {
                    "resisting": state(always=threshold(3, "tempted")),
                    "tempted": state(always=threshold(6, "corrupted")),
                    "corrupted": state(always=threshold(9, "lost")),
                    "lost": FINAL,
                },
            }
        ),
        [
            ({"type": "tick", "power": 2}, "resisting"),
            ({"type": "tick", "power": 7}, "corrupted"),
            ({"type": "tick", "power": 9}, "lost"),
        ],
    ),
    Case(
        "deep-history",
        "Restore a chamber inside a realm",
        f"{EXAMPLES}/statechart_history_machine.py#L87-L104",
        "Deep history restores the nested chamber. Fleeing from its parent reaches the bridge.",
        Machine(
            {
                "initial": "realm",
                "states": {
                    "realm": state(
                        initial="inner",
                        states={
                            "inner": state(
                                initial="entrance",
                                states={
                                    "entrance": state(on={"explore": transition("chamber")}),
                                    "chamber": {},
                                },
                                on={"flee": transition("bridge")},
                            ),
                            "h": state(type="history", history="deep", target="inner"),
                            "bridge": FINAL,
                        },
                        on={"escape": transition("outside")},
                    ),
                    "outside": state(on={"return_deep": transition("realm.h")}),
                },
            }
        ),
        [
            ("explore", {"realm": {"inner": "chamber"}}),
            ("escape", "outside"),
            ("return_deep", {"realm": {"inner": "chamber"}}),
            ("flee", {"realm": "bridge"}),
        ],
    ),
    Case(
        "fellowship",
        "Cross-region coordination",
        f"{EXAMPLES}/statechart_in_condition_machine.py#L18-L48",
        "Sam cannot follow Frodo to Mordor until Frodo arrives. A state membership guard reads the other active region.",
        Machine(
            {
                "initial": "quest",
                "states": {
                    "quest": state(
                        type="parallel",
                        states={
                            "frodo_path": chain(
                                "shire_f",
                                ("frodo_to_rivendell", "rivendell_f"),
                                ("frodo_to_mordor", "mordor_f"),
                            ),
                            "sam_path": state(
                                initial="shire_s",
                                states={
                                    "shire_s": state(
                                        on={"sam_to_rivendell": transition("rivendell_s")}
                                    ),
                                    "rivendell_s": state(
                                        on={
                                            "sam_to_mordor": transition(
                                                "mordor_s",
                                                guard=in_state("quest.frodo_path.mordor_f"),
                                            )
                                        }
                                    ),
                                    "mordor_s": state(
                                        on={"sam_to_mount_doom": transition("mount_doom_s")}
                                    ),
                                    "mount_doom_s": FINAL,
                                },
                            ),
                        },
                        on_done=transition("victory"),
                    ),
                    "victory": FINAL,
                },
            }
        ),
        [
            ("frodo_to_rivendell", fellowship("rivendell_f", "shire_s")),
            ("sam_to_rivendell", fellowship("rivendell_f", "rivendell_s")),
            ("sam_to_mordor", fellowship("rivendell_f", "rivendell_s")),
            ("frodo_to_mordor", fellowship("mordor_f", "rivendell_s")),
            ("sam_to_mordor", fellowship("mordor_f", "mordor_s")),
            ("sam_to_mount_doom", "victory"),
        ],
    ),
    Case(
        "three-fronts",
        "Three parallel fronts",
        f"{EXAMPLES}/statechart_parallel_machine.py#L17-L47",
        "Complete three regions independently. Two completed fronts leave the third front active.",
        Machine(
            {
                "initial": "war",
                "states": {
                    "war": state(
                        type="parallel",
                        states={
                            "frodos_quest": chain(
                                "shire", ("journey", "mordor"), ("destroy_ring", "mount_doom")
                            ),
                            "aragorns_path": chain("ranger", ("coronation", "king")),
                            "gandalfs_defense": chain("rohan", ("ride_to_gondor", "gondor")),
                        },
                        on_done=transition("peace"),
                    ),
                    "peace": FINAL,
                },
            }
        ),
        [
            ("coronation", war("shire", "king", "rohan")),
            ("journey", war("mordor", "king", "rohan")),
            ("ride_to_gondor", war("mordor", "king", "gondor")),
            ("destroy_ring", "peace"),
        ],
    ),
    Case(
        "beacons",
        "Beacon relay before the deadline",
        f"{EXAMPLES}/statechart_delayed_machine.py#L70-L132",
        "Seven raised events advance the beacons before the siege timer fires. This trace checks the winning state, without advancing wall time.",
        beacons(),
        [("start", "rohan_rides")],
    ),
]
