"""Checks that the calculator's formulas give the right answers.

Run with:  python -m unittest
"""
import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from efficiency_calculator import (
    MIN_VALUE,
    RESULT_ROWS,
    InputError,
    calculate_additional_units,
    calculate_improvement_percent,
    calculate_results,
    compute_results,
    display_results,
    format_number,
    format_results,
    get_positive_number,
    main,
    parse_positive_number,
    plain_number,
    result_note,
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


class TestParsePositiveNumber(unittest.TestCase):
    """The shared validation rules used by both the terminal app and the GUI."""

    def test_valid_numbers(self):
        self.assertEqual(parse_positive_number("50"), 50.0)
        self.assertEqual(parse_positive_number(" 12.5 "), 12.5)  # spaces are ignored

    def check_rejected(self, text, expected_message):
        # assertRaises checks that the code inside the 'with' block raises the error
        with self.assertRaises(ValueError) as caught:
            parse_positive_number(text)
        self.assertIn(expected_message, str(caught.exception))

    def test_not_a_number(self):
        for text in ["abc", "", "   ", "12abc"]:
            with self.subTest(text=text):
                self.check_rejected(text, "Please enter a number")

    def test_nan_and_infinity(self):
        for text in ["nan", "inf", "-inf", "1e999"]:
            with self.subTest(text=text):
                self.check_rejected(text, "not 'nan' or 'inf'")

    def test_zero_and_negative(self):
        for text in ["0", "-5", "-0.1"]:
            with self.subTest(text=text):
                self.check_rejected(text, "greater than zero")


# ===========================================================================
# Regression tests for the code-review fixes
# ===========================================================================
class TestLimits(unittest.TestCase):
    """Findings 2 and 10: maximum production rate and shift length."""

    def test_values_at_the_limit_are_accepted(self):
        self.assertEqual(parse_positive_number("1000000", 1_000_000), 1_000_000)
        self.assertEqual(parse_positive_number("24", 24), 24)

    def test_values_over_the_limit_are_rejected(self):
        cases = [("1000000.1", 1_000_000, "no more than 1,000,000"),
                 ("24.01", 24, "no more than 24"),
                 ("100", 24, "no more than 24")]
        for text, maximum, message in cases:
            with self.subTest(text=text):
                with self.assertRaises(ValueError) as caught:
                    parse_positive_number(text, maximum)
                self.assertIn(message, str(caught.exception))

    def test_no_maximum_given_means_no_limit(self):
        self.assertEqual(parse_positive_number("5000000"), 5_000_000)

    def test_compute_results_applies_each_boxes_limit(self):
        cases = [(("2000000", "60", "8"), "current"),
                 (("50", "2000000", "8"), "target"),
                 (("50", "60", "25"), "hours")]
        for texts, field in cases:
            with self.subTest(field=field):
                with self.assertRaises(InputError) as caught:
                    compute_results(*texts)
                self.assertEqual(caught.exception.field, field)
                self.assertIn("no more than", str(caught.exception))

    def test_terminal_asks_again_when_over_limit(self):
        printed = io.StringIO()
        with patch("builtins.input", side_effect=["25", "8"]), redirect_stdout(printed):
            result = get_positive_number("Hours: ", 24)
        self.assertEqual(result, 8)
        self.assertIn("no more than 24", printed.getvalue())


class TestCommas(unittest.TestCase):
    """Finding 3: properly written thousands commas are accepted."""

    def test_correct_commas_accepted(self):
        cases = {"1,000": 1000, "12,500.5": 12500.5, "1,000,000": 1_000_000,
                 " 1,000 ": 1000, "+1,000": 1000, "999": 999}
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(parse_positive_number(text), expected)

    def test_badly_placed_commas_rejected(self):
        for text in ["1,00", "10,00,000", "1,0000", ",100", "1,", "1,,000",
                     "1.000,5", "1,000.5,5", "1,000.5.5", "1,000e3", "abc,def"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError) as caught:
                    parse_positive_number(text)
                self.assertIn("groups of three digits", str(caught.exception))

    def test_negative_with_commas_gets_the_usual_message(self):
        with self.assertRaises(ValueError) as caught:
            parse_positive_number("-1,000")
        self.assertIn("greater than zero", str(caught.exception))


class TestHugeInputMessage(unittest.TestCase):
    """Finding 5: '1e999' gets a message that explains it."""

    def test_message_mentions_numbers_too_big_to_store(self):
        with self.assertRaises(ValueError) as caught:
            parse_positive_number("1e999")
        self.assertIn("too big to store", str(caught.exception))


class TestFiniteResults(unittest.TestCase):
    """Finding 2: results that overflow to infinity are refused.

    The minimum input now stops this from happening, so the 'safety net'
    tests below temporarily switch the minimum off with patch() to prove
    the net still catches an overflow if the limits are ever changed.
    """

    def test_calculate_results_rejects_overflow(self):
        with self.assertRaises(ValueError) as caught:
            calculate_results(1e-320, 1_000_000, 8)
        self.assertIn("too large to calculate", str(caught.exception))

    def test_compute_results_points_at_current_box(self):
        with patch("efficiency_calculator.MIN_VALUE", None):
            with self.assertRaises(InputError) as caught:
                compute_results("1e-320", "1000000", "8")
        self.assertEqual(caught.exception.field, "current")
        self.assertIn("too large to calculate", str(caught.exception))

    def test_largest_allowed_inputs_stay_finite(self):
        results = compute_results("0.000001", "1000000", "24")
        self.assertAlmostEqual(results["improvement"], 1e14, delta=1e3)
        self.assertAlmostEqual(results["target_per_shift"], 24_000_000)

    def test_terminal_asks_again_after_overflow(self):
        printed = io.StringIO()
        answers = ["1e-320", "1000000", "8", "50", "60", "8", "n"]
        with patch("efficiency_calculator.MIN_VALUE", None), \
                patch("builtins.input", side_effect=answers), redirect_stdout(printed):
            main()
        self.assertIn("too large to calculate", printed.getvalue())
        self.assertIn("20.0 %", printed.getvalue())


class TestMinimum(unittest.TestCase):
    """New: the minimum input value of 0.000001 in every box."""

    def test_minimum_value(self):
        self.assertEqual(MIN_VALUE, 0.000001)

    def test_value_at_the_minimum_is_accepted(self):
        self.assertEqual(parse_positive_number("0.000001", 24, MIN_VALUE), 0.000001)

    def test_values_below_the_minimum_are_rejected(self):
        for text in ["0.0000009", "1e-7", "1e-320"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError) as caught:
                    parse_positive_number(text, 24, MIN_VALUE)
                self.assertIn("at least 0.000001", str(caught.exception))

    def test_zero_and_negative_keep_their_message(self):
        for text in ["0", "-0.0000001"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError) as caught:
                    parse_positive_number(text, 24, MIN_VALUE)
                self.assertIn("greater than zero", str(caught.exception))

    def test_every_box_has_the_minimum(self):
        for position, field in enumerate(["current", "target", "hours"]):
            texts = ["50", "60", "8"]
            texts[position] = "0.0000001"
            with self.subTest(field=field):
                with self.assertRaises(InputError) as caught:
                    compute_results(*texts)
                self.assertEqual(caught.exception.field, field)
                self.assertIn("at least 0.000001", str(caught.exception))

    def test_underflow_case_from_review_is_rejected(self):
        # Previously gave "100.0 %" with every unit result shown as 0.0
        with self.assertRaises(InputError):
            compute_results("1e-320", "2e-320", "0.00001")

    def test_terminal_asks_again_below_minimum(self):
        printed = io.StringIO()
        with patch("builtins.input", side_effect=["0.0000001", "0.5"]), \
                redirect_stdout(printed):
            result = get_positive_number("Hours: ", 24, MIN_VALUE)
        self.assertEqual(result, 0.5)
        self.assertIn("at least 0.000001", printed.getvalue())

    def test_messages_show_limits_plainly(self):
        self.assertEqual(plain_number(0.000001), "0.000001")
        self.assertEqual(plain_number(1_000_000), "1,000,000")
        self.assertEqual(plain_number(24), "24")


class TestFormatNumber(unittest.TestCase):
    """Finding 4: display rounding never hides a real change or shows -0.0."""

    def test_examples(self):
        cases = [(0, "0.0"), (-0.0, "0.0"), (1234.56, "1,234.6"),
                 (-16.6667, "-16.7"), (0.05, "0.1"), (0.00123, "0.0012"),
                 (-0.00001, "-1e-05"), (1.5e14, "1.500e+14"),
                 (999_999.96, "1,000,000.0")]
        for value, expected in cases:
            with self.subTest(value=value):
                self.assertEqual(format_number(value), expected)

    def test_scientific_notation_decided_after_rounding(self):
        # Just below a trillion, but rounds UP to a trillion: use scientific notation
        self.assertEqual(format_number(999_999_999_999.97), "1.000e+12")
        self.assertEqual(format_number(-999_999_999_999.96), "-1.000e+12")
        # Rounds to just below a trillion: keep normal format
        self.assertEqual(format_number(999_999_999_999.9), "999,999,999,999.9")
        self.assertEqual(format_number(999_999_999_999.94), "999,999,999,999.9")
        self.assertEqual(format_number(1e12), "1.000e+12")

    def test_rounding_boundary_case_from_review(self):
        # This input used to display as "1,000,000,000,000.0 %"
        texts = format_results(compute_results("0.000099999999990003", "1000000", "24"))
        self.assertEqual(texts["improvement"], "1.000e+12 %")

    def test_tiny_decrease_is_not_shown_as_zero(self):
        results = compute_results("1", "0.99999", "1")
        texts = format_results(results)
        self.assertEqual(texts["improvement"], "-0.001 %")
        self.assertNotIn("-0.0 ", texts["additional_units"])
        self.assertIn("reduction", result_note(results["improvement"]))

    def test_tiny_increase_is_not_shown_as_zero(self):
        results = compute_results("3", "3.00000001", "8")
        texts = format_results(results)
        self.assertNotEqual(texts["improvement"], "0.0 %")
        self.assertNotEqual(texts["additional_units"], "0.0 units")
        self.assertEqual(result_note(results["improvement"]), "")

    def test_calculations_are_not_rounded(self):
        # Formatting must only change what is SHOWN, not the stored value
        results = compute_results("3", "3.00000001", "8")
        self.assertAlmostEqual(results["additional_units"], 8e-8, places=15)


class TestSharedFormatting(unittest.TestCase):
    """Finding 6: both versions use the same order and the same text."""

    def test_result_order_starts_with_improvement(self):
        keys = [key for key, label, unit in RESULT_ROWS]
        self.assertEqual(keys, ["improvement", "current_per_shift",
                                "target_per_shift", "additional_units"])

    def test_format_results_text(self):
        texts = format_results(compute_results("50", "60", "8"))
        self.assertEqual(texts, {"improvement": "20.0 %",
                                 "current_per_shift": "400.0 units",
                                 "target_per_shift": "480.0 units",
                                 "additional_units": "80.0 units"})

    def test_notes(self):
        self.assertIn("reduction", result_note(-5))
        self.assertIn("no change", result_note(0))
        self.assertEqual(result_note(5), "")


class TestDisplayResults(unittest.TestCase):
    """Findings 6 and 9: the terminal printout (order, notes, alignment)."""

    def printout(self, *texts):
        printed = io.StringIO()
        with redirect_stdout(printed):
            display_results(compute_results(*texts))
        return printed.getvalue()

    def test_order_and_values(self):
        output = self.printout("50", "60", "8")
        positions = [output.index(label) for key, label, unit in RESULT_ROWS]
        self.assertEqual(positions, sorted(positions))  # appear in RESULT_ROWS order
        for text in ["20.0 %", "400.0 units", "480.0 units", "80.0 units"]:
            self.assertIn(text, output)

    def test_long_numbers_stay_lined_up(self):
        # Includes the longest texts the limits allow, e.g. "999,999,999,899.9 %",
        # "-24,000,000.0 units", and the rounding-boundary case from the review.
        for texts in [("0.000001", "1000000", "24"),
                      ("0.00010000000000001", "1000000", "24"),
                      ("1000000", "0.000001", "24"),
                      ("0.000099999999990003", "1000000", "24")]:
            with self.subTest(texts=texts):
                output = self.printout(*texts)
                rows = [line for line in output.splitlines()
                        if any(line.startswith(label) for key, label, unit in RESULT_ROWS)]
                self.assertEqual(len(rows), 4)
                # Every row is exactly 28 + 20 characters, so they all end in the
                # same column (a too-long number would make its row longer).
                for row in rows:
                    self.assertEqual(len(row), 48, row)

    def test_notes_printed(self):
        self.assertIn("reduction", self.printout("60", "50", "8"))
        self.assertIn("no change", self.printout("40", "40", "8"))


class TestMainProgram(unittest.TestCase):
    """Findings 8 and 9: the terminal loop, and leaving it politely."""

    def run_main(self, answers):
        printed = io.StringIO()
        with patch("builtins.input", side_effect=answers), redirect_stdout(printed):
            main()  # must not raise any error
        return printed.getvalue()

    def test_one_calculation_then_no(self):
        output = self.run_main(["50", "60", "8", "n"])
        self.assertIn("20.0 %", output)
        self.assertTrue(output.rstrip().endswith("Goodbye!"))

    def test_calculate_again(self):
        output = self.run_main(["50", "60", "8", "y", "60", "50", "8", "n"])
        self.assertIn("20.0 %", output)
        self.assertIn("-16.7 %", output)

    def test_end_of_input_says_goodbye(self):
        # A list item that is an error type makes the fake input() raise it
        output = self.run_main(["50", EOFError])
        self.assertIn("Goodbye!", output)

    def test_ctrl_c_says_goodbye(self):
        output = self.run_main(["50", "60", KeyboardInterrupt])
        self.assertIn("Goodbye!", output)


if __name__ == "__main__":
    unittest.main()
