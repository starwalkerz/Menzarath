"""Serialization of menzarath result objects."""

from __future__ import annotations

from dataclasses import asdict, is_dataclass
import json
import math
from typing import Any


def _validate_json_value(value: Any) -> None:
    """Reject values that JSON cannot represent portably."""
    if value is None or isinstance(value, (str, bool, int)):
        return

    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("JSON output cannot contain NaN or infinity")
        return

    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise TypeError("JSON object keys must be strings")
            _validate_json_value(item)
        return

    if isinstance(value, (list, tuple)):
        for item in value:
            _validate_json_value(item)
        return

    raise TypeError(f"unsupported JSON value: {type(value).__name__}")


def to_primitive(value: Any) -> Any:
    """Convert supported dataclasses and containers to JSON primitives."""
    if is_dataclass(value) and not isinstance(value, type):
        result = asdict(value)
    elif isinstance(value, dict):
        result = {
            key: to_primitive(item)
            for key, item in value.items()
        }
    elif isinstance(value, (list, tuple)):
        result = [to_primitive(item) for item in value]
    else:
        result = value

    _validate_json_value(result)
    return result


def to_json(value: Any, *, pretty: bool = False) -> str:
    """Serialize a supported result to deterministic JSON."""
    primitive = to_primitive(value)

    if pretty:
        return json.dumps(
            primitive,
            ensure_ascii=False,
            allow_nan=False,
            indent=2,
            sort_keys=True,
        )

    return json.dumps(
        primitive,
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
        sort_keys=True,
    )