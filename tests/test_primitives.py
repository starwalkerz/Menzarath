import math
import unittest

from menzarath.primitives import (
    Measurement,
    mean,
    population_variance,
)


class MeasurementTests(unittest.TestCase):
    def test_measurement_preserves_unit(self):
        measurement = Measurement(12, "words")

        self.assertEqual(measurement.value, 12.0)
        self.assertEqual(measurement.unit, "words")

    def test_measurement_rejects_empty_unit(self):
        with self.assertRaises(ValueError):
            Measurement(12, " ")

    def test_measurement_rejects_non_finite_value(self):
        with self.assertRaises(ValueError):
            Measurement(math.nan, "words")

        with self.assertRaises(ValueError):
            Measurement(math.inf, "words")

    def test_measurement_rejects_boolean(self):
        with self.assertRaises(TypeError):
            Measurement(True, "words")

    def test_mean(self):
        self.assertEqual(mean([2, 4, 6]), 4.0)

    def test_mean_rejects_empty_input(self):
        with self.assertRaises(ValueError):
            mean([])

    def test_variance(self):
        self.assertAlmostEqual(
            population_variance([2, 4, 6]),
            8.0 / 3.0,
        )

    def test_variance_rejects_empty_input(self):
        with self.assertRaises(ValueError):
            population_variance([])


if __name__ == "__main__":
    unittest.main()