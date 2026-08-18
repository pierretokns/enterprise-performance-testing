#!/usr/bin/env python3
"""Validate the minimal shape of a machine-readable performance result."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any


def number(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be numeric")
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    return float(value)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("result", type=Path)
    parser.add_argument("--max-failures", type=int, default=0)
    args = parser.parse_args()

    try:
        document = json.loads(args.result.read_text())
        if not isinstance(document, dict):
            raise ValueError("top-level result must be an object")
        failures = int(number(document.get("failures"), "failures"))
        successes = int(number(document.get("successes"), "successes"))
        elapsed = number(document.get("elapsed_ms"), "elapsed_ms")
        if failures < 0 or successes < 0 or elapsed < 0:
            raise ValueError("counts and elapsed_ms must be non-negative")
        if failures > args.max_failures:
            raise ValueError(f"failures={failures} exceeds --max-failures={args.max_failures}")
        if successes == 0 and failures == 0:
            raise ValueError("result contains no completed observations")
    except (OSError, ValueError, TypeError, json.JSONDecodeError) as exc:
        print(f"invalid performance result: {exc}", file=sys.stderr)
        return 1

    total = successes + failures
    rate = failures / total if total else 0.0
    print(json.dumps({"successes": successes, "failures": failures, "failure_rate": rate, "elapsed_ms": elapsed}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
