"""Model methods become events. The examples do not access a database."""

from xstate import Machine, state, transition

from .case import Case

ROOT = "https://github.com/viewflow/django-fsm/blob/2f790c1037665947a509eb461ef72a09e7b4b447/"
APP = ROOT + "tests/testapp/"


def test_source(name, lines):
    return APP + f"tests/test_{name}.py#L{lines}"


def workflow(initial, **states):
    return Machine(
        {"initial": initial, "states": {name: state(on=on) for name, on in states.items()}}
    )


def trash(scope, enq):
    enq.raise_event("hide" if scope.event["length"] > 1000 else "remove")
    return transition("REJECTED")


def staff_remove(scope, enq):
    if not scope.event["staff"]:
        return {"reject": [{"type": "staff.required"}]}
    return transition("REMOVED")


def save_report(scope, enq):
    return transition(context={"saves": scope.context["saves"] + 1})


CASES = [
    Case(
        "application",
        "Route a student application through two approvals",
        APP + "models.py#L5-L35",
        "A dean can send an application back to the department. A department rejection starts over.",
        workflow(
            "new",
            new={"draft": transition("draft"), "to_approvement": transition("dept")},
            draft={"to_approvement": transition("dept")},
            dept={"dept_approved": transition("dean"), "dept_rejected": transition("new")},
            dean={"dean_approved": transition("done"), "dean_rejected": transition("dept")},
            done={},
        ),
        [
            ("draft", "draft"),
            ("to_approvement", "dept"),
            ("dept_rejected", "new"),
            ("to_approvement", "dept"),
            ("dept_approved", "dean"),
            ("dean_rejected", "dept"),
            ("dept_approved", "dean"),
            ("dean_approved", "done"),
        ],
    ),
    Case(
        "content",
        "Require both a title and body",
        ROOT + "README.rst#L109-L117",
        "Evaluate the model condition against the proposed post fields on the event.",
        workflow(
            "draft",
            draft={
                "publish": lambda s, enq: (
                    transition("published") if s.event["title"] and s.event["body"] else None
                )
            },
            published={},
        ),
        [
            ({"type": "publish", "title": "News", "body": ""}, "draft"),
            ({"type": "publish", "title": "News", "body": "Release"}, "published"),
        ],
    ),
    Case(
        "score",
        "Return a task decision",
        ROOT + "README.rst#L162-L168",
        "Map the method's return value to a target. A score of 80 meets the approval threshold.",
        workflow(
            "pending",
            pending={
                "review": lambda s, enq: transition(
                    "approved" if s.event["score"] >= 80 else "rejected"
                )
            },
            approved={},
            rejected={},
        ),
        [({"type": "review", "score": 80}, "approved")],
    ),
    Case(
        "publication",
        "Block approval and remove from any state",
        test_source("fsm__basics", "16-L40"),
        "Keep the always-false approval condition. A root handler implements the wildcard removal.",
        Machine(
            {
                "initial": "NEW",
                "on": {"remove": transition(".REMOVED")},
                "states": {
                    "NEW": state(
                        on={
                            "publish": transition("PUBLISHED"),
                            "approve": transition("APPROVED", guard=lambda: False),
                        }
                    ),
                    "PUBLISHED": state(on={"hide": transition("HIDDEN")}),
                    "HIDDEN": {},
                    "APPROVED": {},
                    "REMOVED": {},
                },
            }
        ),
        [("approve", "NEW"), ("publish", "PUBLISHED"), ("hide", "HIDDEN"), ("remove", "REMOVED")],
    ),
    Case(
        "notify",
        "Notify without changing publication state",
        APP + "models.py#L94-L109",
        "Count notification requests in place of sending messages. Hiding still requires a published post.",
        workflow(
            "new",
            new={"publish": transition("published")},
            published={
                "notify_all": lambda s, enq: transition(
                    context={"notifications": s.context.get("notifications", 0) + 1}
                ),
                "hide": transition("hidden"),
            },
            hidden={},
        ),
        [
            ("publish", "published"),
            ("notify_all", "published", {"notifications": 1}),
            ("notify_all", "published", {"notifications": 2}),
            ("hide", "hidden"),
        ],
    ),
    Case(
        "trash",
        "Dispatch a nested transition during trash",
        test_source("fsm__advanced", "20-L48"),
        "A long publication passes through REJECTED to HIDDEN in the same step. A shorter one goes to REMOVED.",
        workflow(
            "NEW",
            NEW={"publish": transition("PUBLISHED")},
            PUBLISHED={"trash": trash},
            REJECTED={"hide": transition("HIDDEN"), "remove": transition("REMOVED")},
            HIDDEN={"publish": transition("PUBLISHED")},
            REMOVED={},
        ),
        [
            ("publish", "PUBLISHED"),
            ({"type": "trash", "length": 1001}, "HIDDEN"),
            ("publish", "PUBLISHED"),
            ({"type": "trash", "length": 1000}, "REMOVED"),
        ],
    ),
    Case(
        "restore",
        "Check who can restore a post",
        APP + "models.py#L89-L123",
        "Model the explicit permission check as a handler. The caller supplies the verified staff and superuser flags.",
        workflow(
            "new",
            new={
                "restore": lambda s, enq: (
                    transition("restored") if s.event["staff"] or s.event["superuser"] else None
                )
            },
            restored={},
        ),
        [
            ({"type": "restore", "staff": False, "superuser": False}, "new"),
            ({"type": "restore", "staff": False, "superuser": True}, "restored"),
        ],
    ),
    Case(
        "zero",
        "Preserve a zero-valued state",
        test_source("fsm__basics__zero_target", "5-L20"),
        "Use string keys for the integer enum values and keep the original code in context.",
        Machine(
            {
                "initial": "1",
                "context": {"code": 1},
                "on": {"remove": transition(".2", context={"code": 2})},
                "states": {
                    "1": state(on={"reset": transition("0", context={"code": 0})}),
                    "0": {},
                    "2": {},
                },
            }
        ),
        [("reset", "0", {"code": 0}), ("remove", "2", {"code": 2})],
    ),
    Case(
        "staff",
        "Explain a denied review removal",
        test_source("fsm__permissions", "10-L25"),
        "Represent the unmet permission as a rejection and retry with a staff user. Authentication is external.",
        workflow("NEW", NEW={"remove": staff_remove}, REMOVED={}),
        [
            ({"type": "remove", "staff": False}, "NEW"),
            ({"type": "remove", "staff": True}, "REMOVED"),
        ],
    ),
    Case(
        "review",
        "Resolve the target before observing the review",
        test_source("fsm__dynamic_target", "96-L115"),
        "Record the chosen state on entry, mirroring GET_STATE visibility inside the method.",
        Machine(
            {
                "initial": "new",
                "states": {
                    "new": state(
                        on={
                            "review": lambda s, enq: transition(
                                "approved" if s.event["approved"] else "rejected"
                            )
                        }
                    ),
                    "approved": state(entry={"context": {"observed": "approved"}}),
                    "rejected": state(entry={"context": {"observed": "rejected"}}),
                },
            }
        ),
        [({"type": "review", "approved": False}, "rejected", {"observed": "rejected"})],
    ),
    Case(
        "failures",
        "Keep the source or enter an error state",
        test_source("exception_transitions", "8-L18"),
        "Represent the two thrown exceptions as known results. Failed delete preserves new. Failed publish has a crash target.",
        workflow(
            "new",
            new={
                "delete": transition(context={"error": "delete"}),
                "publish": transition("crashed", context={"error": "publish"}),
            },
            crashed={},
        ),
        [("delete", "new", {"error": "delete"}), ("publish", "crashed", {"error": "publish"})],
    ),
    Case(
        "moderation",
        "Route a private post to moderators",
        test_source("multi_resultstate", "7-L21"),
        "Compute both the publication target and the moderator decision from event payloads.",
        workflow(
            "new",
            new={
                "publish": lambda s, enq: transition(
                    "published" if s.event["public"] else "for_moderators"
                )
            },
            for_moderators={
                "moderate": lambda s, enq: transition(
                    "published" if s.event["allowed"] else "rejected"
                )
            },
            published={},
            rejected={},
        ),
        [
            ({"type": "publish", "public": False}, "for_moderators"),
            ({"type": "moderate", "allowed": False}, "rejected"),
        ],
    ),
    Case(
        "submission",
        "Choose the review queue by submitter",
        test_source("multidecorators", "7-L18"),
        "Three source-specific decorators become handlers for the same event. Start from the anonymous submission.",
        Machine(
            {
                "initial": "SUBMITTED_BY_ANONYMOUS",
                "states": {
                    **{
                        f"SUBMITTED_BY_{role}": state(on={"review": transition(f"REVIEW_{role}")})
                        for role in ("USER", "ADMIN", "ANONYMOUS")
                    },
                    "REVIEW_USER": {},
                    "REVIEW_ADMIN": {},
                    "REVIEW_ANONYMOUS": {},
                },
            }
        ),
        [("review", "REVIEW_ANONYMOUS")],
    ),
    Case(
        "exclude-target",
        "Allow removal only once",
        test_source("transition_all_except_target", "6-L31"),
        "The removed state has no remove handler. Count accepted removals to distinguish a refused repeat from a self-transition.",
        Machine(
            {
                "initial": "new",
                "context": {"count": 0},
                "states": {
                    "new": state(
                        on={"publish": transition("published"), "remove": transition("removed")}
                    ),
                    "published": state(on={"remove": transition("removed")}),
                    "removed": state(
                        entry=lambda s, enq: transition(context={"count": s.context["count"] + 1})
                    ),
                },
            }
        ),
        [
            ("publish", "published"),
            ("remove", "removed", {"count": 1}),
            ("remove", "removed", {"count": 1}),
        ],
    ),
    Case(
        "metamorphosis",
        "Change insect behavior after cocooning",
        test_source("state_transitions", "6-L46"),
        "Keep the database choice codes. State-local handlers expose the proxy methods without constructing Django proxy objects.",
        workflow(
            "CTR",
            CTR={"crawl": transition(context={"motion": "crawl"}), "cocoon": transition("BTF")},
            BTF={"fly": transition(context={"motion": "fly"})},
        ),
        [
            ("crawl", "CTR", {"motion": "crawl"}),
            ("cocoon", "BTF"),
            ("fly", "BTF", {"motion": "fly"}),
        ],
    ),
    Case(
        "save-hook",
        "Persist a report after successful transitions",
        test_source("fsm__model", "7-L36"),
        "Count successful save hooks. The model omits the database write and ignores invalid repeated publication.",
        Machine(
            {
                "initial": "NEW",
                "context": {"saves": 0},
                "on": {"remove": transition(".REMOVED")},
                "states": {
                    "NEW": state(on={"publish": transition("PUBLISHED")}),
                    "PUBLISHED": state(entry=save_report),
                    "REMOVED": state(entry=save_report),
                },
            }
        ),
        [
            ("publish", "PUBLISHED", {"saves": 1}),
            ("publish", "PUBLISHED", {"saves": 1}),
            ("remove", "REMOVED", {"saves": 2}),
        ],
    ),
]
