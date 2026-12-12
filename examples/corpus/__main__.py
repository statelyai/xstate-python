"""Run the whole corpus or inspect a specific trace."""

import argparse
import ast
import json
from pathlib import Path

from . import COLLECTIONS


def index() -> str:
    lines = [
        "# Scenario index",
        "",
        "Run a case with `python -m examples.corpus GROUP/CASE` from the repository root. The first link opens the Python model. The second opens the source at the revision used for the port.",
    ]
    for group, cases in COLLECTIONS.items():
        filename = group.replace("-", "_") + ".py"
        tree = ast.parse(Path(__file__).with_name(filename).read_text(encoding="utf-8"))
        locations = {
            node.args[0].value: node.lineno
            for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "Case"
            and isinstance(node.args[0], ast.Constant)
        }
        lines.extend(["", f"## {group}", "", "| Case | Source | Steps |", "| --- | --- | ---: |"])
        for case in cases:
            lines.append(
                f"| [`{case.slug}`]({filename}#L{locations[case.slug]}) | [{case.title}]({case.source}) | {len(case.steps)} |"
            )
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="?", help="Group or group/case")
    parser.add_argument("--list", action="store_true", help="List case identifiers and titles")
    parser.add_argument(
        "--restore", action="store_true", help="Resume from a JSON checkpoint before each step"
    )
    parser.add_argument("--index", action="store_true", help="Print the Markdown index")
    args = parser.parse_args()
    if args.index:
        print(index(), end="")
        return
    count = steps = 0
    for group, cases in COLLECTIONS.items():
        for case in cases:
            name = f"{group}/{case.slug}"
            if args.target not in (None, group, name):
                continue
            count += 1
            if args.list:
                print(name, case.title)
                continue
            snapshots = list(case.trace(restore=args.restore))
            steps += len(case.steps)
            if args.target == name:
                print(case.title, case.source, case.notes, sep="\n")
                events = [None, *(step[0] for step in case.steps)]
                for event, snapshot in zip(events, snapshots, strict=True):
                    print(
                        json.dumps(
                            {
                                "event": event,
                                "value": snapshot.value,
                                "context": snapshot.context,
                                "status": snapshot.status,
                            },
                            ensure_ascii=False,
                        )
                    )
    if not count:
        parser.error(f"Unknown target {args.target!r}. Use --list to find cases.")
    if not args.list:
        print(f"Passed {count} scenarios, {steps} steps")


if __name__ == "__main__":
    main()
