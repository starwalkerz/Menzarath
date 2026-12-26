import math
import unittest

from menzarath.menzerath import Observation, fit_power_law


class MenzerathTests(unittest.TestCase):
    def test_exact_power_law(self):
        observations = [
            Observation(1, 10),
            Observation(2, 5),
            Observation(4, 2.5),
            Observation(8, 1.25),
        ]

        fit = fit_power_law(observations)

        self.assertAlmostEqual(fit.coefficient, 10.0)
        self.assertAlmostEqual(fit.exponent, -1.0)
        self.assertAlmostEqual(fit.r_squared, 1.0)
        self.assertEqual(fit.observations, 4)

    def test_prediction(self):
        fit = fit_power_law([
            Observation(1, 10),
            Observation(2, 5),
            Observation(4, 2.5),
        ])

        self.assertAlmostEqual(fit.predict(8), 1.25)

    def test_requires_two_observations(self):
        with self.assertRaises(ValueError):
            fit_power_law([Observation(1, 2)])

    def test_requires_distinct_construct_sizes(self):
        with self.assertRaises(ValueError):
            fit_power_law([
                Observation(2, 5),
                Observation(2, 3),
            ])

    def test_observation_rejects_non_positive_values(self):
        with self.assertRaises(ValueError):
            Observation(0, 1)

        with self.assertRaises(ValueError):
            Observation(1, -1)

    def test_observation_rejects_non_finite_values(self):
        with self.assertRaises(ValueError):
            Observation(math.inf, 1)

    def test_constant_constituent_size(self):
        fit = fit_power_law([
            Observation(1, 4),
            Observation(2, 4),
            Observation(4, 4),
        ])

        self.assertAlmostEqual(fit.exponent, 0.0)
        self.assertAlmostEqual(fit.coefficient, 4.0)
        self.assertAlmostEqual(fit.r_squared, 1.0)


if __name__ == "__main__":
    unittest.main()