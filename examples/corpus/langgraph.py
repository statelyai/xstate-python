"""Model LangGraph notebook branches with deterministic node results."""

from xstate import Machine, state
from xstate import transition as go

from .case import Case

_REPO = "https://github.com/langchain-ai/langgraph/blob/"
_RAG = _REPO + "288f4046d72b2af31b1c5a9b3b8f5ce6a97ed0db/examples/rag/"
_TUTORIALS = _REPO + "23961cff61a42b52525f3b20b4094d8d2fba1744/docs/docs/tutorials/"


def _graph(start, edges, **context):
    """Represent the node awaiting a result as the active state."""
    nodes = {
        node: state(
            on={
                event: go(target) if isinstance(target, str) else target
                for event, target in routes.items()
            }
        )
        for node, routes in edges.items()
    }
    nodes["END"] = state(type="final")
    return Machine({"initial": start, "context": context, "states": nodes})


def _check_code(scope, enq):
    attempt = scope.context["iterations"] + 1
    passed = scope.event["passed"]
    return go(
        "END" if passed or attempt == 3 else "generate",
        context={"iterations": attempt, "passed": passed},
    )


def _build_tree(scope, enq):
    result = scope.event
    return go(
        "END" if result["solved"] or result["height"] > 5 else "expand",
        context={"height": result["height"]},
    )


def _prune(scope, enq):
    depth = scope.context["depth"] + 1
    best = max(scope.event["scores"])
    return go(
        "END" if best >= 0.9 or depth >= 10 else "expand", context={"depth": depth, "best": best}
    )


def _handoff(other):
    def switch(scope, enq):
        message = scope.event["text"]
        return go("END" if "FINAL ANSWER" in message else other, context={"last": message})

    return switch


def _record_result(scope, enq):
    results = [*scope.context["results"], scope.event["result"]]
    return go(
        "solve" if len(results) == scope.context["steps"] else "tool", context={"results": results}
    )


def _revise(scope, enq):
    revisions = scope.context["revisions"] + 1
    return go(
        "review_taxonomy" if revisions >= scope.context["batches"] else "update_taxonomy",
        context={"revisions": revisions},
    )


def _message(next_node, *, limit=None):
    def append(scope, enq):
        count = scope.context["messages"] + 1
        finish = limit is not None and count > limit
        return go("END" if finish else next_node, context={"messages": count})

    return append


def _chat(scope, enq):
    messages = scope.context["messages"] + 1
    return go(
        "END" if messages > 6 or scope.event["text"] == "FINISHED" else "chat_bot",
        context={"messages": messages},
    )


def _validate(scope, enq):
    if scope.event["attempt"] > 3:
        return go("END", context={"error": "attempts exhausted"})
    return go("finalizer" if scope.event["valid"] else "fallback")


def _save(field, target):
    return lambda scope, enq: go(target, context={field: scope.event["value"]})


_BROWSER_TOOLS = ("Click", "Type", "Scroll", "Wait", "GoBack", "Google")

