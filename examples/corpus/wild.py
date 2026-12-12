"""Control-flow slices from independent Python projects. No external I/O."""

from xstate import Machine, state, transition

from .case import Case


def flow(initial, edges, **context):
    """Expand a flat, source-oriented transition table."""
    return Machine(
        {
            "context": context,
            "initial": initial,
            "states": {
                name: state(
                    on={
                        event: transition(result) if isinstance(result, str) else result
                        for event, result in on.items()
                    }
                )
                for name, on in edges.items()
            },
        }
    )


def observe(scope, enq):
    failures = scope.context["failures"] + 1
    return transition("open" if failures >= 2 else "closed", context={"failures": failures})


def probe(scope, enq):
    successes = scope.context["successes"] + 1
    return transition("closed" if successes >= 2 else "half-open", context={"successes": successes})


def retry(scope, enq):
    attempts = scope.context["attempts"]
    return transition("exhausted" if attempts >= 2 else "sleeping")


def poll(scope, enq):
    attempts = scope.context["attempts"] + 1
    result = scope.event["acceptor"]
    if result == "retry":
        result = "failure" if attempts >= 3 else "waiting"
    return transition(result, context={"attempts": attempts})


CASES = [
    Case(
        "twisted",
        "Twisted reconnect and restart",
        "https://github.com/twisted/twisted/blob/2fb7adb98a4bd2f704964eb76dacb284f3bf3c3c/src/twisted/application/_client_service.py#L323-L416",
        "The Automat client service can receive start during shutdown. Drive reconnection and disconnection callbacks explicitly.",
        flow(
            "Init",
            {
                "Init": {"start": "Connecting", "stop": "Stopped"},
                "Connecting": {"_connectionMade": "Connected", "_connectionFailed": "Waiting"},
                "Connected": {"_clientDisconnected": "Waiting", "stop": "Disconnecting"},
                "Waiting": {"_reconnect": "Connecting", "stop": "Stopped"},
                "Disconnecting": {"start": "Restarting", "_clientDisconnected": "Stopped"},
                "Restarting": {"_clientDisconnected": "Connecting"},
                "Stopped": {"start": "Connecting"},
            },
        ),
        [
            ("start", "Connecting"),
            ("_connectionFailed", "Waiting"),
            ("_reconnect", "Connecting"),
            ("_connectionMade", "Connected"),
            ("stop", "Disconnecting"),
            ("start", "Restarting"),
            ("_clientDisconnected", "Connecting"),
        ],
    ),
    Case(
        "oscar",
        "Django Oscar order and line statuses",
        "https://github.com/django-oscar/django-oscar/blob/4890ee2a01465c6a4cf0b69302081606b1ee9eac/sandbox/settings.py#L394-L407",
        "Translate the sandbox pipeline and its order-to-line cascade. A completed order ships the line.",
        flow(
            "Pending",
            {
                "Pending": {
                    "process": transition("Being processed", context={"line": "Being processed"}),
                    "cancel": transition("Cancelled", context={"line": "Cancelled"}),
                },
                "Being processed": {
                    "complete": transition("Complete", context={"line": "Shipped"}),
                    "cancel": transition("Cancelled", context={"line": "Cancelled"}),
                },
                "Complete": {},
                "Cancelled": {},
            },
        ),
        [
            ("complete", "Pending"),
            ("process", "Being processed"),
            ("complete", "Complete", {"line": "Shipped"}),
            ("cancel", "Complete"),
        ],
    ),
    Case(
        "h11",
        "h11 streaming request",
        "https://github.com/python-hyper/h11/blob/62c5068c971579d61fa1b55373390e12f25fd856/h11/_state.py#L196-L204",
        "Follow an HTTP/1 request with keep-alive enabled through explicit close. Omit upgrades and connection reuse.",
        flow(
            "IDLE",
            {
                "IDLE": {"Request": "SEND_BODY", "ConnectionClosed": "CLOSED"},
                "SEND_BODY": {"Data": "SEND_BODY", "EndOfMessage": "DONE"},
                "DONE": {"ConnectionClosed": "CLOSED"},
                "CLOSED": {"ConnectionClosed": "CLOSED"},
            },
        ),
        [
            ("Request", "SEND_BODY"),
            ("Data", "SEND_BODY"),
            ("Data", "SEND_BODY"),
            ("EndOfMessage", "DONE"),
            ("ConnectionClosed", "CLOSED"),
        ],
    ),
    Case(
        "h2",
        "HTTP/2 endpoint role",
        "https://github.com/python-hyper/h2/blob/a837277995ed2a1b0f58ae52114762509a29cac8/src/h2/connection.py#L131-L248",
        "SETTINGS leaves the role undecided. The direction of the first HEADERS selects it. Only the illustrated frame subset is modeled.",
        flow(
            "IDLE",
            {
                "IDLE": {
                    "SEND_SETTINGS": "IDLE",
                    "SEND_HEADERS": "CLIENT_OPEN",
                    "RECV_HEADERS": "SERVER_OPEN",
                },
                "CLIENT_OPEN": {"RECV_HEADERS": "CLIENT_OPEN", "RECV_GOAWAY": "CLOSED"},
                "SERVER_OPEN": {"SEND_HEADERS": "SERVER_OPEN", "SEND_GOAWAY": "CLOSED"},
                "CLOSED": {},
            },
        ),
        [
            ("SEND_SETTINGS", "IDLE"),
            ("SEND_HEADERS", "CLIENT_OPEN"),
            ("RECV_HEADERS", "CLIENT_OPEN"),
            ("RECV_GOAWAY", "CLOSED"),
        ],
    ),
    Case(
        "wsproto",
        "wsproto close handshake",
        "https://github.com/python-hyper/wsproto/blob/5e0685d0740ec30716897442f336de1118f5f40a/src/wsproto/connection.py#L92-L192",
        "Either peer can initiate closure. Distinguish sending a reply from initiating the handshake.",
        flow(
            "OPEN",
            {
                "OPEN": {"sendClose": "LOCAL_CLOSING", "receiveClose": "REMOTE_CLOSING"},
                "LOCAL_CLOSING": {"receiveClose": "CLOSED"},
                "REMOTE_CLOSING": {"sendClose": "CLOSED"},
                "CLOSED": {},
            },
        ),
        [("receiveClose", "REMOTE_CLOSING"), ("sendClose", "CLOSED")],
    ),
    Case(
        "websockets",
        "WebSocket shutdown after EOF",
        "https://github.com/python-websockets/websockets/blob/52b100c233e58fd063a744d3eb0ad642ed2c10cc/src/websockets/protocol.py#L640-L731",
        "Track a peer close frame, the local reply and eventual EOF. Frame parsing and transport shutdown are omitted.",
        flow(
            "OPEN",
            {
                "OPEN": {
                    "receiveClose": transition("CLOSING", context={"echo": True}),
                    "eof": "CLOSED",
                },
                "CLOSING": {"eof": "CLOSED"},
                "CLOSED": {},
            },
        ),
        [("receiveClose", "CLOSING", {"echo": True}), ("eof", "CLOSED")],
    ),
    Case(
        "starlette",
        "Starlette ASGI denial response",
        "https://github.com/Kludex/starlette/blob/3b1f01ec1e1900837158b08651377a41d25e9817/starlette/websockets.py#L68-L102",
        "Model the application side only. A streaming HTTP denial stays in RESPONSE until the last body chunk.",
        flow(
            "CONNECTING",
            {
                "CONNECTING": {
                    "websocket.accept": "CONNECTED",
                    "websocket.close": "DISCONNECTED",
                    "websocket.http.response.start": "RESPONSE",
                },
                "CONNECTED": {"websocket.send": "CONNECTED", "websocket.close": "DISCONNECTED"},
                "RESPONSE": {
                    "websocket.http.response.body": lambda s, enq: transition(
                        "RESPONSE" if s.event.get("more_body", False) else "DISCONNECTED"
                    )
                },
                "DISCONNECTED": {},
            },
        ),
        [
            ("websocket.http.response.start", "RESPONSE"),
            ({"type": "websocket.http.response.body", "more_body": True}, "RESPONSE"),
            ("websocket.http.response.body", "DISCONNECTED"),
        ],
    ),
    Case(
        "aioice",
        "ICE candidate pair retry",
        "https://github.com/aiortc/aioice/blob/72fb5d4383e1b991383ff8e89c76f220e17d298c/src/aioice/ice.py#L1016-L1151",
        "A triggered check puts a failed candidate back on the waiting list. Treat completed connectivity checks as input events.",
        flow(
            "FROZEN",
            {
                "FROZEN": {"trigger": "WAITING"},
                "WAITING": {"check": "IN_PROGRESS"},
                "IN_PROGRESS": {"failure": "FAILED", "success": "SUCCEEDED"},
                "FAILED": {"trigger": "WAITING"},
                "SUCCEEDED": {},
            },
        ),
        [
            ("trigger", "WAITING"),
            ("check", "IN_PROGRESS"),
            ("failure", "FAILED"),
            ("trigger", "WAITING"),
            ("check", "IN_PROGRESS"),
            ("success", "SUCCEEDED"),
        ],
    ),
    Case(
        "aiortc",
        "WebRTC offer and answer",
        "https://github.com/aiortc/aiortc/blob/e4fe0c627ccbd453886af5172a2220d4c0af7fbd/src/aiortc/rtcpeerconnection.py#L990-L1168",
        "Model signaling after successful description validation. Both local and remote offers can start a negotiation.",
        flow(
            "stable",
            {
                "stable": {"localOffer": "have-local-offer", "remoteOffer": "have-remote-offer"},
                "have-local-offer": {"remoteAnswer": "stable"},
                "have-remote-offer": {"localAnswer": "stable"},
            },
        ),
        [
            ("localOffer", "have-local-offer"),
            ("remoteAnswer", "stable"),
            ("remoteOffer", "have-remote-offer"),
            ("localAnswer", "stable"),
        ],
    ),
    Case(
        "mqtt",
        "Paho asynchronous connect",
        "https://github.com/eclipse-paho/paho.mqtt.python/blob/e3eab734a576e68c224f71b06e96368b17c205ff/src/paho/mqtt/client.py#L1509-L1684",
        "Follow an asynchronous connection attempt through a socket failure. State names omit the MQTT_CS prefix.",
        flow(
            "NEW",
            {
                "NEW": {"connect_async": "CONNECT_ASYNC"},
                "CONNECT_ASYNC": {"reconnect": "CONNECTING"},
                "CONNECTING": {"socketFailure": "CONNECTION_LOST"},
                "CONNECTION_LOST": {"reconnect": "CONNECTING"},
            },
        ),
        [
            ("connect_async", "CONNECT_ASYNC"),
            ("reconnect", "CONNECTING"),
            ("socketFailure", "CONNECTION_LOST"),
            ("reconnect", "CONNECTING"),
        ],
    ),
    Case(
        "asyncpg",
        "PostgreSQL transaction failure",
        "https://github.com/MagicStack/asyncpg/blob/13b01910da3fe01b8241c31cc86eccb1301a2d39/asyncpg/transaction.py#L137-L211",
        "Use database command results as events. Failed commit enters FAILED instead of a successful terminal state.",
        flow(
            "NEW",
            {
                "NEW": {"started": "STARTED", "startFailed": "FAILED"},
                "STARTED": {
                    "commit": "COMMITTED",
                    "rollback": "ROLLEDBACK",
                    "commitFailed": "FAILED",
                    "rollbackFailed": "FAILED",
                },
                "COMMITTED": {},
                "ROLLEDBACK": {},
                "FAILED": {},
            },
        ),
        [("started", "STARTED"), ("commitFailed", "FAILED")],
    ),
    Case(
        "sqlalchemy",
        "SQLAlchemy session transaction",
        "https://github.com/sqlalchemy/sqlalchemy/blob/c3c8a1f40d787ae9e693de7130454f491589daf9/lib/sqlalchemy/orm/session.py#L1398-L1524",
        "Trace the internal phases of an outer transaction. Commit and rollback record their outcome before automatic close.",
        Machine(
            {
                "initial": "ACTIVE",
                "states": {
                    "ACTIVE": state(
                        on={"prepare": transition("PREPARED"), "rollback": transition("DEACTIVE")}
                    ),
                    "PREPARED": state(
                        on={"commit": transition("COMMITTED"), "rollback": transition("DEACTIVE")}
                    ),
                    "COMMITTED": state(
                        always=transition("CLOSED", context={"outcome": "committed"})
                    ),
                    "DEACTIVE": state(
                        always=transition("CLOSED", context={"outcome": "rolled back"})
                    ),
                    "CLOSED": state(type="final"),
                },
            }
        ),
        [("prepare", "PREPARED"), ("commit", "CLOSED", {"outcome": "committed"})],
    ),
    Case(
        "rq",
        "Redis Queue deferred retry",
        "https://github.com/rq/rq/blob/b157f6d24f1126406f5d04e69e08650a9bfbc80c/rq/job.py#L1511-L1758",
        "Drive the worker and retry scheduler explicitly. Omit Redis transactions, cleanup and callbacks.",
        flow(
            "queued",
            {
                "queued": {"prepare_for_execution": "started"},
                "started": {"success": "finished", "retryLater": "scheduled"},
                "scheduled": {"enqueue": "queued"},
                "finished": {},
            },
        ),
        [
            ("prepare_for_execution", "started"),
            ("retryLater", "scheduled"),
            ("enqueue", "queued"),
            ("prepare_for_execution", "started"),
            ("success", "finished"),
        ],
    ),
    Case(
        "celery",
        "Celery out-of-order task events",
        "https://github.com/celery/celery/blob/72e1579830b3a475ae17a9109dab4a6fbb095adb/celery/events/state.py#L268-L339",
        "Project the task event precedence rule. Late receipt preserves STARTED, while RETRY allows another receipt. Metadata merges are omitted.",
        flow(
            "PENDING",
            {
                "PENDING": {"received": "RECEIVED"},
                "RECEIVED": {"started": "STARTED"},
                "STARTED": {"received": "STARTED", "retried": "RETRY", "succeeded": "SUCCESS"},
                "RETRY": {"received": "RECEIVED"},
                "SUCCESS": {"started": "SUCCESS"},
            },
        ),
        [
            ("received", "RECEIVED"),
            ("started", "STARTED"),
            ("received", "STARTED"),
            ("retried", "RETRY"),
            ("received", "RECEIVED"),
            ("started", "STARTED"),
            ("succeeded", "SUCCESS"),
            ("started", "SUCCESS"),
        ],
    ),
    Case(
        "circuitbreaker",
        "Circuit breaker failure threshold",
        "https://github.com/fabfuel/circuitbreaker/blob/2593c9a619dfa167e5aebc526a425768b80a2367/circuitbreaker.py#L218-L253",
        "Set the threshold to two consecutive failures. A clock event stands in for checking the recovery deadline.",
        flow(
            "closed",
            {
                "closed": {"failure": observe, "success": transition(context={"failures": 0})},
                "open": {"elapsed": "half_open"},
                "half_open": {
                    "failure": observe,
                    "success": transition("closed", context={"failures": 0}),
                },
            },
            failures=0,
        ),
        [
            ("failure", "closed"),
            ("success", "closed", {"failures": 0}),
            ("failure", "closed"),
            ("failure", "open"),
            ("elapsed", "half_open"),
            ("success", "closed", {"failures": 0}),
        ],
    ),
    Case(
        "pybreaker",
        "PyBreaker recovery threshold",
        "https://github.com/danielfm/pybreaker/blob/2b0b965fcfc7705ca9a776c614ea6cb3ec3fe783/src/pybreaker/__init__.py#L818-L898",
        "Begin with an open circuit. Require two successful half-open probes and reset the streak on failure.",
        flow(
            "open",
            {
                "open": {"probeAfterTimeout": "half-open"},
                "half-open": {
                    "success": probe,
                    "failure": transition("open", context={"successes": 0}),
                },
                "closed": {},
            },
            successes=0,
        ),
        [
            ("probeAfterTimeout", "half-open"),
            ("success", "half-open"),
            ("failure", "open"),
            ("probeAfterTimeout", "half-open"),
            ("success", "half-open"),
            ("success", "closed"),
        ],
    ),
    Case(
        "botocore",
        "Botocore waiter budget",
        "https://github.com/boto/botocore/blob/6fef750439c40925c6eb527933ebfa1def1fbf05/botocore/waiter.py#L338-L394",
        "Pass in the matched acceptor state. Success on the last allowed attempt wins over exhaustion.",
        flow("waiting", {"waiting": {"poll": poll}, "success": {}, "failure": {}}, attempts=0),
        [
            ({"type": "poll", "acceptor": "retry"}, "waiting"),
            ({"type": "poll", "acceptor": "retry"}, "waiting"),
            ({"type": "poll", "acceptor": "success"}, "success", {"attempts": 3}),
        ],
    ),
    Case(
        "tenacity",
        "Tenacity retry loop",
        "https://github.com/jd/tenacity/blob/72a0d432ffbd14ef7f5d8d41798a3c296db53cfd/tenacity/__init__.py#L423-L509",
        "Name the attempt and sleep phases of the iterator. Use a two-attempt stop policy and deliver the wakeup explicitly.",
        flow(
            "attempt",
            {
                "attempt": {"retryable": retry, "return": "done"},
                "sleeping": {
                    "wake": lambda s, enq: transition(
                        "attempt", context={"attempts": s.context["attempts"] + 1}
                    )
                },
                "done": {},
                "exhausted": {},
            },
            attempts=1,
        ),
        [
            ("retryable", "sleeping"),
            ("wake", "attempt", {"attempts": 2}),
            ("retryable", "exhausted"),
        ],
    ),
    Case(
        "httpx",
        "HTTPX raw response consumption",
        "https://github.com/encode/httpx/blob/e347fb5e93b91f7cf63a575f595f33db8d90fe20/httpx/_models.py#L928-L973",
        "Represent the consumed and closed flags as phases. A repeated iteration records the stream error in context.",
        flow(
            "unread",
            {
                "unread": {"iter_raw": "consuming", "close": "closed"},
                "consuming": {
                    "iter_raw": transition(context={"error": "StreamConsumed"}),
                    "chunk": "consuming",
                    "exhausted": "consumed",
                },
                "consumed": {"iter_raw": transition(context={"error": "StreamConsumed"})},
                "closed": {"iter_raw": transition(context={"error": "StreamClosed"})},
            },
        ),
        [
            ("iter_raw", "consuming"),
            ("iter_raw", "consuming", {"error": "StreamConsumed"}),
            ("chunk", "consuming"),
            ("exhausted", "consumed"),
            ("iter_raw", "consumed", {"error": "StreamConsumed"}),
        ],
    ),
    Case(
        "anyio",
        "AnyIO drain after last sender closes",
        "https://github.com/agronholm/anyio/blob/ab0a88f80c7cb4c0e55b7c30ecb8f998b16f3f75/src/anyio/streams/memory.py#L92-L114",
        "Start with one buffered item. A receiver can retrieve it after the send side closes. The next receive sees EndOfStream.",
        flow(
            "buffered",
            {
                "buffered": {"closeSender": "draining"},
                "draining": {"receive": transition("empty", context={"received": "last"})},
                "empty": {"receive": transition("ended", context={"error": "EndOfStream"})},
                "ended": {},
            },
        ),
        [
            ("closeSender", "draining"),
            ("receive", "empty", {"received": "last"}),
            ("receive", "ended", {"error": "EndOfStream"}),
        ],
    ),
]
