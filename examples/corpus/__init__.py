"""XState Python ports of library examples and independent projects."""

from . import (
    automat,
    django_fsm,
    langgraph,
    prefect,
    python_statemachine,
    sismic,
    statesman,
    transitions,
    wild,
)

COLLECTIONS = {
    "transitions": transitions.CASES,
    "python-statemachine": python_statemachine.CASES,
    "sismic": sismic.CASES,
    "automat": automat.CASES,
    "statesman": statesman.CASES,
    "django-fsm": django_fsm.CASES,
    "prefect": prefect.CASES,
    "langgraph": langgraph.CASES,
    "wild": wild.CASES,
}
