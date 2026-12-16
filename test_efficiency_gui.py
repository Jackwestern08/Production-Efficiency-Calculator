"""Checks for the GUI version (efficiency_gui.py).

Run with:  python -m unittest
"""
import unittest
from unittest.mock import patch

# The logic tests below need no window, so they import from the logic file
# and still run on computers where Python was installed without tkinter.
from efficiency_calculator import RESULT_ROWS, InputError, compute_results

try:
    import tkinter as tk
    from tkinter import font as tkfont

    from efficiency_gui import EMPTY_RESULT, EfficiencyCalculatorApp
except ImportError:  # some Python installs leave tkinter out
    tk = None

needs_tkinter = unittest.skipIf(tk is None, "tkinter is not installed")


def text_width(label_widget, text):
    """How many pixels 'text' needs in this label's real font.

    ttk labels get their font from a style (here the bold "Value.TLabel"),
    so we look the font up from the style rather than from the label itself.
    """
    from tkinter import ttk
    font_name = ttk.Style().lookup(label_widget.cget("style"), "font") or "TkDefaultFont"
    return tkfont.Font(font=font_name).measure(text)


class TestComputeResults(unittest.TestCase):
    """The logic behind the Calculate button, tested without opening a window."""

    def test_increase(self):
        results = compute_results("50", "60", "8")
        self.assertAlmostEqual(results["improvement"], 20.0)
        self.assertAlmostEqual(results["current_per_shift"], 400.0)
        self.assertAlmostEqual(results["target_per_shift"], 480.0)
        self.assertAlmostEqual(results["additional_units"], 80.0)

    def test_reduction(self):
        results = compute_results("60", "50", "8")
        self.assertAlmostEqual(results["improvement"], -16.6667, places=3)
        self.assertAlmostEqual(results["additional_units"], -80.0)

    def test_error_names_the_right_box(self):
        cases = [
            (("abc", "60", "8"), "current", "Current production rate"),
            (("50", "nan", "8"), "target", "Target production rate"),
            (("50", "60", "0"), "hours", "Operating hours per shift"),
        ]
        for texts, field, label in cases:
            with self.subTest(field=field):
                with self.assertRaises(InputError) as caught:
                    compute_results(*texts)  # * spreads the 3 texts out as 3 arguments
                self.assertEqual(caught.exception.field, field)
                self.assertIn(label, str(caught.exception))


