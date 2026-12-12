"""Replay Prefect workflows by supplying task outcomes as events."""

from xstate import Machine, state
from xstate import transition as go

from .case import Case

_REPO = "https://github.com/PrefectHQ/prefect/blob/d205e38bcb0603b0e3e78f6da060bacfd5d2aace/"
_EXAMPLES = _REPO + "examples/"
_GUIDES = _REPO + "docs/v3/how-to-guides/workflows/"
_ADVANCED = _REPO + "docs/v3/advanced/"
_CONCURRENT = _GUIDES + "run-work-concurrently.mdx"


def _flow(initial, states, **context):
    return Machine({"context": context, "initial": initial, "states": states})


def _wait_for_both(names, next_state):
    return state(
        type="parallel",
        states={
            name: state(
                initial="pending",
                states={
                    "pending": state(on={name: go("done")}),
                    "done": state(type="final"),
                },
            )
            for name in names
        },
        on_done=go(next_state),
    )


def _cleanup(scope, enq):
    count = scope.event["count"]
    if not count:
        return go("no_action")
    return go("human" if scope.event["human"] else "ai", context={"count": count})


def _page(scope, enq):
    page = scope.context["page"]
    return go(
        "to_dataframe" if page == 3 else "fetch_page",
        context={
            "page": page + 1,
            "rows": scope.context["rows"] + scope.event["rows"],
        },
    )


def _retry(scope, enq):
    if scope.event["error"] in (401, 404, "connection") or scope.context["retried"]:
        return go("Failed")
    return go("AwaitingRetry", context={"retried": True})


def _collect(scope, enq):
    item = scope.event["item"]
    if item not in scope.context["pending"]:
        return None
    pending = [n for n in scope.context["pending"] if n != item]
    bucket = "failed" if item < 0 else "successful"
    return go(
        None if pending else "Completed",
        context={
            "pending": pending,
            bucket: scope.context[bucket] + [item],
        },
    )


def _score(scope, enq):
    pair = scope.event["pair"]
    if pair not in scope.context["pending"]:
        return None
    pending = [job for job in scope.context["pending"] if job != pair]
    patch = {"pending": pending}
    if scope.event["score"] > scope.context["score"]:
        patch.update(best=pair, score=scope.event["score"])
    return go(None if pending else "Completed", context=patch)


def _cached_add(scope, enq):
    x = scope.event["x"]
    if str(x) in scope.context["cache"]:
        return go("Cached", context={"value": scope.context["cache"][str(x)]})
    return go("Running", context={"x": x})


def _shirt(scope, enq):
    size, color = scope.event["size"], scope.event["color"]
    if (
        size not in ("small", "medium", "large", "xlarge")
        or color not in ("red", "green", "black")
        or (size, color) == ("small", "green")
    ):
        return go(context={"errors": scope.context["errors"] + 1})
    return go("Completed", context={"size": size, "color": color})


