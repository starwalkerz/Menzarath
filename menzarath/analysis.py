"""Structural analysis and descriptive complexity reporting."""

from __future__ import annotations

from dataclasses import dataclass

from menzarath.measurements import (
    MeasurementSummary,
    summarize_measurements,
)
from menzarath.structure import Structure


def classify_depth(depth: int) -> str:
    """Map positive integer depth to the reporting categories 1, 2, 3, 4+."""
    if isinstance(depth, bool) or not isinstance(depth, int):
        raise TypeError("depth must be an integer")

    if depth < 1:
        raise ValueError("depth must be at least 1")

    if depth >= 4:
        return "4+"

    return str(depth)


@dataclass(frozen=True, slots=True)
class AnalysisResult:
    """Descriptive structural analysis of one supplied structure."""

    depth: int
    depth_category: str
    node_count: int
    relation_count: int
    nodes_per_level: tuple[tuple[int, int], ...]
    measurements: tuple[MeasurementSummary, ...]

    def __post_init__(self) -> None:
        if self.depth < 1:
            raise ValueError("depth must be at least 1")

        if self.depth_category != classify_depth(self.depth):
            raise ValueError("depth_category does not match depth")


def analyze(structure: Structure) -> AnalysisResult:
    """Measure hierarchy depth, nodes, relations, and unit-separated sizes."""
    if not isinstance(structure, Structure):
        raise TypeError("structure must be a Structure")

    depth = structure.depth()
    levels = structure.nodes_per_level()

    return AnalysisResult(
        depth=depth,
        depth_category=classify_depth(depth),
        node_count=structure.node_count(),
        relation_count=structure.relation_count(),
        nodes_per_level=tuple(levels.items()),
        measurements=summarize_measurements(structure),
    )