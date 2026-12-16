"""
Production Efficiency Calculator
--------------------------------
Compares a current production rate with a target rate (both in units per hour)
and reports:
  * the percentage improvement the target represents
  * how many additional units that gives per shift

This file holds ALL the rules and math. It is also the terminal version.
The window version (efficiency_gui.py) imports what it needs from here,
so both versions always validate, calculate and format in the same way.

Uses only Python's standard library -- nothing to install.
Run it with:  python efficiency_calculator.py
"""

import math  # built-in module; we use math.isfinite() to check inputs and results


# ---------------------------------------------------------------------------
# 0. Settings shared by both versions
# ---------------------------------------------------------------------------
MIN_VALUE = 0.000001  # smallest value accepted in any box
MAX_RATE = 1_000_000  # units per hour (the _ is just a readable thousands separator)
MAX_HOURS = 24        # hours per shift

# A DICTIONARY stores values by name instead of by position.
# Here each short key ("current") maps to the name shown to the user.
# Look a value up with square brackets: FIELD_LABELS["hours"]
FIELD_LABELS = {
    "current": "Current production rate",
    "target": "Target production rate",
    "hours": "Operating hours per shift",
}
FIELD_LIMITS = {"current": MAX_RATE, "target": MAX_RATE, "hours": MAX_HOURS}

# The order results are shown in, by both versions: (key, label, unit)
RESULT_ROWS = [
    ("improvement", "Percentage improvement", "%"),
    ("current_per_shift", "Current output per shift", "units"),
    ("target_per_shift", "Target output per shift", "units"),
    ("additional_units", "Additional units per shift", "units"),
]


# ---------------------------------------------------------------------------
# 1. Input helpers
# ---------------------------------------------------------------------------
def remove_thousands_commas(text):
    """Remove commas from a properly written number like "12,500.5".

    Commas are only allowed between groups of three digits: the first group
    may have 1-3 digits and every group after it exactly 3. So "1,000" and
    "12,500.5" are fine, but "1,00" or "10,00,000" are rejected with a
    ValueError, because we can't be sure what the user meant.
    """
    if "," not in text:
        return text  # nothing to do

    # Keep a leading + or - aside, so "-1,000" still gets the "greater than zero" message
    sign = ""
    if text[:1] in ("+", "-"):
        sign = text[0]
        text = text[1:]

    # split(".") breaks "12,500.5" into ["12,500", "5"]
    parts = text.split(".")
    whole_part = parts[0]
    decimal_part = parts[1] if len(parts) == 2 else ""

    groups = whole_part.split(",")  # "12,500" -> ["12", "500"]
    first_ok = 1 <= len(groups[0]) <= 3
    others_ok = all(len(group) == 3 for group in groups[1:])
    digits_ok = all(ch in "0123456789" for ch in whole_part.replace(",", "") + decimal_part)

    if len(parts) > 2 or not (first_ok and others_ok and digits_ok):
        raise ValueError("Commas must separate groups of three digits, e.g. 1,000 or 12,500.5.")

    result = sign + whole_part.replace(",", "")
    if len(parts) == 2:
        result += "." + decimal_part
    return result


def plain_number(value):
    """Write a limit for a message: 1000000 -> "1,000,000", 0.000001 -> "0.000001".

    ',.6f' gives commas and 6 decimal places; then we strip the trailing
    zeros (and a dangling ".") so whole numbers don't show ".000000".
    """
    return f"{value:,.6f}".rstrip("0").rstrip(".")


