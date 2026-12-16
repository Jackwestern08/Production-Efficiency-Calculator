# Production Efficiency Calculator

A simple tool that compares a current production rate with a target rate. It comes in two
versions, one for the terminal and one as a desktop window, and both give identical results.

## Input restrictions
| Input | Unit | Allowed range |
|---|---|---|
| Current production rate | units per hour | 0.000001 to 1,000,000 |
| Target production rate | units per hour | 0.000001 to 1,000,000 |
| Operating hours per shift | hours | 0.000001 to 24 |

Both ends of each range are allowed, so `24` hours and `1,000,000` units per hour are accepted.

**Why the limits?** They keep every result a realistic size that the computer can store and the screen can show.
- The minimum stops a tiny current rate, such as `0.0000000001`, from producing an enormous percentage.
- Results are still checked as a safety net, in case the limits are ever changed.

**Accepted number formats:** American style, with `.` as the decimal point and `,` between thousands.
- Whole numbers or decimals: `50`, `12.5`
- Thousands commas, if they're placed correctly: `1,000`, `12,500.5`, `1,000,000`
  - The first group has 1–3 digits and each later group exactly 3, so `1,00` and `10,00,000` are rejected.
- Scientific notation, such as `1e3` (1,000), is also understood.
- International formats, such as `1.000,5`, are outside the scope of this project.

**Rejected:**
- Text, blanks, zero and negative numbers
- `nan`, `inf`, and numbers too big to store (such as `1e999`)
- Anything outside the ranges above

Each rejection comes with a message explaining what to fix.

## Outputs
Both versions show the results in this order:
1. **Percentage improvement** = (target − current) ÷ current × 100
2. **Current output per shift** = current × hours
3. **Target output per shift** = target × hours
4. **Additional units per shift** = (target − current) × hours

**How numbers are displayed.** Calculations always use full precision; only the display is rounded.
- **Normal values:** 1 decimal place with commas, e.g. `1,234.6`.
- **Exactly zero:** `0.0`. It's never shown as `-0.0`.
- **Tiny but not zero** (below 0.05): 2 significant figures, e.g. `0.0012` or `-0.001`, so a real change is never hidden as `0.0`.
  - Very tiny values use scientific notation, e.g. `-1e-05` means −0.00001.
- **Very large:** anything that would show as a trillion or more uses scientific notation, e.g. `1.000e+14`.
  - The switch is decided after rounding, so a value like 999,999,999,999.97 shows as `1.000e+12`, not as an over-long `1,000,000,000,000.0`.
- **Notes:** a note explains when the target is a reduction or no change.

Example: current 50, target 60, hours 8 gives **20.0 %** improvement and **80.0 extra units per shift**.

## Version 1: terminal
Requires Python 3 only, with no extra packages.
```
python efficiency_calculator.py
```
Press Ctrl+C at any time to quit.

## Version 2: graphical window
The same calculator in a desktop window, built with tkinter, which comes with Python:
```
python efficiency_gui.py
```
- Type the three values and click **Calculate**, or press **Enter** in any box.
- **Clear** resets everything.
- If a value is invalid, a red message names the box to fix, and the cursor moves to that box.
- **Keyboard use:** Tab moves between boxes and buttons, and Enter or Space presses the highlighted button.
- The window grows to fit long results, so no digits are ever cut off.

## Version 2 improvements
Version 2 adds the window version and makes both versions more robust.

**New**
- **Window version** (`efficiency_gui.py`), using the same rules and math as the terminal version.

**Inputs**
- **Limits:** 0.000001 to 1,000,000 units per hour for both rates, and 0.000001 to 24 hours per shift.
- **Thousands commas** are accepted when correctly placed (American format).
- **Clearer error messages**, such as for `1e999` or badly placed commas.

**Results**
- **Same in both versions:** the same order, with percentage improvement first, and the same number style.
- **Rounding:** tiny changes are never shown as `0.0`, and `-0.0` never appears.
  - Rounding only affects the display; calculations keep full precision.
- **Large numbers:** they switch to scientific notation from a trillion upward, decided after rounding.
- **Safety check:** any result too large to store is refused.

**Display and controls**
- **Window:** it grows to fit the longest possible results, so no digits are cut off.
- **Terminal:** columns stay lined up, even for the longest results.
- **Keyboard:** Enter in a box calculates, and Enter on a highlighted button presses that button.
- **Quitting:** the terminal version exits politely on Ctrl+C, instead of showing an error.

**Behind the scenes**
- **Tests:** many more automated tests, covering every fix above.

## How the code is organised
- `efficiency_calculator.py`: all the rules, math and number formatting. It is also the terminal version.
- `efficiency_gui.py`: builds the window only. It imports everything else from `efficiency_calculator.py`.
- `test_efficiency_calculator.py` and `test_efficiency_gui.py`: automated tests.

## Running the tests
```
python -m unittest
```
- The window tests skip themselves on computers with no screen, or where Python was installed without tkinter.
- Some window tests briefly open an invisible window, which needs keyboard focus.
