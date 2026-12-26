"""Constrained selection of economical expression candidates."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Iterable


@dataclass(frozen=True, slots=True)
class Candidate:
    """A proposed expression with an externally supplied preservation score."""

    identifier: str
    expression: str
    size: float
    size_unit: str
    preservation_score: float
    source_identifier: str

    def __post_init__(self) -> None:
        for name in ("identifier", "source_identifier", "size_unit"):
            value = getattr(self, name)

            if not isinstance(value, str):
                raise TypeError(f"{name} must be a string")

            if not value.strip():
                raise ValueError(f"{name} must not be empty")

            object.__setattr__(self, name, value.strip())

        if not isinstance(self.expression, str):
            raise TypeError("expression must be a string")

        if isinstance(self.size, bool) or not isinstance(
            self.size, (int, float)
        ):
            raise TypeError("size must be a real number")

        size = float(self.size)

        if not math.isfinite(size) or size < 0:
            raise ValueError("size must be finite and non-negative")

        if isinstance(self.preservation_score, bool) or not isinstance(
            self.preservation_score, (int, float)
        ):
            raise TypeError("preservation_score must be a real number")

        score = float(self.preservation_score)

        if not math.isfinite(score) or not 0.0 <= score <= 1.0:
            raise ValueError("preservation_score must be between 0 and 1")

        object.__setattr__(self, "size", size)
        object.__setattr__(self, "preservation_score", score)


@dataclass(frozen=True, slots=True)
class ReductionResult:
    """Selection result preserving the original source identifier."""

    source_identifier: str
    selected: Candidate
    preservation_threshold: float
    eligible_candidates: int


def select_minimal(
    source_identifier: str,
    candidates: Iterable[Candidate],
    preservation_threshold: float = 1.0,
    size_unit: str | None = None,
) -> ReductionResult:
    """Select the smallest candidate meeting a preservation threshold.

    Candidates must all refer to the same original source. Candidates are
    compared only when their size units match. If size_unit is omitted,
    all candidates must use one common unit.
    """
    if not isinstance(source_identifier, str) or not source_identifier.strip():
        raise ValueError("source_identifier must be a non-empty string")

    source_identifier = source_identifier.strip()

    if isinstance(preservation_threshold, bool) or not isinstance(
        preservation_threshold, (int, float)
    ):
        raise TypeError("preservation_threshold must be a real number")

    threshold = float(preservation_threshold)

    if not math.isfinite(threshold) or not 0.0 <= threshold <= 1.0:
        raise ValueError("preservation_threshold must be between 0 and 1")

    items = tuple(candidates)

    if not items:
        raise ValueError("at least one candidate is required")

    if any(not isinstance(item, Candidate) for item in items):
        raise TypeError("all candidates must be Candidate instances")

    identifiers = [item.identifier for item in items]

    if len(set(identifiers)) != len(identifiers):
        raise ValueError("candidate identifiers must be unique")

    if any(
        item.source_identifier != source_identifier
        for item in items
    ):
        raise ValueError(
            "all candidates must refer to the supplied source_identifier"
        )

    if size_unit is None:
        units = {item.size_unit for item in items}

        if len(units) != 1:
            raise ValueError(
                "candidates use incompatible units; specify comparable "
                "candidates with one common unit"
            )

        comparison_unit = next(iter(units))
    else:
        if not isinstance(size_unit, str) or not size_unit.strip():
            raise ValueError("size_unit must be a non-empty string")

        comparison_unit = size_unit.strip()

    comparable = tuple(
        item for item in items
        if item.size_unit == comparison_unit
    )

    eligible = tuple(
        item for item in comparable
        if item.preservation_score >= threshold
    )

    if not eligible:
        raise ValueError(
            "no candidate meets the preservation threshold "
            "in the selected size unit"
        )

    selected = min(
        eligible,
        key=lambda item: (
            item.size,
            -item.preservation_score,
            item.identifier,
        ),
    )

    return ReductionResult(
        source_identifier=source_identifier,
        selected=selected,
        preservation_threshold=threshold,
        eligible_candidates=len(eligible),
    )