"""JSON Lines command-line interface."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any, TextIO

from menzarath.adapters import structure_from_mapping
from menzarath.construction import Candidate, select_minimal
from menzarath.menzerath import Observation, fit_power_law
from menzarath.results import to_json


def dispatch(request: dict[str, Any]) -> dict[str, Any]:
    """Dispatch one JSON request and return one result mapping."""
    operation = request.get("op")

    if operation == "analyze":
        if "structure" not in request:
            raise ValueError("analyze requires a structure field")

        structure = structure_from_mapping(request["structure"])

        from menzarath.analysis import analyze

        return {
            "ok": True,
            "op": operation,
            "result": analyze(structure),
        }

    if operation == "fit_power_law":
        raw_observations = request.get("observations")

        if not isinstance(raw_observations, list):
            raise TypeError("observations must be a list")

        observations = []

        for item in raw_observations:
            if not isinstance(item, dict):
                raise TypeError("each observation must be an object")

            if (
                "construct_size" not in item
                or "mean_constituent_size" not in item
            ):
                raise ValueError(
                    "each observation requires construct_size "
                    "and mean_constituent_size"
                )

            observations.append(
                Observation(
                    construct_size=item["construct_size"],
                    mean_constituent_size=item["mean_constituent_size"],
                )
            )

        return {
            "ok": True,
            "op": operation,
            "result": fit_power_law(observations),
        }

    if operation == "select_minimal":
        source_identifier = request.get("source_identifier")
        raw_candidates = request.get("candidates")

        if not isinstance(raw_candidates, list):
            raise TypeError("candidates must be a list")

        candidates = []

        for item in raw_candidates:
            if not isinstance(item, dict):
                raise TypeError("each candidate must be an object")

            required = (
                "identifier",
                "expression",
                "size",
                "size_unit",
                "preservation_score",
                "source_identifier",
            )

            missing = [
                key for key in required
                if key not in item
            ]

            if missing:
                raise ValueError(
                    "candidate is missing fields: "
                    + ", ".join(missing)
                )

            candidates.append(Candidate(**{
                key: item[key]
                for key in required
            }))

        result = select_minimal(
            source_identifier=source_identifier,
            candidates=candidates,
            preservation_threshold=request.get(
                "preservation_threshold",
                1.0,
            ),
            size_unit=request.get("size_unit"),
        )

        return {
            "ok": True,
            "op": operation,
            "result": result,
        }

    raise ValueError(f"unsupported operation: {operation!r}")


def process_line(line: str) -> str:
    """Process one JSON line, returning one JSON response line."""
    try:
        request = json.loads(line)

        if not isinstance(request, dict):
            raise TypeError("request must be a JSON object")

        response = dispatch(request)

        return to_json(response)

    except Exception as exc:
        return to_json({
            "ok": False,
            "error": {
                "type": type(exc).__name__,
                "message": str(exc),
            },
        })


def run_jsonl(
    input_stream: TextIO = sys.stdin,
    output_stream: TextIO = sys.stdout,
) -> int:
    """Read and process JSON Lines until EOF."""
    for line in input_stream:
        if not line.strip():
            continue

        output_stream.write(process_line(line))
        output_stream.write("\n")
        output_stream.flush()

    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="menzarath",
        description=(
            "Structural measurement and constrained expression selection."
        ),
    )

    parser.add_argument(
        "--version",
        action="version",
        version="menzarath 0.1.0",
    )

    parser.parse_args()
    return run_jsonl()


if __name__ == "__main__":
    raise SystemExit(main())