def parse_positive_number(text, maximum=None, minimum=None):
    """Turn text into a number greater than zero, or explain what's wrong.

    This holds the validation rules in one place so that both the terminal
    app and the GUI (efficiency_gui.py) can share them.

    'maximum=None' and 'minimum=None' are OPTIONAL arguments: if the caller
    gives a limit, values beyond it are rejected; if not, there is no limit.

    If the text is not acceptable, we 'raise' a ValueError carrying a friendly
    message. Raising an error is how a function says "I can't do this, and
    here's why". Whoever called us catches it with try/except and decides
    what to do with the message (print it, or show it in the window).
    """
    text = remove_thousands_commas(text.strip())
    try:
        value = float(text)  # turn the typed text into a number
    except ValueError:
        # float() raises ValueError for things like "abc" or a blank line.
        # 'from None' hides float()'s own, less friendly error message.
        raise ValueError("Please enter a number (e.g. 50 or 12.5).") from None

    # float() also accepts "nan" (not a number) and "inf" (infinity).
    # Neither is a real production figure, so reject anything not finite.
    # (A huge number such as 1e999 is too big to store and also becomes inf.)
    if not math.isfinite(value):
        raise ValueError(
            "Please enter a real number, not 'nan' or 'inf' "
            "(or a number too big to store, like 1e999)."
        )

    if value <= 0:
        raise ValueError("The value must be greater than zero.")

    if minimum is not None and value < minimum:
        # A tiny value like 0.0000000001 would make the percentage enormous
        raise ValueError(f"The value must be at least {plain_number(minimum)}.")

    if maximum is not None and value > maximum:
        raise ValueError(f"The value must be no more than {plain_number(maximum)}.")

    return value  # a good number: leave the function with it


def get_positive_number(prompt, maximum=None, minimum=None):
    """Keep asking until the user types a number greater than zero."""
    while True:  # loop forever until we 'return' a valid number
        try:
            return parse_positive_number(input(prompt), maximum, minimum)
        except ValueError as error:
            # 'error' holds the friendly message from parse_positive_number
            print(f"  {error}")
            # no return happened, so the loop goes round and asks again


# ---------------------------------------------------------------------------
# 2. The calculations (kept separate so they are easy to test)
# ---------------------------------------------------------------------------
def calculate_improvement_percent(current, target):
    """Percentage change from current rate to target rate."""
    return (target - current) / current * 100


def calculate_additional_units(current, target, hours):
    """Extra units produced in one shift at the target rate vs. the current rate."""
    return (target - current) * hours


def calculate_results(current, target, hours):
    """Work out all four results at full precision (nothing is rounded here).

    Returns a dictionary, e.g. results["improvement"].
    Raises ValueError if any result is too large for the computer to hold.
    The input limits (MIN_VALUE to MAX_RATE) already keep every result well
    within range, so this check is a SAFETY NET: if the limits are ever
    changed, an impossible "inf" result still can't reach the screen.
    """
    results = {
        "improvement": calculate_improvement_percent(current, target),
        "current_per_shift": current * hours,
        "target_per_shift": target * hours,
        "additional_units": calculate_additional_units(current, target, hours),
    }
    for value in results.values():
        if not math.isfinite(value):
            raise ValueError(
                "The result is too large to calculate. Check the current production rate."
            )
    return results


class InputError(ValueError):
    """A ValueError that also remembers WHICH input box caused the problem.

    'class InputError(ValueError)' means: make a new kind of error that is
    just like ValueError, plus one extra piece of information (self.field).
    The window uses self.field to move the cursor to the box that needs fixing.
    """

    def __init__(self, field, message):
        # super().__init__ lets ValueError do its normal setup with our message
        super().__init__(f"{FIELD_LABELS[field]}: {message}")
        self.field = field


def compute_results(current_text, target_text, hours_text):
    """Check the three typed texts and return a dictionary of results.

    Raises InputError (naming the box) if any text is not a valid number,
    or if the results are too large to calculate.
    """
    texts = {"current": current_text, "target": target_text, "hours": hours_text}
    numbers = {}

    for field in ["current", "target", "hours"]:  # check boxes top to bottom
        try:
            numbers[field] = parse_positive_number(texts[field], FIELD_LIMITS[field],
                                                   MIN_VALUE)
        except ValueError as error:
            raise InputError(field, str(error)) from None

    try:
        return calculate_results(numbers["current"], numbers["target"], numbers["hours"])
    except ValueError as error:
        # The safety net above was triggered. Dividing by the current rate is
        # what makes results huge, so point at that box.
        raise InputError("current", str(error)) from None


