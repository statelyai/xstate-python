"""Run SCION's XML/JSON pairs against Python actors. Test-only SCXML subset."""

import json
import operator
import os
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from xstate import Actor, Machine, SimulatedClock

if not os.getenv("SCXML_TESTS"):
    pytest.skip("Set SCXML_TESTS to the SCION test directory", allow_module_level=True)

ROOT = Path(os.environ["SCXML_TESTS"])
CASES = {
    p.relative_to(ROOT).with_suffix("").as_posix(): p
    for p in sorted(ROOT.glob("*/*.json"))
    if p.with_suffix(".scxml").exists()
}


EXCLUSIONS = dict(
    line.split(" ", 1)
    for line in (Path(__file__).with_name("upstream") / "scxml-skips.txt").read_text().splitlines()
)


def test_corpus_inventory():
    assert len(CASES) == 316
    assert EXCLUSIONS.keys() <= CASES.keys()


class Unsupported(Exception):
    pass


def expression(text):
    """Compile the small arithmetic subset used by SCION without executing JS."""
    text = text.strip()
    if text in ("true", "false") or re.fullmatch(r"-?\d+", text):
        value = json.loads(text)
        return lambda ctx: value
    if match := re.fullmatch(r"(\w+)\s*(===|==|<|>|\+|-|\*)\s*(-?\d+)", text):
        name, op, n = match.groups()
        fn = {
            "<": operator.lt,
            ">": operator.gt,
            "+": operator.add,
            "-": operator.sub,
            "*": operator.mul,
            "===": operator.eq,
            "==": operator.eq,
        }[op]
        return lambda ctx: fn(ctx[name], int(n))
    if match := re.fullmatch(r"Math\.pow\((\w+),3\)", text):
        name = match[1]
        return lambda ctx: ctx[name] ** 3
    raise Unsupported("expression")


def assignment(el):
    if el.tag == "script":
        match = re.fullmatch(r"(\w+)\s*(=|\*=)\s*([^;]+);?", (el.text or "").strip())
        if not match or el.attrib:
            raise Unsupported("script")
        name, op, text = match.groups()
        if op == "*=":
            text = f"{name} * {text}"
    else:
        name = el.get("location", "")
        text = el.get("expr", "")
    if not name.isidentifier():
        raise Unsupported("assignment")
    return name, expression(text)


def handler(el):
    result = {}
    if el.get("target"):
        result["target"] = ["#" + s for s in el.get("target").split()]
        result["_transitionDomain"] = el.get("type", "external")
    condition = None
    if cond := el.get("cond"):
        if match := re.fullmatch(r"!?In\('([^']+)'\)", cond):
            guard = {"type": "@xstate.stateIn", "params": {"stateId": match[1]}}
            if cond.startswith("!"):
                guard = {"type": "@xstate.not", "params": {"guard": guard}}
            result["guard"] = guard
        else:
            condition = expression(cond)
    updates = []
    for action in el:
        if action.tag in ("assign", "script"):
            updates.append(assignment(action))
        elif action.tag == "send":
            if (
                set(action.attrib) - {"event", "delay", "id", "target"}
                or len(action)
                or action.get("target") not in (None, "#_internal")
                or not action.get("event")
            ):
                raise Unsupported("send")
            if not re.fullmatch(r"\d+(ms|s)", action.get("delay", "0ms")):
                raise Unsupported("delay")
        elif action.tag not in ("raise", "log", "cancel"):
            raise Unsupported(action.tag)
    if updates:

        def update(scope):
            ctx = scope.context.copy()
            for name, fn in updates:
                ctx[name] = fn(ctx)
            return ctx

        result["context"] = update

    descriptors = el.get("event", "").split()

    def run(scope, enq):
        if descriptors:
            event = scope.event["type"]
            if event == "xstate.done.state":
                event = "done.state." + scope.event["stateId"]
            if not any(
                d == "*" or event == d or event.startswith(d.removesuffix(".*") + ".")
                for d in descriptors
            ):
                return None
        if condition and not condition(scope.context):
            return None
        for action in el:
            if action.tag == "raise" or action.get("target") == "#_internal":
                enq.raise_event(action.attrib["event"])
            elif action.tag == "send":
                event = action.attrib["event"]
                delay = action.get("delay")
                if delay:
                    ms = int(delay[:-2]) if delay.endswith("ms") else int(delay[:-1]) * 1000
                    enq.schedule(event, delay=ms, id=action.get("id", str(id(action))))
                else:
                    enq.send(event)
            elif action.tag == "cancel":
                enq.cancel(action.attrib["sendid"])
        return result

    return run


