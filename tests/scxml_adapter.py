"""Translate the pinned SCION charts to Python machines, one datamodel per actor."""

import json
import re
import xml.etree.ElementTree as ET
from itertools import count

import quickjs
from scxml_data import HTTP, SCXML, DataModel, ProcessorError, parse_xml

from xstate import Machine

STATES = {"state", "parallel", "final", "history"}


ERRORS = (quickjs.JSException, ProcessorError)


def key(name):
    return name.replace(".", r"\.")


def targets(el):
    return ["#" + name for name in el.get("target", "").split()]


def descendants(root):
    # Invoked documents have independent datamodels and state IDs.
    yield root
    for el in root:
        if el.tag in STATES:
            yield from descendants(el)


def branches(el):
    cond = el.get("cond")
    actions = []
    for child in el:
        if child.tag in ("elseif", "else"):
            yield cond, actions
            cond = child.get("cond")
            actions = []
        else:
            actions.append(child)
    yield cond, actions


def error_event(el, exc, sendid=None):
    pos = re.search(r"<input>:(\d+)(?::(\d+))?", str(exc))
    return {
        "type": "error.execution",
        "kind": "platform",
        "sendid": sendid,
        "data": {
            "tagname": el.tag,
            "reason": str(exc),
            "line": int(pos[1]) if pos else 0,
            "column": int(pos[2] or 0) if pos else 0,
        },
    }


