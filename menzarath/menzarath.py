"""Power-law fitting for the Menzerath–Altmann relationship."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Iterable


@dataclass(frozen=True, slots=True)
class Observation:
    """One construct-size and mean-constituent-size observation."""

    construct_size: float
    mean_constituent_size: float

    def __post_init__(self) -> None:
        for name, value in (
            ("construct_size", self.construct_size),
            ("mean_constituent_size", self.mean_constituent_size),
        ):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(f"{name} must be a real number")

            if not math.isfinite(float(value)):
                raise ValueError(f"{name} must be finite")

            if value <= 0:
                raise ValueError(f"{name} must be positive")

            object.__setattr__(self, name, float(value))


@dataclass(frozen=True, slots=True)
class MenzerathFit:
    """Parameters and descriptive statistics for a power-law fit."""

    coefficient: float
    exponent: float
    r_squared: float
    observations: int
    residual_sum_squares: float
    total_sum_squares: float

    def predict(self, construct_size: float) -> float:
        """Predict mean constituent size for a positive construct size."""
        if isinstance(construct_size, bool):
            raise TypeError("construct_size must be a real number")

        if not isinstance(construct_size, (int, float)):
            raise TypeError("construct_size must be a real number")

        x = float(construct_size)

        if not math.isfinite(x) or x <= 0:
            raise ValueError("construct_size must be finite and positive")

        prediction = self.coefficient * (x ** self.exponent)

        if not math.isfinite(prediction):
            raise OverflowError("prediction is outside the finite range")

        return prediction


def fit_power_law(
    observations: Iterable[Observation],
) -> MenzerathFit:
    """Fit y = a * x**b using ordinary least squares in log space."""
    items = tuple(observations)

    if len(items) < 2:
        raise ValueError("at least two observations are required")

    if any(not isinstance(item, Observation) for item in items):
        raise TypeError("all observations must be Observation instances")

    log_x = [math.log(item.construct_size) for item in items]
    log_y = [math.log(item.mean_constituent_size) for item in items]

    mean_x = math.fsum(log_x) / len(log_x)
    mean_y = math.fsum(log_y) / len(log_y)

    centred_x = [value - mean_x for value in log_x]
    centred_y = [value - mean_y for value in log_y]

    sum_xx = math.fsum(value * value for value in centred_x)

    if sum_xx == 0:
        raise ValueError(
            "construct sizes must contain at least two distinct values"
        )

    sum_xy = math.fsum(
        x_value * y_value
        for x_value, y_value in zip(centred_x, centred_y)
    )

    exponent = sum_xy / sum_xx
    log_coefficient = mean_y - exponent * mean_x

    try:
        coefficient = math.exp(log_coefficient)
    except OverflowError as exc:
        raise OverflowError("fitted coefficient is outside finite range") from exc

    if not math.isfinite(coefficient) or coefficient <= 0:
        raise OverflowError("fitted coefficient is outside finite range")

    predicted_log_y = [
        log_coefficient + exponent * value
        for value in log_x
    ]

    residuals = [
        actual - predicted
        for actual, predicted in zip(log_y, predicted_log_y)
    ]

    residual_sum_squares = math.fsum(
        residual * residual for residual in residuals
    )

    total_sum_squares = math.fsum(
        value * value for value in centred_y
    )

    if total_sum_squares == 0:
        r_squared = 1.0 if residual_sum_squares == 0 else 0.0
    else:
        r_squared = 1.0 - (
            residual_sum_squares / total_sum_squares
        )

    return MenzerathFit(
        coefficient=coefficient,
        exponent=exponent,
        r_squared=r_squared,
        observations=len(items),
        residual_sum_squares=residual_sum_squares,
        total_sum_squares=total_sum_squares,
    )