@needs_tkinter
class TestWindow(unittest.TestCase):
    """Drive the real window (kept hidden) as if a user were typing and clicking."""

    def setUp(self):
        # setUp runs before every test: make a fresh, hidden window
        try:
            self.root = tk.Tk()
        except tk.TclError:
            self.skipTest("No display available for tkinter")
        self.root.withdraw()  # hide it so nothing pops up on screen
        self.app = EfficiencyCalculatorApp(self.root)

    def tearDown(self):
        # tearDown runs after every test: close the window
        self.root.destroy()

    def type_values(self, current, target, hours):
        self.app.inputs["current"].set(current)
        self.app.inputs["target"].set(target)
        self.app.inputs["hours"].set(hours)

    def test_starts_empty(self):
        self.assertEqual(self.app.inputs["current"].get(), "")
        self.assertEqual(self.app.results["improvement"].get(), EMPTY_RESULT)

    def test_calculate_shows_results(self):
        self.type_values("50", "60", "8")
        self.app.calculate()
        self.assertEqual(self.app.results["improvement"].get(), "20.0 %")
        self.assertEqual(self.app.results["current_per_shift"].get(), "400.0 units")
        self.assertEqual(self.app.results["target_per_shift"].get(), "480.0 units")
        self.assertEqual(self.app.results["additional_units"].get(), "80.0 units")
        self.assertEqual(self.app.error_text.get(), "")

    def test_reduction_shows_note(self):
        self.type_values("60", "50", "8")
        self.app.calculate()
        self.assertIn("reduction", self.app.note_text.get())

    def test_invalid_input_shows_error(self):
        self.type_values("50", "60", "abc")
        self.app.calculate()
        self.assertIn("Operating hours per shift", self.app.error_text.get())
        self.assertIn("Please enter a number", self.app.error_text.get())
        self.assertEqual(self.app.results["improvement"].get(), EMPTY_RESULT)

    def test_error_clears_old_results(self):
        self.type_values("50", "60", "8")
        self.app.calculate()
        self.app.inputs["target"].set("inf")
        self.app.calculate()
        self.assertEqual(self.app.results["additional_units"].get(), EMPTY_RESULT)

    def test_clear_empties_everything(self):
        self.type_values("50", "60", "abc")
        self.app.calculate()
        self.app.clear()
        for field in ["current", "target", "hours"]:
            self.assertEqual(self.app.inputs[field].get(), "")
        self.assertEqual(self.app.error_text.get(), "")
        self.assertEqual(self.app.results["improvement"].get(), EMPTY_RESULT)

    # ----- regression tests for the code-review fixes ------------------------
    def test_no_change_shows_note(self):
        self.type_values("40", "40", "8")
        self.app.calculate()
        self.assertIn("no change", self.app.note_text.get())

    def test_bad_box_text_is_highlighted(self):
        self.type_values("50", "abc", "8")
        self.app.calculate()
        self.assertTrue(self.app.entries["target"].selection_present())

    def test_commas_accepted(self):
        self.type_values("1,000", "1,200", "8")
        self.app.calculate()
        self.assertEqual(self.app.results["improvement"].get(), "20.0 %")
        self.assertEqual(self.app.results["target_per_shift"].get(), "9,600.0 units")

    def test_bad_commas_rejected(self):
        self.type_values("1,00", "60", "8")
        self.app.calculate()
        self.assertIn("groups of three digits", self.app.error_text.get())

    def test_limits_shown_as_errors(self):
        self.type_values("50", "60", "25")
        self.app.calculate()
        self.assertIn("no more than 24", self.app.error_text.get())

    def test_overflow_shown_as_error(self):
        # The minimum now blocks this input, so switch the minimum off to
        # prove the "too large" safety net still reaches the window.
        with patch("efficiency_calculator.MIN_VALUE", None):
            self.type_values("1e-320", "1000000", "8")
            self.app.calculate()
        self.assertIn("too large to calculate", self.app.error_text.get())
        self.assertEqual(self.app.results["improvement"].get(), EMPTY_RESULT)

    def test_below_minimum_shown_as_error(self):
        self.type_values("1e-320", "1000000", "8")
        self.app.calculate()
        self.assertIn("Current production rate", self.app.error_text.get())
        self.assertIn("at least 0.000001", self.app.error_text.get())
        self.assertEqual(self.app.results["improvement"].get(), EMPTY_RESULT)

    def test_rounding_boundary_uses_scientific_notation(self):
        self.type_values("0.000099999999990003", "1000000", "24")
        self.app.calculate()
        self.assertEqual(self.app.results["improvement"].get(), "1.000e+12 %")

    def test_same_order_and_text_as_terminal(self):
        self.type_values("50", "60", "8")
        self.app.calculate()
        self.assertEqual(list(self.app.results), [key for key, label, unit in RESULT_ROWS])

    def test_tiny_change_not_shown_as_zero(self):
        self.type_values("1", "0.99999", "1")
        self.app.calculate()
        self.assertEqual(self.app.results["improvement"].get(), "-0.001 %")
        self.assertIn("reduction", self.app.note_text.get())

    def test_huge_result_label_is_wide_enough(self):
        cases = [(("0.000001", "1000000", "24"), "1.000e+14 %"),
                 (("0.00010001", "1000000", "24"), "999,900,009,899.0 %"),
                 (("0.00010000000000001", "1000000", "24"), "999,999,999,899.9 %")]
        for values, expected in cases:
            with self.subTest(values=values):
                self.type_values(*values)
                self.app.calculate()
                self.root.update_idletasks()
                label = self.app.result_labels["improvement"]
                text = self.app.results["improvement"].get()
                self.assertEqual(text, expected)
                self.assertGreaterEqual(label.winfo_reqwidth(), text_width(label, text))

    def test_enter_is_bound_to_boxes_and_buttons_not_window(self):
        self.assertEqual(self.root.bind("<Return>"), "")  # not the whole window
        for widget in list(self.app.entries.values()) + [self.app.calculate_button,
                                                         self.app.clear_button]:
            with self.subTest(widget=str(widget)):
                self.assertNotEqual(widget.bind("<Return>"), "")
                self.assertNotEqual(widget.bind("<KP_Enter>"), "")


