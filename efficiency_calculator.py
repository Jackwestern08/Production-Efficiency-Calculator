"""
Production Efficiency Calculator
--------------------------------
Compares a current production rate with a target rate (both in units per hour)
and reports:
  * the percentage improvement the target represents
  * how many additional units that gives per shift

Uses only Python's standard library -- nothing to install.
Run it with:  python efficiency_calculator.py
"""

import math  # built-in module; we use math.isfinite() to check inputs


# ---------------------------------------------------------------------------
# 1. Input helper
# ---------------------------------------------------------------------------
def get_positive_number(prompt):
    """Keep asking until the user types a number greater than zero."""
    while True:  # loop forever until we 'return' a valid number
        text = input(prompt).strip()
        try:
            value = float(text)  # turn the typed text into a number
        except ValueError:
            # float() raises ValueError for things like "abc" or a blank line
            print("  Please enter a number (e.g. 50 or 12.5).")
            continue  # go back to the top of the loop and ask again

        # float() also accepts "nan" (not a number) and "inf" (infinity).
        # Neither is a real production figure, so reject anything not finite.
        if not math.isfinite(value):
            print("  Please enter a real number, not 'nan' or 'inf'.")
            continue

        if value <= 0:
            print("  The value must be greater than zero.")
            continue

        return value  # a good number: leave the function with it


# ---------------------------------------------------------------------------
# 2. The calculations (kept separate so they are easy to test)
# ---------------------------------------------------------------------------
def calculate_improvement_percent(current, target):
    """Percentage change from current rate to target rate."""
    return (target - current) / current * 100


def calculate_additional_units(current, target, hours):
    """Extra units produced in one shift at the target rate vs. the current rate."""
    return (target - current) * hours


# ---------------------------------------------------------------------------
# 3. Showing the results
# ---------------------------------------------------------------------------
def display_results(current, target, hours, improvement, additional_units):
    """Print a neat summary. ':>10.1f' means right-align in 10 spaces, 1 decimal."""
    print()
    print("------------------ Results ------------------")
    print(f"Current output per shift:  {current * hours:>10.1f} units")
    print(f"Target output per shift:   {target * hours:>10.1f} units")
    print(f"Percentage improvement:    {improvement:>10.1f} %")
    print(f"Additional units per shift:{additional_units:>10.1f} units")

    if improvement < 0:
        print("Note: the target is LOWER than current output (a reduction).")
    elif improvement == 0:
        print("Note: the target equals current output (no change).")
    print("---------------------------------------------")


# ---------------------------------------------------------------------------
# 4. Main program: ties everything together
# ---------------------------------------------------------------------------
def main():
    print("=== Production Efficiency Calculator ===")

    while True:
        print()
        current = get_positive_number("Current output (units per hour): ")
        target = get_positive_number("Target output (units per hour):  ")
        hours = get_positive_number("Operating hours per shift:       ")

        improvement = calculate_improvement_percent(current, target)
        additional_units = calculate_additional_units(current, target, hours)

        display_results(current, target, hours, improvement, additional_units)

        again = input("\nCalculate again? (y/n): ").strip().lower()
        if again != "y":
            print("Goodbye!")
            break  # leave the loop, which ends the program


# Only run main() when this file is started directly (not when imported by tests)
if __name__ == "__main__":
    main()
