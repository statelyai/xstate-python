from xstate import Machine, action, send, state, transition
from xstate.system import System


def test_branch_virtual_time_and_effects():
    child = Machine(
        {
            "initial": "waiting",
            "states": {
                "waiting": state(after={100: transition("working")}),
                "working": state(after={20: transition("done", effects=[action("finish")])}),
                "done": state(type="final", output=42),
            },
        }
    )
    machine = Machine(
        {
            "initial": "busy",
            "states": {
                "busy": state(
                    invoke={
                        "id": "job",
                        "src": child,
                        "onDone": lambda s, enq: transition(
                            "ready", context={"result": s.event["output"]}
                        ),
                    },
                    on={"stop": transition("closed")},
                ),
                "ready": state(),
                "closed": state(type="final"),
            },
        }
    )
    start, effects = System.initial(machine)
    assert not effects
    mid, _ = start.advance(110)
    assert mid.snapshot(("job",)).matches("working")
    canceled, _ = mid.send("stop")
    later, effects = canceled.advance(1000)
    assert later.snapshot().matches("closed") and not effects
    end, effects = mid.advance(10)
    assert end.snapshot().context == {"result": 42}
    assert effects[0][0] == ("job",)
    assert effects[0][1].data["type"] == "finish"
    assert start.time == 0 and start.snapshot(("job",)).matches("waiting")


def test_parent_and_child_messages_are_drained():
    child = Machine({"on": {"ping": transition(effects=[send("pong", to="#_parent")])}})
    root = Machine(
        {
            "invoke": {"id": "child", "src": child},
            "on": {
                "start": transition(effects=[send("ping", to="child")]),
                "pong": transition(context={"ok": True}),
            },
        }
    )
    initial, _ = System.initial(root)
    result, effects = initial.send("start")
    assert result.snapshot().context == {"ok": True}
    assert not effects and not initial.snapshot().context
