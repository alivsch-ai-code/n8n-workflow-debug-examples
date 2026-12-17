#!/usr/bin/env python3
"""Validate workflow JSON files and their internal connection targets."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def validate(path: Path) -> list[str]:
    errors: list[str] = []
    try:
        workflow = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001 - report the parse failure
        return [f"{path.relative_to(ROOT)}: invalid JSON: {exc}"]

    nodes = workflow.get("nodes")
    if not isinstance(nodes, list) or not nodes:
        return [f"{path.relative_to(ROOT)}: missing nodes"]

    names = [node.get("name") for node in nodes]
    if len(names) != len(set(names)):
        errors.append(f"{path.relative_to(ROOT)}: duplicate node names")

    known = set(names)
    connections = workflow.get("connections", {})
    for source, outputs in connections.items():
        if source not in known:
            errors.append(f"{path.relative_to(ROOT)}: unknown source node {source!r}")
        for output in outputs.get("main", []):
            for target in output or []:
                if target.get("node") not in known:
                    errors.append(
                        f"{path.relative_to(ROOT)}: unknown target node {target.get('node')!r}"
                    )
    return errors


def main() -> int:
    files = sorted(ROOT.glob("examples/*/*.workflow.json"))
    if not files:
        print("No workflow files found", file=sys.stderr)
        return 1

    errors: list[str] = []
    for path in files:
        errors.extend(validate(path))

    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1

    print(f"Validated {len(files)} workflow files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