CASES = [
    Case(
        "cleanup-approval",
        "Review retention candidates",
        _EXAMPLES + "ai_database_cleanup_with_approval.py#L195-L260",
        "Empty queries stop early. Approval can come from a person or a model. A dry run records the count without deleting any data.",
        _flow(
            "query",
            {
                "query": state(on={"found": _cleanup}),
                **{
                    review: state(
                        on={
                            "reject": go("rejected"),
                            "approve": lambda s, enq: go(
                                "dry_run" if s.event["dry_run"] else "delete"
                            ),
                        }
                    )
                    for review in ("human", "ai")
                },
                "delete": state(on={"batch.finished": go("completed")}),
                **{
                    name: state(type="final")
                    for name in ("completed", "rejected", "dry_run", "no_action")
                },
            },
        ),
        [
            ({"type": "found", "count": 8, "human": True}, "human"),
            ({"type": "approve", "dry_run": True}, "dry_run", {"count": 8}),
        ],
    ),
    Case(
        "resume-on-merge",
        "Reschedule a failed run after a merge",
        _EXAMPLES + "resume_flow_run_on_pr_merge.py#L61-L98",
        "The automation requires a merged PR and a flow-run resource. Events stand in for GitHub and the Prefect scheduler.",
        _flow(
            "Running",
            {
                "Running": state(on={"config.error": go("Failed"), "ok": go("Completed")}),
                "Failed": state(
                    on={
                        "github.pull_request.closed": lambda s, enq: (
                            go("Scheduled")
                            if s.event["merged"]
                            and s.event["resource"].startswith("prefect.flow-run.")
                            else None
                        )
                    }
                ),
                "Scheduled": state(on={"dispatch": go("Running")}),
                "Completed": state(type="final"),
            },
        ),
        [
            ("config.error", "Failed"),
            (
                {"type": "github.pull_request.closed", "merged": True, "resource": "github.pr.8"},
                "Failed",
            ),
            (
                {
                    "type": "github.pull_request.closed",
                    "merged": True,
                    "resource": "prefect.flow-run.abc",
                },
                "Scheduled",
            ),
            ("dispatch", "Running"),
            ("ok", "Completed"),
        ],
    ),
    Case(
        "gpu-slot",
        "Limit inference per worker",
        _EXAMPLES + "per_worker_task_concurrency.py#L81-L120",
        "Only the model task occupies a worker GPU slot. A host supplies the grant and handles other workers.",
        _flow(
            "download_image",
            {
                "download_image": state(on={"downloaded": go("waiting")}),
                "waiting": state(
                    on={
                        "grant": lambda s, enq: (
                            go("run_ml_model", context={"occupied": True})
                            if s.event["worker"] == s.context["worker"]
                            else None
                        )
                    }
                ),
                "run_ml_model": state(
                    on={"predicted": go("save_results", context={"occupied": False})}
                ),
                "save_results": state(on={"saved": go("Completed")}),
                "Completed": state(type="final"),
            },
            worker="west",
            occupied=False,
        ),
        [
            ("downloaded", "waiting"),
            ({"type": "grant", "worker": "east"}, "waiting"),
            ({"type": "grant", "worker": "west"}, "run_ml_model", {"occupied": True}),
            ("predicted", "save_results", {"occupied": False}),
            ("saved", "Completed"),
        ],
    ),
    Case(
        "devto-pages",
        "Collect three article pages before export",
        _EXAMPLES + "run_api_sourced_etl.py#L125-L154",
        "Three sequential fetches feed a dataframe and a CSV writer. The trace uses row counts and omits retries and file I/O.",
        _flow(
            "fetch_page",
            {
                "fetch_page": state(on={"page": _page}),
                "to_dataframe": state(on={"converted": go("save_csv")}),
                "save_csv": state(on={"written": go("Completed")}),
                "Completed": state(type="final"),
            },
            page=1,
            rows=0,
        ),
        [
            ({"type": "page", "rows": 30}, "fetch_page"),
            ({"type": "page", "rows": 30}, "fetch_page"),
            ({"type": "page", "rows": 12}, "to_dataframe", {"rows": 72}),
            ("converted", "save_csv"),
            ("written", "Completed"),
        ],
    ),
    Case(
        "dbt-build",
        "Order dbt commands",
        _EXAMPLES + "run_dbt_with_prefect.py#L229-L257",
        "Profile creation precedes dependency installation, seeding, model execution and tests. The model tracks command order without running dbt.",
        _flow(
            "build_dbt_project",
            {
                "build_dbt_project": state(on={"ready": go("create_dbt_profiles")}),
                "create_dbt_profiles": state(on={"profiles": go("deps")}),
                "deps": state(on={"installed": go("seed")}),
                "seed": state(on={"seeded": go("run")}),
                "run": state(on={"built": go("test")}),
                "test": state(on={"passed": go("Completed")}),
                "Completed": state(type="final"),
            },
        ),
        [
            ("ready", "create_dbt_profiles"),
            ("profiles", "deps"),
            ("built", "deps"),
            ("installed", "seed"),
            ("seeded", "run"),
            ("built", "test"),
            ("passed", "Completed"),
        ],
    ),
    Case(
        "asset-lineage",
        "Materialize processed data and analytics",
        _EXAMPLES + "atproto_dashboard_with_prefect_assets.py#L73-L183",
        "The second asset uppercases raw items. The third counts them. Context substitutes for storage and the UI artifact.",
        _flow(
            "fetch_raw_data",
            {
                "fetch_raw_data": state(
                    on={
                        "raw": lambda s, enq: go(
                            "process_data", context={"items": s.event["items"]}
                        )
                    }
                ),
                "process_data": state(
                    on={
                        "process": lambda s, enq: go(
                            "create_analytics",
                            context={"items": [item.upper() for item in s.context["items"]]},
                        )
                    }
                ),
                "create_analytics": state(
                    on={
                        "summarize": lambda s, enq: go(
                            "Completed", context={"total_items": len(s.context["items"])}
                        )
                    }
                ),
                "Completed": state(type="final"),
            },
        ),
        [
            ({"type": "raw", "items": ["red", "blue"]}, "process_data"),
            ("process", "create_analytics", {"items": ["RED", "BLUE"]}),
            ("summarize", "Completed", {"total_items": 2}),
        ],
    ),
    Case(
        "analyst-tools",
        "Inspect the dataset before analysis",
        _EXAMPLES + "ai_data_analyst_with_pydantic_ai.py#L172-L267",
        "The agent prompt asks for column information first. This model enforces that order and replays tool choices without a model, dataframe, or retry timers.",
        _flow(
            "create_sample_dataset",
            {
                "create_sample_dataset": state(on={"ready": go("get_column_info")}),
                "get_column_info": state(on={"schema": go("analyze")}),
                "analyze": state(
                    on={
                        "stats": go("calculate_statistics"),
                        "outliers": go("detect_anomalies"),
                        "report": go("Completed"),
                    }
                ),
                "calculate_statistics": state(on={"result": go("analyze")}),
                "detect_anomalies": state(on={"result": go("analyze")}),
                "Completed": state(type="final"),
            },
        ),
        [
            ("ready", "get_column_info"),
            ("schema", "analyze"),
            ("stats", "calculate_statistics"),
            ("result", "analyze"),
            ("outliers", "detect_anomalies"),
            ("result", "analyze"),
            ("report", "Completed"),
        ],
    ),
    Case(
        "http-retry",
        "Classify HTTP failures before retrying",
        _GUIDES + "retries.mdx#L101-L137",
        "The task skips retries for 401, 404 and connection errors. Other failures allow one retry.",
        _flow(
            "Running",
            {
                "Running": state(on={"failure": _retry, "success": go("Completed")}),
                "AwaitingRetry": state(on={"retry": go("Running")}),
                "Completed": state(type="final"),
                "Failed": state(type="final"),
            },
            retried=False,
        ),
        [
            ({"type": "failure", "error": 503}, "AwaitingRetry", {"retried": True}),
            ("retry", "Running"),
            ({"type": "failure", "error": 503}, "Failed"),
        ],
    ),
    Case(
        "failure-hook",
        "Notify Slack after retries run out",
        _GUIDES + "state-change-hooks.mdx#L26-L62",
        "The failure hook runs after the final failed attempt. A flag records the notification instead of contacting Slack.",
        _flow(
            "Running",
            {
                "Running": state(on={"error": go("AwaitingRetry")}),
                "AwaitingRetry": state(on={"retry": go("Retrying")}),
                "Retrying": state(on={"error": go("Failed")}),
                "Failed": state(type="final", entry={"context": {"notified": True}}),
            },
            notified=False,
        ),
        [
            ("error", "AwaitingRetry", {"notified": False}),
            ("retry", "Retrying"),
            ("error", "Failed", {"notified": True}),
        ],
    ),
    Case(
        "task-dependencies",
        "Wait for independent upstream tasks",
        _CONCURRENT + "#L326-L359",
        "Tasks a and b may finish in either order. Task c waits for both, then d waits for c.",
        _flow(
            "upstream",
            {
                "upstream": _wait_for_both(("a", "b"), "c"),
                "c": state(on={"c": go("d")}),
                "d": state(on={"d": go("Completed")}),
                "Completed": state(type="final"),
            },
        ),
        [
            ("b", {"upstream": {"a": "pending", "b": "done"}}),
            ("c", {"upstream": {"a": "pending", "b": "done"}}),
            ("a", "c"),
            ("c", "d"),
            ("d", "Completed"),
        ],
    ),
    Case(
        "partial-batch",
        "Keep successes from a mixed batch",
        _CONCURRENT + "#L361-L401",
        "Negative inputs fail independently. The batch waits for every outcome and retains identifiers rather than formatted results.",
        _flow(
            "process_data",
            {"process_data": state(on={"settled": _collect}), "Completed": state(type="final")},
            pending=[1, -2, 3, -4, 5],
            failed=[],
            successful=[],
        ),
        [
            ({"type": "settled", "item": -2}, "process_data"),
            ({"type": "settled", "item": 1}, "process_data"),
            ({"type": "settled", "item": 3}, "process_data"),
            ({"type": "settled", "item": -4}, "process_data"),
            (
                {"type": "settled", "item": 5},
                "Completed",
                {"failed": [-2, -4], "successful": [1, 3, 5]},
            ),
        ],
    ),
    Case(
        "model-grid",
        "Select the best model across datasets",
        _CONCURRENT + "#L463-L490",
        "The flow maps two models over three datasets. Fixed scores replace random training results. The reducer tracks the leader until all six arrive.",
        _flow(
            "train_model",
            {"train_model": state(on={"scored": _score}), "Completed": state(type="final")},
            pending=[
                f"{dataset}/{kind}"
                for dataset in ("orders", "products", "customers")
                for kind in ("random_forest", "gradient_boosting")
            ],
            score=-1,
        ),
        [
            ({"type": "scored", "pair": "orders/random_forest", "score": 0.4}, "train_model"),
            ({"type": "scored", "pair": "products/random_forest", "score": 0.9}, "train_model"),
            ({"type": "scored", "pair": "orders/gradient_boosting", "score": 0.5}, "train_model"),
            (
                {"type": "scored", "pair": "customers/gradient_boosting", "score": 0.6},
                "train_model",
            ),
            ({"type": "scored", "pair": "products/gradient_boosting", "score": 0.7}, "train_model"),
            (
                {"type": "scored", "pair": "customers/random_forest", "score": 0.2},
                "Completed",
                {"best": "products/random_forest", "score": 0.9},
            ),
        ],
    ),
    Case(
        "cache-excludes-debug",
        "Reuse cached results across debug settings",
        _GUIDES + "cache-workflow-steps.mdx#L78-L99",
        "The cache key includes x and excludes the debug flag. Context holds one cached result for this trace.",
        _flow(
            "ready",
            {
                "ready": state(on={"call": _cached_add}),
                "Running": state(
                    on={
                        "computed": lambda s, enq: go(
                            "Completed",
                            context={
                                "cache": {str(s.context["x"]): s.context["x"] + 1},
                                "value": s.context["x"] + 1,
                            },
                        )
                    }
                ),
                "Completed": state(on={"call": _cached_add}),
                "Cached": state(on={"call": _cached_add}),
            },
            cache={},
        ),
        [
            ({"type": "call", "x": 1}, "Running"),
            ("computed", "Completed", {"value": 2}),
            ({"type": "call", "x": 1, "debug": True}, "Cached", {"value": 2}),
            ({"type": "call", "x": 1, "debug": False}, "Cached"),
        ],
    ),
    Case(
        "shirt-order",
        "Pause again after invalid input",
        _ADVANCED + "interactive.mdx#L303-L330",
        "A small green shirt is unavailable. The flow requests another selection after validation fails.",
        _flow(
            "Paused",
            {"Paused": state(on={"order": _shirt}), "Completed": state(type="final")},
            errors=0,
        ),
        [
            ({"type": "order", "size": "small", "color": "green"}, "Paused", {"errors": 1}),
            (
                {"type": "order", "size": "medium", "color": "green"},
                "Completed",
                {"size": "medium", "color": "green"},
            ),
        ],
    ),
    Case(
        "greeter-mailbox",
        "Wait for a greeter and exchange messages",
        _ADVANCED + "interactive.mdx#L699-L758",
        "The sender waits until the greeter runs, then awaits each response. The trace omits deployment, polling and persisted message keys.",
        _flow(
            "launch",
            {
                "launch": state(on={"running": go("prompt")}),
                "prompt": state(
                    on={
                        "name": lambda s, enq: (
                            go("exit" if s.event["name"] in ("q", "quit") else "await_reply")
                            if s.event["name"]
                            else None
                        )
                    }
                ),
                "await_reply": state(on={"greeting": go("prompt")}),
                "exit": state(type="final"),
            },
        ),
        [
            ("running", "prompt"),
            ({"type": "name", "name": ""}, "prompt"),
            ({"type": "name", "name": "Lee"}, "await_reply"),
            ("greeting", "prompt"),
            ({"type": "name", "name": "q"}, "exit"),
        ],
    ),
    Case(
        "quality-rollback",
        "Compensate a failed file quality check",
        _ADVANCED + "transactions.mdx#L42-L78",
        "A file with fewer than two lines fails validation. The rollback hook removes the staged file. The model tracks file existence in memory.",
        _flow(
            "write_file",
            {
                "write_file": state(on={"written": go("quality_test", context={"exists": True})}),
                "quality_test": state(
                    on={
                        "checked": lambda s, enq: go(
                            "del_file" if s.event["lines"] < 2 else "Committed"
                        )
                    }
                ),
                "del_file": state(on={"removed": go("RolledBack", context={"exists": False})}),
                "Committed": state(type="final"),
                "RolledBack": state(type="final"),
            },
        ),
        [
            ("written", "quality_test", {"exists": True}),
            ({"type": "checked", "lines": 1}, "del_file"),
            ("removed", "RolledBack", {"exists": False}),
        ],
    ),
    Case(
        "transaction-key",
        "Skip a committed download",
        _ADVANCED + "transactions.mdx#L274-L304",
        "A second run with the same transaction key exits early. A context flag substitutes for the persisted commit record.",
        _flow(
            "idle",
            {
                "idle": state(
                    on={
                        "run": lambda s, enq: go(
                            "skipped" if s.context["committed"] else "download_data"
                        )
                    }
                ),
                "download_data": state(on={"downloaded": go("write_data")}),
                "write_data": state(on={"written": go("idle", context={"committed": True})}),
                "skipped": state(type="final"),
            },
            committed=False,
        ),
        [
            ("run", "download_data"),
            ("downloaded", "write_data"),
            ("written", "idle", {"committed": True}),
            ("run", "skipped"),
        ],
    ),
    Case(
        "returned-states",
        "Propagate a failed task in returned states",
        _REPO + "docs/v3/concepts/states.mdx#L214-L231",
        "The flow returns both task states. One failure determines the flow outcome even though the second task completes.",
        _flow(
            "first",
            {
                "first": state(
                    on={"Failed": go("second", context={"failed": True}), "Completed": go("second")}
                ),
                "second": state(
                    on={
                        "Failed": go("Failed"),
                        "Completed": lambda s, enq: go(
                            "Failed" if s.context["failed"] else "Completed"
                        ),
                    }
                ),
                "Completed": state(type="final"),
                "Failed": state(type="final"),
            },
            failed=False,
        ),
        [("Failed", "second", {"failed": True}), ("Completed", "Failed")],
    ),
]