# ---------------------------------------------------------------------------
# 3. Formatting the results (only changes how numbers LOOK, never their value)
# ---------------------------------------------------------------------------
def format_number(value):
    """Turn a number into display text.

    * Normal numbers: 1 decimal place with commas    1234.56 -> "1,234.6"
    * Exactly zero: "0.0" (never the odd-looking "-0.0")
    * Tiny but NOT zero: 2 significant figures       0.00123 -> "0.0012"
      so a real (small) change is never shown as 0.0
    * Huge (a trillion or more): scientific notation 1.5e14  -> "1.500e+14"
      so the text stays short enough to fit on screen
    """
    if value == 0:
        return "0.0"
    if abs(value) < 0.05:  # would round to 0.0 with 1 decimal place
        return f"{value:.2g}"
    # Decide using the ROUNDED value, i.e. the one that would be shown.
    # Otherwise 999,999,999,999.97 would display as "1,000,000,000,000.0".
    if abs(round(value, 1)) >= 1e12:
        return f"{value:.3e}"
    return f"{value:,.1f}"


def result_note(improvement):
    """A short explanation for reductions or no change ("" otherwise)."""
    if improvement < 0:
        return "Note: the target is LOWER than current output (a reduction)."
    if improvement == 0:
        return "Note: the target equals current output (no change)."
    return ""


def format_results(results):
    """Return the display text for each result, e.g. {"improvement": "20.0 %"}."""
    texts = {}
    for key, label, unit in RESULT_ROWS:
        texts[key] = f"{format_number(results[key])} {unit}"
    return texts


# ---------------------------------------------------------------------------
# 4. Showing the results in the terminal
# ---------------------------------------------------------------------------
def display_results(results):
    """Print a neat summary in two lined-up columns.

    ':<28' means pad to 28 characters, left-aligned; ':>20' means
    right-aligned in 20 characters. That keeps long numbers lined up.
    """
    texts = format_results(results)
    print()
    print("--------------------- Results ---------------------")
    for key, label, unit in RESULT_ROWS:
        print(f"{label + ':':<28}{texts[key]:>20}")

    note = result_note(results["improvement"])
    if note:  # an empty string counts as False, so nothing prints
        print(note)
    print("---------------------------------------------------")


# ---------------------------------------------------------------------------
# 5. Main program: ties everything together
# ---------------------------------------------------------------------------
def run_calculator():
    """Ask for inputs, show results, repeat until the user says no."""
    while True:
        print()
        current = get_positive_number("Current output (units per hour): ", MAX_RATE, MIN_VALUE)
        target = get_positive_number("Target output (units per hour):  ", MAX_RATE, MIN_VALUE)
        hours = get_positive_number("Operating hours per shift:       ", MAX_HOURS, MIN_VALUE)

        try:
            results = calculate_results(current, target, hours)
        except ValueError as error:
            print(f"  {error}")
            continue  # go back to the top of the loop and ask again

        display_results(results)

        again = input("\nCalculate again? (y/n): ").strip().lower()
        if again != "y":
            print("Goodbye!")
            break  # leave the loop, which ends the program


def main():
    print("=== Production Efficiency Calculator ===")
    try:
        run_calculator()
    except (EOFError, KeyboardInterrupt):
        # EOFError: the input ended (Ctrl+Z then Enter on Windows, Ctrl+D elsewhere).
        # KeyboardInterrupt: the user pressed Ctrl+C.
        # Either way, say goodbye politely instead of showing a Python error.
        print("\nGoodbye!")


# Only run main() when this file is started directly (not when imported by tests)
if __name__ == "__main__":
    main()