class Session:
    def __init__(self, root, directory, http, invoke_id=None, params=None, logs=None):
        self.root = root
        self.http = http
        self.invoke_id = invoke_id
        self.data = DataModel(
            directory,
            root.get("name", "scxml"),
            invoke_id or "root",
            http.location if http else None,
        )
        self.params = params or {}
        self.bound = None
        self.event_name = None
        self.logs = logs if logs is not None else []
        self.finished = False
        self.invokes = {}
        self.started = set()
        self.outputs = {}
        self.ids = count()
        if root.get("binding") == "late":
            for state in descendants(root):
                for var in state.findall("datamodel/data"):
                    self.data.js.eval("var " + var.get("id") + ";")
        for state in descendants(root):
            if state is not root and not state.get("id"):
                state.set("id", f"anonymous-{next(self.ids)}")
        config = self.state(root)
        if invoke_id:
            # Cancellation exits active SCXML states before stopping the actor.
            config["states"]["$cancelled"] = {"type": "final"}
            config.setdefault("on", {})["$cancel"] = {"target": ".$cancelled"}
        self.machine = Machine(config)

    def send(self, el, enq):
        data = self.data
        sendid = el.get("id")
        if "idlocation" in el.attrib:
            sendid = f"send.{next(self.ids)}"
            data.set(el.get("idlocation"), sendid)
        processor = data.attr(el, "type", SCXML)
        target = data.attr(el, "target", data.location)
        event = {"type": data.attr(el, "event"), "data": data.payload(el), "sendid": sendid}
        if processor == HTTP:
            event = self.http.exchange(target, event)
        elif processor not in (SCXML, "scxml"):
            raise ProcessorError(f"Unknown processor {processor}")
        elif target == "#_internal":
            enq.raise_event({**event, "kind": "internal"})
            return
        elif target.startswith("#_scxml_") and target != data.location:
            enq.raise_event({"type": "error.communication", "kind": "platform", "sendid": sendid})
            return
        elif (
            target != data.location
            and target != "#_parent"
            and target.removeprefix("#_") not in self.invokes
        ):
            raise ProcessorError(f"Unknown target {target}")
        else:
            event.update(origin=data.location, origintype=SCXML)
        if target == "#_parent":
            # Cancellation still runs onexit, but the parent has detached.
            if self.bound["type"] == "$cancel":
                return
            event["invokeid"] = self.invoke_id
        elif target == data.location or processor == HTTP:
            target = "#_self"
        else:
            target = target.removeprefix("#_")
        delay = data.attr(el, "delay")
        if delay:
            ms = float(delay[:-2]) if delay.endswith("ms") else float(delay[:-1]) * 1000
            enq.schedule(event, delay=round(ms), id=sendid or f"timer.{next(self.ids)}", to=target)
        else:
            enq.send(event, to=target)

    def invoke(self, el, parent, enq):
        data = self.data
        kind = data.attr(el, "type", "scxml")
        if kind not in ("scxml", "http://www.w3.org/TR/scxml/", "http://www.w3.org/TR/scxml"):
            raise ProcessorError(f"Unknown invoke type {kind}")
        ident = el.get("id") or f"{parent.get('id')}.invoke.{next(self.ids)}"
        if el.get("idlocation"):
            data.set(el.get("idlocation"), ident)
        src = data.attr(el, "src")
        content = el.find("content")
        if src:
            chart = parse_xml(data.resource(src))
        elif "expr" in content.attrib:
            chart = parse_xml(data.value(content))
        else:
            chart = content.find("scxml")
        args = data.params(el)
        child = Session(chart, data.directory, self.http, ident, args, self.logs)
        self.invokes[ident] = (parent, el, child)
        enq.spawn(child.machine, id=ident)

    def foreach(self, el, enq):
        data = self.data
        values = data.evaluate(el.get("array"))
        if not isinstance(values, list):
            raise ProcessorError("Expected an array")
        for index, value in enumerate(values):
            for name, item in ((el.get("item"), value), (el.get("index"), index)):
                if name:
                    if not name.isidentifier():
                        raise ProcessorError(f"Invalid variable {name}")
                    data.set(name, item)
            self.actions(el, enq, propagate=True)

    def actions(self, actions, enq, propagate=False):
        data = self.data
        for el in actions:
            try:
                if el.tag == "assign":
                    data.assign(el)
                elif el.tag == "script":
                    data.js.eval(data.resource(el.get("src")) if el.get("src") else el.text)
                elif el.tag == "raise":
                    enq.raise_event({"type": el.get("event"), "kind": "internal"})
                elif el.tag == "send":
                    self.send(el, enq)
                elif el.tag == "cancel":
                    enq.cancel(data.attr(el, "sendid"))
                elif el.tag == "log":
                    value = data.evaluate(el.get("expr")) if el.get("expr") else None
                    self.logs.append((self.invoke_id, el.get("label"), value))
                elif el.tag == "if":
                    for cond, body in branches(el):
                        if cond is None or data.evaluate(f"Boolean({cond})"):
                            self.actions(body, enq, propagate=True)
                            break
                elif el.tag == "foreach":
                    self.foreach(el, enq)
                else:
                    raise AssertionError(f"Unsupported executable content: {el.tag}")
            except ERRORS as exc:
                if propagate:
                    raise
                sendid = (
                    data.evaluate(el.get("idlocation")) if el.get("idlocation") else el.get("id")
                )
                enq.raise_event(error_event(el, exc, sendid))
                break

    def bind(self, event, enq):
        if event is self.bound:
            return
        self.bound = event
        self.event_name = self.data.bind(event)
        if event["type"] == "xstate.init":
            return
        for ident, (_, inv, _) in self.invokes.items():
            if event.get("invokeid", event.get("actorId")) == ident:
                for block in inv.findall("finalize"):
                    self.actions(block, enq)
            if (
                inv.get("autoforward") == "true"
                and event.get("kind", "external") == "external"
                and not event["type"].startswith("xstate.")
            ):
                enq.send(event, to=ident)

    def execute(self, el):
        def run(scope, enq):
            self.actions(el, enq)

        return run

    def select(self, transitions):
        def choose(scope, enq):
            self.bind(scope.event, enq)
            for el in transitions:
                if el.get("event") and not any(
                    d == "*"
                    or self.event_name == d
                    or self.event_name.startswith(d.removesuffix(".*") + ".")
                    for d in el.get("event").split()
                ):
                    continue
                if cond := el.get("cond"):
                    try:
                        if not self.data.evaluate(f"Boolean({cond})"):
                            continue
                    except quickjs.JSException as exc:
                        enq.raise_event(error_event(el, exc))
                        continue
                result = {}
                if el.get("target"):
                    result.update(target=targets(el), _transitionDomain=el.get("type", "external"))
                if len(el):
                    result["_execute"] = self.execute(el)
                return result
            return None

        return choose

    def initialize(self, state, enq):
        if state in self.started:
            return
        self.started.add(state)
        for el in state.findall("datamodel/data"):
            try:
                self.data.assign(el)
                if el.get("id") in self.params:
                    self.data.set(el.get("id"), self.params[el.get("id")])
            except ERRORS as exc:
                enq.raise_event(error_event(el, exc))

    def entry(self, el):
        def enter(scope, enq):
            self.bind(scope.event, enq)
            if el is self.root:
                if el.get("binding") != "late":
                    for state in descendants(el):
                        self.initialize(state, enq)
                else:
                    self.initialize(el, enq)
                self.actions(el.findall("script"), enq)
            else:
                self.initialize(el, enq)
            self.data.js.eval(f"activeStates.add({json.dumps(el.get('id'))})")
            for block in el.findall("onentry"):
                self.actions(block, enq)
            for inv in el.findall("invoke"):
                try:
                    self.invoke(inv, el, enq)
                except ERRORS as exc:
                    enq.raise_event(error_event(inv, exc))
            done = el.find("donedata")
            if done is not None:
                try:
                    self.outputs[el] = self.data.payload(done)
                except ERRORS as exc:
                    self.outputs[el] = None
                    enq.raise_event(error_event(done, exc))

        return enter

    def exit(self, el):
        def leave(scope, enq):
            self.bind(scope.event, enq)
            for block in el.findall("onexit"):
                self.actions(block, enq)
            self.data.js.eval(f"activeStates.delete({json.dumps(el.get('id'))})")
            if el is self.root:
                self.finished = True
            for ident, (parent, _, child) in list(self.invokes.items()):
                if el is parent:
                    # Keep an already queued done.invoke behind the child's last send.
                    if not child.finished:
                        enq.send("$cancel", to=ident)
                        enq.stop(ident)
                    del self.invokes[ident]

        return leave

    def state(self, el):
        node = {}
        if el.get("id"):
            node["id"] = el.get("id")
        if el.tag == "history":
            default = el.find("transition")
            node.update(history=el.get("type", "shallow"), target=targets(default))
            if len(default):
                node["_execute"] = self.execute(default)
            return node
        if el.tag in ("parallel", "final"):
            node["type"] = el.tag
        if el.find("donedata") is not None:
            node["output"] = lambda scope: self.outputs[el]
        node.update(entry=self.entry(el), exit=self.exit(el))
        children = [child for child in el if child.tag in STATES]
        if children:
            node["states"] = {key(c.get("id")): self.state(c) for c in children}
            if el.tag != "parallel":
                initial = el.find("initial/transition")
                if initial is None:
                    initial = ET.Element(
                        "transition",
                        target=el.get("initial")
                        or next(c.get("id") for c in children if c.tag != "history"),
                    )
                node["initial"] = {"_targets": targets(initial)}
                if len(initial):
                    node["initial"]["_execute"] = self.execute(initial)
        transitions = el.findall("transition")
        always = [t for t in transitions if "event" not in t.attrib]
        if always:
            node["always"] = self.select(always)
        events = [t for t in transitions if "event" in t.attrib]
        if events or el.findall("invoke"):
            node["on"] = {"*": self.select(events)}
        return node
