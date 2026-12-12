import re
from dataclasses import replace
from pathlib import Path

import pytest

from examples.comparison import EXPECTED, xstate_review
from examples.corpus import COLLECTIONS
from examples.corpus.__main__ import index


@pytest.mark.parametrize(
    "case",
    [
        pytest.param(case, id=f"{group}/{case.slug}")
        for group, cases in COLLECTIONS.items()
        for case in cases
    ],
)
def test_scenario(case):
    assert case.title and case.notes and case.steps
    assert re.fullmatch(
        r"https://github.com/[^/]+/[^/]+/blob/[0-9a-f]{40}/[^#]+#L\d+(-L\d+)?", case.source
    )
    assert all(len(step) in (2, 3) for step in case.steps)
    trace = list(case.trace())
    assert all(snapshot.status != "error" for snapshot in trace)
    assert list(case.trace(restore=True)) == trace


def test_collections():
    for group, cases in COLLECTIONS.items():
        assert len({c.slug for c in cases}) == len(cases)
        assert len({c.source for c in cases}) >= 15, group
    assert len({case.source.split("/blob/")[0] for case in COLLECTIONS["wild"]}) >= 20
    assert list(xstate_review()) == EXPECTED


def test_bad_expectation_fails_at_the_first_event():
    case = COLLECTIONS["automat"][0]
    with pytest.raises(AssertionError, match="step 1"):
        replace(case, steps=[("start", "invalid")]).run()


def test_index_is_current():
    path = Path(__file__).parents[1] / "examples/corpus/INDEX.md"
    assert index() == path.read_text(encoding="utf-8"), (
        "Regenerate with python -m examples.corpus --index > examples/corpus/INDEX.md"
    )