def key(name):
    return name.replace(".", r"\.")


def state(el):
    node = {}
    if el.get("id"):
        node["id"] = el.get("id")
    if el.tag in ("parallel", "final"):
        node["type"] = el.tag
    if el.tag == "history":
        default = el.find("transition")
        if default is None or len(default):
            raise Unsupported("history default")
        return {
            **node,
            "history": el.get("type", "shallow"),
            "target": ["#" + t for t in default.attrib["target"].split()],
        }
    for phase in ("onentry", "onexit"):
        blocks = el.findall(phase)
        if blocks:
            actions = ET.Element(phase)
            for block in blocks:
                actions.extend(block)
            node[phase[2:]] = handler(actions)
    for child in el:
        if child.tag in ("state", "parallel", "final", "history"):
            if not child.get("id"):
                raise Unsupported("anonymous state")
            node.setdefault("states", {})[key(child.get("id"))] = state(child)
        elif child.tag in ("onentry", "onexit"):
            continue
        elif child.tag == "transition":
            transition = handler(child)
            if "event" not in child.attrib:
                node.setdefault("always", []).append(transition)
            else:
                # SCXML selects the first matching descriptor in document order.
                node.setdefault("on", {}).setdefault("*", []).append(transition)
        elif child.tag == "datamodel" and el.tag == "scxml":
            for data in child:
                if data.get("src") or len(data) or (data.text or "").strip():
                    raise Unsupported("data")
                node.setdefault("context", {})[data.attrib["id"]] = expression(
                    data.get("expr", "0")
                )({})
        elif child.tag != "initial":
            raise Unsupported(child.tag)
    if "states" in node and el.tag != "parallel":
        initial = el.find("initial/transition")
        if initial is not None and len(initial):
            raise Unsupported("initial actions")
        target = initial.get("target") if initial is not None else el.get("initial")
        node["initial"] = (
            key(target)
            if target
            else next(k for k, v in node["states"].items() if "history" not in v)
        )
        if node["initial"] not in node["states"]:
            raise Unsupported("deep initial")
    return node


def leaves(value):
    if isinstance(value, str):
        return [value.replace(r"\.", ".")]
    return [leaf for name, sub in value.items() for leaf in leaves(sub or name)]


def compile_case(case):
    path = CASES[case]
    root = ET.parse(path.with_suffix(".scxml")).getroot()
    for el in root.iter():
        el.tag = el.tag.removeprefix("{http://www.w3.org/2005/07/scxml}")
        if el.tag == "script" and re.fullmatch(r"script-\d+-\d+\.js", el.get("src", "")):
            el.text = path.with_name(el.attrib.pop("src")).read_text()
    return state(root)


@pytest.mark.parametrize("case", list(CASES))
def test_scxml(case):
    path = CASES[case]
    trace = json.loads(path.read_text())
    # XState uses the SCION legacy oracle for these two reentry cases.
    if case in {"more-parallel/test10", "more-parallel/test10b"}:
        trace = trace["legacySemantics"]
    try:
        config = compile_case(case)
    except Unsupported as exc:
        assert EXCLUSIONS.get(case) == str(exc), case
        pytest.skip(str(exc))
    assert case not in EXCLUSIONS, "Remove this case from scxml-skips.txt"
    clock = SimulatedClock()
    with Actor(Machine(config), clock=clock) as actor:
        if not case.startswith("w3c-ecma/"):
            assert sorted(leaves(actor.snapshot.value)) == sorted(trace["initialConfiguration"])
        for step in trace["events"]:
            clock.advance(step.get("after", 0))
            if actor.snapshot.status == "active":
                actor.send(step["event"]["name"])
            assert sorted(leaves(actor.snapshot.value)) == sorted(step["nextConfiguration"])
        if case.startswith("w3c-ecma/"):
            assert actor.snapshot.status == "done" and actor.snapshot.value == "pass"
