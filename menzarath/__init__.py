"""Menzarath: a minimal structural measurement kernel."""

from menzarath.analysis import AnalysisResult, analyze
from menzarath.construction import (
    Candidate,
    ReductionResult,
    select_minimal,
)
from menzarath.measurements import (
    MeasurementSummary,
    summarize_measurements,
)
from menzarath.menzerath import (
    MenzerathFit,
    Observation,
    fit_power_law,
)
from menzarath.primitives import (
    Measurement,
    mean,
    population_variance,
)
from menzarath.structure import (
    Node,
    Relation,
    Structure,
)

__version__ = "0.1.0"

__all__ = [
    "AnalysisResult",
    "Candidate",
    "Measurement",
    "MeasurementSummary",
    "MenzerathFit",
    "Node",
    "Observation",
    "ReductionResult",
    "Relation",
    "Structure",
    "analyze",
    "fit_power_law",
    "mean",
    "population_variance",
    "select_minimal",
    "summarize_measurements",
]