CASES = [
    Case(
        "adaptive-rag",
        "Route a question and grade generated answers",
        _RAG + "langgraph_adaptive_rag.ipynb#L746-L781",
        "A routing decision starts with search or retrieval. Unsupported answers retry generation. Unhelpful answers send the question through rewriting and retrieval.",
        _graph(
            "route_question",
            {
                "route_question": {"web_search": "web_search", "vectorstore": "retrieve"},
                "web_search": {"results": "generate"},
                "retrieve": {"results": "grade_documents"},
                "grade_documents": {"relevant": "generate", "empty": "transform_query"},
                "transform_query": {"rewritten": "retrieve"},
                "generate": {
                    "not supported": "generate",
                    "not useful": "transform_query",
                    "useful": "END",
                },
            },
        ),
        [
            ("web_search", "web_search"),
            ("results", "generate"),
            ("not supported", "generate"),
            ("not useful", "transform_query"),
            ("rewritten", "retrieve"),
            ("results", "grade_documents"),
            ("relevant", "generate"),
            ("useful", "END"),
        ],
    ),
    Case(
        "agentic-rag",
        "Let an agent decide whether to retrieve",
        _RAG + "langgraph_agentic_rag.ipynb#L417-L444",
        "The agent can respond directly or request documents. A poor match sends a rewritten question to the agent for another decision.",
        _graph(
            "agent",
            {
                "agent": {"tools": "retrieve", "direct": "END"},
                "retrieve": {"relevant": "generate", "irrelevant": "rewrite"},
                "rewrite": {"rewritten": "agent"},
                "generate": {"answer": "END"},
            },
        ),
        [
            ("tools", "retrieve"),
            ("irrelevant", "rewrite"),
            ("rewritten", "agent"),
            ("tools", "retrieve"),
            ("relevant", "generate"),
            ("answer", "END"),
        ],
    ),
    Case(
        "corrective-rag",
        "Supplement weak documents with a web search",
        _RAG + "langgraph_crag.ipynb#L531-L543",
        "The document grader can request a query transformation. Web results then go directly into generation.",
        _graph(
            "retrieve",
            {
                "retrieve": {"retrieved": "grade_documents"},
                "grade_documents": {"sufficient": "generate", "search": "transform_query"},
                "transform_query": {"rewritten": "web_search_node"},
                "web_search_node": {"results": "generate"},
                "generate": {"answer": "END"},
            },
        ),
        [
            ("retrieved", "grade_documents"),
            ("search", "transform_query"),
            ("rewritten", "web_search_node"),
            ("results", "generate"),
            ("answer", "END"),
        ],
    ),
    Case(
        "plan-execute",
        "Revise a plan after each step",
        _TUTORIALS + "plan-and-execute/plan-and-execute.ipynb#L382-L446",
        "The agent appends completed work. The replanner supplies another step or a final response. Events represent planner and agent results.",
        _graph(
            "planner",
            {
                "planner": {"plan": _save("plan", "agent")},
                "agent": {
                    "finished": lambda s, enq: go(
                        "replan",
                        context={"past_steps": [*s.context["past_steps"], s.event["step"]]},
                    )
                },
                "replan": {"plan": _save("plan", "agent"), "response": _save("response", "END")},
            },
            past_steps=[],
        ),
        [
            ({"type": "plan", "value": ["find", "read"]}, "agent"),
            ({"type": "finished", "step": "find"}, "replan"),
            ({"type": "plan", "value": ["verify"]}, "agent", {"plan": ["verify"]}),
            ({"type": "finished", "step": "verify"}, "replan", {"past_steps": ["find", "verify"]}),
            ({"type": "response", "value": "checked"}, "END", {"response": "checked"}),
        ],
    ),
    Case(
        "rewoo",
        "Collect tool evidence before solving",
        _TUTORIALS + "rewoo/rewoo.ipynb#L360-L421",
        "ReWOO plans once, then processes tasks until none remain. An ordered result list replaces the notebook's evidence substitutions.",
        _graph(
            "plan",
            {
                "plan": {"planned": _save("steps", "tool")},
                "tool": {"evidence": _record_result},
                "solve": {"answer": "END"},
            },
            results=[],
        ),
        [
            ({"type": "planned", "value": 2}, "tool"),
            ({"type": "evidence", "result": "first"}, "tool"),
            ({"type": "evidence", "result": "second"}, "solve", {"results": ["first", "second"]}),
            ("answer", "END"),
        ],
    ),
    Case(
        "llm-compiler",
        "Replan when the joiner requests more work",
        _TUTORIALS + "llm-compiler/LLMCompiler.ipynb#L1154-L1174",
        "A joiner returns a final AI message or a request to plan again. Each scheduled batch appears as one event.",
        _graph(
            "plan_and_schedule",
            {
                "plan_and_schedule": {"batch.finished": "join"},
                "join": {"ai": "END", "replan": "plan_and_schedule"},
            },
        ),
        [
            ("batch.finished", "join"),
            ("replan", "plan_and_schedule"),
            ("batch.finished", "join"),
            ("ai", "END"),
        ],
    ),
    Case(
        "code-check",
        "Stop code generation after three attempts",
        _TUTORIALS + "code_assistant/langgraph_code_assistant.ipynb#L398-L592",
        "The tutorial disables reflection by default. Each check reports success or failure without running generated code. The third failure ends the loop.",
        _graph(
            "generate",
            {"generate": {"generated": "check_code"}, "check_code": {"check": _check_code}},
            iterations=0,
        ),
        [
            ("generated", "check_code"),
            ({"type": "check", "passed": False}, "generate", {"iterations": 1}),
            ("generated", "check_code"),
            ({"type": "check", "passed": False}, "generate", {"iterations": 2}),
            ("generated", "check_code"),
            ({"type": "check", "passed": False}, "END", {"iterations": 3, "passed": False}),
        ],
    ),
    Case(
        "usaco-repair",
        "Reuse retrieved examples after a failed solution",
        _TUTORIALS + "usaco/usaco.ipynb#L1037-L1053",
        "The solver revises an unsuccessful program without repeating drafting or retrieval. Evaluation events stand in for the test runner.",
        _graph(
            "draft",
            {
                "draft": {"drafted": "retrieve"},
                "retrieve": {"examples": "solve"},
                "solve": {"solution": "evaluate"},
                "evaluate": {"success": "END", "failure": "solve"},
            },
        ),
        [
            ("drafted", "retrieve"),
            ("examples", "solve"),
            ("solution", "evaluate"),
            ("failure", "solve"),
            ("solution", "evaluate"),
            ("success", "END"),
        ],
    ),
    Case(
        "collaboration",
        "Pass work between a researcher and a chart generator",
        _TUTORIALS + "multi_agent/multi-agent-collaboration.ipynb#L182-L270",
        "The agents alternate until either response includes the final-answer marker. Context retains the last message.",
        _graph(
            "researcher",
            {
                "researcher": {"message": _handoff("chart_generator")},
                "chart_generator": {"message": _handoff("researcher")},
            },
        ),
        [
            ({"type": "message", "text": "table"}, "chart_generator"),
            ({"type": "message", "text": "need units"}, "researcher"),
            ({"type": "message", "text": "seconds"}, "chart_generator"),
            (
                {"type": "message", "text": "FINAL ANSWER: chart"},
                "END",
                {"last": "FINAL ANSWER: chart"},
            ),
        ],
    ),
    Case(
        "hotel-assistant",
        "Delegate a hotel request and return control",
        _TUTORIALS + "customer-support/customer-support.ipynb#L3671-L3820",
        "This slice follows the hotel skill. Tool categories arrive as events. The trace omits the other skills, interrupts and booking APIs.",
        _graph(
            "primary_assistant",
            {
                "primary_assistant": {"hotel": "enter_book_hotel", "answer": "END"},
                "enter_book_hotel": {"entered": "book_hotel"},
                "book_hotel": {
                    "safe": "book_hotel_safe_tools",
                    "sensitive": "book_hotel_sensitive_tools",
                    "escalate": "leave_skill",
                    "answer": "END",
                },
                "book_hotel_safe_tools": {"result": "book_hotel"},
                "book_hotel_sensitive_tools": {"result": "book_hotel"},
                "leave_skill": {"returned": "primary_assistant"},
            },
        ),
        [
            ("hotel", "enter_book_hotel"),
            ("entered", "book_hotel"),
            ("safe", "book_hotel_safe_tools"),
            ("result", "book_hotel"),
            ("escalate", "leave_skill"),
            ("returned", "primary_assistant"),
            ("answer", "END"),
        ],
    ),
    Case(
        "web-voyager",
        "Update the browser scratchpad after a tool call",
        _TUTORIALS + "web-navigation/web_voyager.ipynb#L660-L698",
        "A retry returns to the agent without a tool. Each successful action contributes an observation to the scratchpad. No browser runs.",
        _graph(
            "agent",
            {
                "agent": {
                    **{name: name for name in _BROWSER_TOOLS},
                    "retry": "agent",
                    "ANSWER": "END",
                },
                **{
                    name: {"observation": _save("observation", "update_scratchpad")}
                    for name in _BROWSER_TOOLS
                },
                "update_scratchpad": {
                    "update": lambda s, enq: go(
                        "agent",
                        context={
                            "scratchpad": [*s.context["scratchpad"], s.context["observation"]]
                        },
                    )
                },
            },
            scratchpad=[],
        ),
        [
            ("retry", "agent"),
            ("Scroll", "Scroll"),
            ({"type": "observation", "value": "footer"}, "update_scratchpad"),
            ("update", "agent", {"scratchpad": ["footer"]}),
            ("ANSWER", "END"),
        ],
    ),
    Case(
        "prompt-gathering",
        "Generate a prompt after gathering requirements",
        _TUTORIALS + "chatbots/information-gather-prompting.ipynb#L232-L291",
        "The last message determines whether to gather more information, stop, or add a tool response and generate the prompt.",
        _graph(
            "info",
            {
                "info": {"human": "info", "assistant": "END", "tool_call": "add_tool_message"},
                "add_tool_message": {"ack": "prompt"},
                "prompt": {"generated": "END"},
            },
        ),
        [
            ("human", "info"),
            ("tool_call", "add_tool_message"),
            ("ack", "prompt"),
            ("generated", "END"),
        ],
    ),
    Case(
        "extraction-repair",
        "Repair invalid structured output",
        _TUTORIALS + "extraction/retries.ipynb#L283-L314",
        "A validation error sends the proposed values to a fallback model. The trace supplies attempt numbers. An exhausted budget becomes a terminal error field.",
        _graph(
            "count_messages",
            {
                "count_messages": {"counted": "llm"},
                "llm": {"tool_call": "validator", "no_call": "END"},
                "validator": {"validated": _validate},
                "fallback": {"corrected": "validator"},
                "finalizer": {"merged": "END"},
            },
        ),
        [
            ("counted", "llm"),
            ("tool_call", "validator"),
            ({"type": "validated", "attempt": 1, "valid": False}, "fallback"),
            ("corrected", "validator"),
            ({"type": "validated", "attempt": 2, "valid": True}, "finalizer"),
            ("merged", "END"),
        ],
    ),
    Case(
        "simulated-customer",
        "End a simulated conversation",
        _TUTORIALS + "chatbot-simulation-evaluation/agent-simulation-evaluation.ipynb#L312-L366",
        "A simulated user can finish the exchange explicitly. Otherwise the conversation stops after more than six messages.",
        _graph(
            "chat_bot",
            {"chat_bot": {"reply": _message("user")}, "user": {"message": _chat}},
            messages=0,
        ),
        [
            ("reply", "user"),
            ({"type": "message", "text": "clarify"}, "chat_bot"),
            ("reply", "user"),
            ({"type": "message", "text": "FINISHED"}, "END", {"messages": 4}),
        ],
    ),
    Case(
        "reflection",
        "Alternate generation with critique",
        _TUTORIALS + "reflection/reflection.ipynb#L348-L365",
        "Each generation and critique contributes a message. The generator checks the length after writing its answer. The trace starts with one user message.",
        _graph(
            "generate",
            {
                "generate": {"draft": _message("reflect", limit=6)},
                "reflect": {"critique": _message("generate")},
            },
            messages=1,
        ),
        [
            ("draft", "reflect"),
            ("critique", "generate"),
            ("draft", "reflect"),
            ("critique", "generate"),
            ("draft", "reflect", {"messages": 6}),
            ("critique", "generate"),
            ("draft", "END", {"messages": 8}),
        ],
    ),
    Case(
        "reflexion",
        "Revise a draft with tool evidence",
        _TUTORIALS + "reflexion/reflexion.ipynb#L424-L459",
        "The revision step counts trailing tool and AI messages. This trace assumes one message per node and no interleaved user messages.",
        _graph(
            "draft",
            {
                "draft": {"written": _message("execute_tools")},
                "execute_tools": {"result": _message("revise")},
                "revise": {"revision": _message("execute_tools", limit=5)},
            },
            messages=0,
        ),
        [
            ("written", "execute_tools"),
            ("result", "revise"),
            ("revision", "execute_tools"),
            ("result", "revise"),
            ("revision", "execute_tools", {"messages": 5}),
            ("result", "revise"),
            ("revision", "END", {"messages": 7}),
        ],
    ),
    Case(
        "self-discover",
        "Adapt reasoning modules to a task",
        _TUTORIALS + "self-discover/self-discover.ipynb#L181-L221",
        "Four ordered transformations populate distinct state fields. Events supply short stand-ins for model outputs.",
        _graph(
            "select",
            {
                "select": {"selected": _save("selected_modules", "adapt")},
                "adapt": {"adapted": _save("adapted_modules", "structure")},
                "structure": {"structured": _save("reasoning_structure", "reason")},
                "reason": {"solved": _save("answer", "END")},
            },
        ),
        [
            ({"type": "selected", "value": "count"}, "adapt"),
            ({"type": "adapted", "value": "count pairs"}, "structure"),
            ({"type": "structured", "value": "group by two"}, "reason"),
            (
                {"type": "solved", "value": "four"},
                "END",
                {"answer": "four", "selected_modules": "count"},
            ),
        ],
    ),
    Case(
        "taxonomy",
        "Revise a taxonomy across minibatches",
        _TUTORIALS + "tnt-llm/tnt-llm.ipynb#L495-L521",
        "The initial taxonomy contributes one cluster revision. The reviewer starts once revisions cover the minibatches. Context keeps counts instead of documents.",
        _graph(
            "summarize",
            {
                "summarize": {"summaries": "get_minibatches"},
                "get_minibatches": {"split": _save("batches", "generate_taxonomy")},
                "generate_taxonomy": {"generated": go("update_taxonomy", context={"revisions": 1})},
                "update_taxonomy": {"updated": _revise},
                "review_taxonomy": {"reviewed": "END"},
            },
        ),
        [
            ("summaries", "get_minibatches"),
            ({"type": "split", "value": 3}, "generate_taxonomy"),
            ("generated", "update_taxonomy"),
            ("updated", "update_taxonomy", {"revisions": 2}),
            ("updated", "review_taxonomy", {"revisions": 3}),
            ("reviewed", "END"),
        ],
    ),
    Case(
        "language-tree-search",
        "Bound expansion by solution status and height",
        _TUTORIALS + "lats/lats.ipynb#L686-L713",
        "Both the first candidate and subsequent expansions check the root. The trace supplies height and solution status instead of expanding a live tree.",
        _graph("start", {"start": {"root": _build_tree}, "expand": {"root": _build_tree}}),
        [
            ({"type": "root", "solved": False, "height": 1}, "expand"),
            ({"type": "root", "solved": False, "height": 5}, "expand"),
            ({"type": "root", "solved": False, "height": 6}, "END", {"height": 6}),
        ],
    ),
    Case(
        "tree-of-thoughts",
        "Prune low-scoring candidates",
        _TUTORIALS + "tot/tot.ipynb#L324-L416",
        "The best score or depth bound stops expansion. A single event supplies each round of ranked scores in place of parallel candidate execution.",
        _graph(
            "expand",
            {
                "expand": {"expanded": "score"},
                "score": {"scored": "prune"},
                "prune": {"ranked": _prune},
            },
            depth=0,
        ),
        [
            ("expanded", "score"),
            ("scored", "prune"),
            ({"type": "ranked", "scores": [0.6, 0.2]}, "expand", {"depth": 1}),
            ("expanded", "score"),
            ("scored", "prune"),
            ({"type": "ranked", "scores": [0.95, 0.8]}, "END", {"depth": 2, "best": 0.95}),
        ],
    ),
]
