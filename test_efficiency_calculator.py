"""Checks that the calculator's formulas give the right answers.

Run with:  python -m unittest
"""
import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from efficiency_calculator import (
    calculate_additional_units,
    calculate_improvement_percent,
    get_positive_number,
)


class TestImprovementPercent(unittest.TestCase):
    def test_increase(self):
        self.assertAlmostEqual(calculate_improvement_percent(50, 60), 20.0)

    def test_decrease(self):
        self.assertAlmostEqual(calculate_improvement_percent(60, 50), -16.6667, places=3)

    def test_no_change(self):
        self.assertAlmostEqual(calculate_improvement_percent(40, 40), 0.0)


class TestAdditionalUnits(unittest.TestCase):
    def test_increase(self):
        self.assertAlmostEqual(calculate_additional_units(50, 60, 8), 80.0)

    def test_decrease(self):
        self.assertAlmostEqual(calculate_additional_units(60, 50, 8), -80.0)

    def test_decimal_values(self):
        self.assertAlmostEqual(calculate_additional_units(12.5, 15, 7.5), 18.75)


class TestGetPositiveNumber(unittest.TestCase):
    """Pretend to be the user by feeding a list of typed answers to input()."""

    def run_with_inputs(self, typed_answers):
        """Return (number accepted, everything the function printed)."""
        printed = io.StringIO()
        # patch() swaps the real input() for a fake that returns our answers in turn;
        # redirect_stdout() captures the messages instead of showing them.
        with patch("builtins.input", side_effect=typed_answers), redirect_stdout(printed):
            result = get_positive_number("Enter: ")
        return result, printed.getvalue()

    def test_valid_number_accepted(self):
        result, _ = self.run_with_inputs(["42"])
        self.assertEqual(result, 42.0)

    def test_nan_and_infinity_rejected(self):
        # Each bad value should be refused, then the valid "5" accepted.
        for bad in ["nan", "NaN", "inf", "-inf", "infinity", "1e999"]:
            with self.subTest(bad=bad):
                result, printed = self.run_with_inputs([bad, "5"])
                self.assertEqual(result, 5.0)
                self.assertIn("not 'nan' or 'inf'", printed)

    def test_existing_rejections_still_work(self):
        result, printed = self.run_with_inputs(["abc", "", "0", "-5", "7"])
        self.assertEqual(result, 7.0)
        self.assertEqual(printed.count("Please enter a number"), 2)
        self.assertEqual(printed.count("must be greater than zero"), 2)


if __name__ == "__main__":
    unittest.main()
