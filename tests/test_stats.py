"""Baseline unittest suite for the acceptance lab fixture."""

from __future__ import annotations

import unittest

from acceptance_lab.stats import mean, median


class MeanTests(unittest.TestCase):
    def test_mean_of_integers(self) -> None:
        self.assertEqual(mean([1, 2, 3, 4]), 2.5)

    def test_mean_of_single_value(self) -> None:
        self.assertEqual(mean([7]), 7.0)

    def test_mean_rejects_empty(self) -> None:
        with self.assertRaises(ValueError):
            mean([])


class MedianTests(unittest.TestCase):
    def test_median_odd_count(self) -> None:
        self.assertEqual(median([5, 1, 3]), 3.0)

    def test_median_even_count(self) -> None:
        self.assertEqual(median([4, 1, 3, 2]), 2.5)

    def test_median_rejects_empty(self) -> None:
        with self.assertRaises(ValueError):
            median([])


if __name__ == "__main__":
    unittest.main()
