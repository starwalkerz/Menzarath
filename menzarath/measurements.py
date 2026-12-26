"""Descriptive measurements over structural node sizes."""

from __future__ import annotations

from dataclasses import dataclass

from menzarath.primitives import mean, population_variance
from menzarath.structure import Structure


@dataclass(frozen=True, slots=True)
class MeasurementSummary:
    """Descriptive statistics for values sharing one unit."""

    unit: str
    count: int
    total: float
    mean: float
    variance: float
    minimum: float
    maximum: float

    def __post_init__(self) -> None:
        if not self.unit:
            raise ValueError("unit must not be empty")

        if self.count < 1:
            raise ValueError("count must be positive")


def summarize_measurements(
    structure: Structure,
) -> tuple[MeasurementSummary, ...]:
    """Summarize node sizes independently for each unit."""
    if not isinstance(structure, Structure):
        raise TypeError("structure must be a Structure")

    summaries: list[MeasurementSummary] = []

    for unit in structure.size_units():
        values = [
            node.size
            for node in structure.nodes()
            if node.size_unit == unit
        ]

        summaries.append(
            MeasurementSummary(
                unit=unit,
                count=len(values),
                total=sum(values),
                mean=mean(values),
                variance=population_variance(values),
                minimum=min(values),
                maximum=max(values),
            )
        )

    return tuple(summaries)