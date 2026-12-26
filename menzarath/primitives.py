"""Shared numerical primitives.

The core uses explicit units and finite real values. It does not infer
conversions between measurement systems.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Iterable


def _finite_number(value: object, name: str) -> float:
    """Return a finite float, rejecting booleans and non-numeric values."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a real number")

    result = float(value)

    if not math.isfinite(result):
        raise ValueError(f"{name} must be finite")

    return result


@dataclass(frozen=True, slots=True)
class Measurement:
    """A scalar measurement with an explicit unit."""

    value: float
    unit: str

    def __post_init__(self) -> None:
        value = _finite_number(self.value, "value")

        if not isinstance(self.unit, str):
            raise TypeError("unit must be a string")

        if not self.unit.strip():
            raise ValueError("unit must not be empty")

        object.__setattr__(self, "value", value)
        object.__setattr__(self, "unit", self.unit.strip())


def mean(values: Iterable[float]) -> float:
    """Calculate the arithmetic mean of a non-empty finite sequence."""
    items = [_finite_number(value, "value") for value in values]

    if not items:
        raise ValueError("mean requires at least one value")

    return math.fsum(items) / len(items)


def population_variance(values: Iterable[float]) -> float:
    """Calculate population variance for a non-empty finite sequence."""
    items = [_finite_number(value, "value") for value in values]

    if not items:
        raise ValueError("population_variance requires at least one value")

    centre = math.fsum(items) / len(items)
    squared_deviations = [
        (value - centre) ** 2
        for value in items
    ]

    return math.fsum(squared_deviations) / len(items)