@needs_tkinter
class TestVisibleWindow(unittest.TestCase):
    """Tests that need a real on-screen window: keyboard focus and layout.

    The window is made fully transparent (alpha 0) so nothing is seen.
    If the computer won't give it keyboard focus, these tests are skipped.
    """

    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError:
            self.skipTest("No display available for tkinter")
        self.root.attributes("-alpha", 0.0)
        self.app = EfficiencyCalculatorApp(self.root)
        self.root.update()
        self.root.focus_force()
        self.root.update()
        if self.root.focus_get() is None:
            self.root.destroy()
            self.skipTest("Window could not get keyboard focus")

    def tearDown(self):
        self.root.destroy()

    def type_values(self, current, target, hours):
        self.app.inputs["current"].set(current)
        self.app.inputs["target"].set(target)
        self.app.inputs["hours"].set(hours)

    def press_enter_on(self, widget):
        widget.focus_set()
        self.root.update()
        widget.event_generate("<Return>")
        self.root.update()

    def test_enter_in_a_box_calculates(self):
        self.type_values("50", "60", "8")
        self.press_enter_on(self.app.entries["hours"])
        self.assertEqual(self.app.results["improvement"].get(), "20.0 %")

    def test_enter_on_clear_button_clears(self):
        self.type_values("50", "60", "8")
        self.app.calculate()
        self.press_enter_on(self.app.clear_button)
        self.assertEqual(self.app.inputs["current"].get(), "")
        self.assertEqual(self.app.results["improvement"].get(), EMPTY_RESULT)

    def test_enter_on_calculate_button_calculates(self):
        self.type_values("50", "60", "8")
        self.press_enter_on(self.app.calculate_button)
        self.assertEqual(self.app.results["improvement"].get(), "20.0 %")

    def test_cursor_moves_to_bad_box(self):
        self.type_values("50", "60", "abc")
        self.app.calculate()
        self.root.update()
        self.assertEqual(self.root.focus_get(), self.app.entries["hours"])

    def assert_everything_fits(self):
        """Every result label shows its whole text and lies inside the window."""
        self.root.update()
        win_left, win_top = self.root.winfo_rootx(), self.root.winfo_rooty()
        win_right = win_left + self.root.winfo_width()
        win_bottom = win_top + self.root.winfo_height()
        for key, label_widget in self.app.result_labels.items():
            with self.subTest(result=key):
                text = self.app.results[key].get()
                # The label received at least the space its text needs...
                self.assertGreaterEqual(label_widget.winfo_width(),
                                        text_width(label_widget, text))
                # ...and the whole label is inside the window's edges.
                left = label_widget.winfo_rootx()
                top = label_widget.winfo_rooty()
                self.assertGreaterEqual(left, win_left)
                self.assertLessEqual(left + label_widget.winfo_width(), win_right)
                self.assertLessEqual(top + label_widget.winfo_height(), win_bottom)

    def test_largest_results_fit_in_the_window(self):
        # The longest texts the limits allow are 19 characters, e.g.
        # "999,999,999,899.9 %" and "-24,000,000.0 units". Anything that would
        # round to a trillion or more switches to short scientific notation.
        for values in [("0.00010000000000001", "1000000", "24"),  # 999,999,999,899.9 %
                       ("0.00010001", "1000000", "24"),   # 999,900,009,899.0 %
                       ("0.000099999999990003", "1000000", "24"),  # rounding boundary
                       ("0.000001", "1000000", "24"),   # 1.000e+14 % and 24,000,000.0 units
                       ("1000000", "0.000001", "24"),   # -24,000,000.0 units (reduction)
                       ("999,999.9", "1,000,000", "24")]:
            with self.subTest(values=values):
                self.type_values(*values)
                self.app.calculate()
                self.assert_everything_fits()


if __name__ == "__main__":
    unittest.main()
