# Production Efficiency Calculator

A Python desktop and command-line tool that shows what a production-rate target means for a shift: how large an improvement it is, and how many extra units it produces.

![Production Efficiency Calculator window showing a 43.3 % improvement from 150 to 215 units per hour over an 8-hour shift](docs/images/gui-screenshot.png)

## Overview

On a production line, improvement goals are often stated as hourly rates, for example "raise the line from 150 to 215 units per hour". Planning, staffing and reporting tend to happen per shift. Turning one into the other is simple arithmetic, but it is often done by hand or in a quick spreadsheet, where a mistyped value, a wrong formula or a silent rounding error can go unnoticed.

This calculator takes three inputs: current rate, target rate and shift length. It returns the four numbers usually needed to discuss a target:
- percentage improvement
- current output per shift
- target output per shift
- additional units per shift

It validates every input, explains anything it rejects, and gives identical results in its terminal and desktop versions.

This is a personal portfolio project, built to practise software development for engineering problems. It has not been deployed or validated in a manufacturing facility.

## Example: an illustrative scenario

*The figures below are hypothetical and show how the tool is used. They do not come from a real facility.*

A packaging line currently runs at **150 units/hour**. The team is evaluating a set of improvements, such as shorter changeovers and a faster filler, that aim to reach **215 units/hour**. The plant runs **8-hour shifts**. What does that target mean per shift?

| Input | Value |
|---|---|
| Current production rate | 150 units/hr |
| Target production rate | 215 units/hr |
| Operating hours per shift | 8 hours |

| Result | Value | How it is calculated |
|---|---|---|
| **Percentage improvement** | **43.3 %** | (215 − 150) ÷ 150 × 100 = 43.333… |
| Current output per shift | 1,200.0 units | 150 × 8 |
| Target output per shift | 1,720.0 units | 215 × 8 |
| **Additional units per shift** | **520.0 units** | (215 − 150) × 8 |

So the target is a 43.3 % rate increase, worth 520 more units every shift, if the line held that rate for the full shift. The screenshot above shows this example in the desktop version. The terminal version gives the same results:

```
=== Production Efficiency Calculator ===

Current output (units per hour): 150
Target output (units per hour):  215
Operating hours per shift:       8

--------------------- Results ---------------------
Percentage improvement:                   43.3 %
Current output per shift:          1,200.0 units
Target output per shift:           1,720.0 units
Additional units per shift:          520.0 units
---------------------------------------------------

Calculate again? (y/n): n
Goodbye!
```

## Key features

- **Two versions, one engine:** a desktop app (tkinter) and a terminal app share a single module for validation, calculation and formatting. Both always give the same answers.
- **Input validation:** rejects text, blanks, zero, negative numbers, `nan` and `inf`, and values outside realistic limits. Each rejection has a plain-language message, and the desktop version also names the field to fix.
- **Realistic limits:** rates from 0.000001 to 1,000,000 units/hour, and shifts up to 24 hours.
- **Accurate display:** calculations keep full precision, and only the display is rounded. A small real change is never shown as `0.0`, and `-0.0` never appears.
- **Notes:** results are labelled when the target is a reduction or no change.
- **Usable interface:** Enter to calculate, keyboard-accessible buttons, the cursor moved to the field with an error, and a window that grows so long results are never cut off.
- **Automated tests:** 76 unit tests, covering the calculations, validation, formatting, the terminal program and the desktop window.

## Practical use cases

- Sizing the expected gain from a proposed improvement, such as a cycle-time reduction or a new fixture, in per-shift terms.
- Comparing several what-if targets quickly during shift or capacity planning.
- Turning an hourly-rate goal into numbers that are easy to communicate to supervisors and operators.
- Checking a hand calculation or spreadsheet figure.

## Getting started

**Requirements:**
- Python 3 (tested with Python 3.15.2). No third-party packages are needed.
- The desktop version also needs tkinter. It is included with the standard Python installers for Windows and macOS; on some Linux distributions it is a separate package, such as `python3-tk`.

```
git clone https://github.com/Jackwestern08/Production-Efficiency-Calculator.git
cd Production-Efficiency-Calculator
```

On macOS and Linux, use `python3` in place of `python` in the commands below.

**Desktop version:**
```
python efficiency_gui.py
```
Enter the three values and click **Calculate**, or press **Enter**. **Clear** resets the form.

**Terminal version:**
```
python efficiency_calculator.py
```
Answer the three prompts. Type `y` to run another calculation, or press Ctrl+C to quit.

## Testing

```
python -m unittest -v
```

**All 76 automated tests passed locally** (Python 3.15.2 on Windows 11, December 2026). The tests cover:
- the formulas, including increases, reductions, no change and decimal inputs
- validation of every kind of invalid input and every limit, including values exactly at a limit
- number formatting at its edge cases: zero, tiny and very large values, and the rounding boundary
- the terminal program, simulated with substituted keyboard input
- the desktop window: results, error messages, the Clear button, keyboard behaviour, and a check that the longest possible results fit inside the window

Window tests skip themselves on machines with no display, or where tkinter is not installed.

## Technologies and skills demonstrated

**Technologies:**
- Python 3, standard library only
- tkinter / ttk (desktop GUI)
- unittest and unittest.mock (automated testing)
- Git and GitHub

**Skills:**
- **Engineering calculations in code:** translating a production metric into tested, documented functions.
- **Separation of concerns:** one logic module reused by two interfaces, so business rules are never duplicated.
- **Defensive input validation:** handling edge cases such as non-finite values, overflow, comma formats and limits.
- **Numerical presentation:** rounding for display without losing precision.
- **GUI design:** a layout with clear feedback and keyboard support.
- **Test-based verification:** regression tests for every bug fixed. Key tests were confirmed to fail when the original bug is reintroduced.
- **Iterative development:** independent code reviews, each followed by documented fixes (see the version history below).

## Project structure

```
efficiency_calculator.py        Validation, calculations and formatting; also the terminal version
efficiency_gui.py               Desktop window (tkinter); imports all logic from the module above
test_efficiency_calculator.py   Tests for the logic and the terminal program
test_efficiency_gui.py          Tests for the desktop window
docs/images/                    Screenshot used in this README
```

## Known limitations

- **Ideal rates only:** the results assume the line runs at the stated rate for the entire shift. The tool does not account for downtime, breaks, changeovers or startup losses.
- **No quality losses:** scrap and rework are not modelled, so the results count units produced, not good units.
- **Not an OEE calculation:** it compares two rates and does not measure Overall Equipment Effectiveness (availability × performance × quality).
- **One line at a time:** it handles a single rate change for a single line or process. It does not cover multi-step lines, bottlenecks or cost.

---

## Technical reference

### Formulas
| Result | Formula |
|---|---|
| Percentage improvement | (target − current) ÷ current × 100 |
| Current output per shift | current × hours |
| Target output per shift | target × hours |
| Additional units per shift | (target − current) × hours |

Both versions show the results in this order.

### Input restrictions
| Input | Unit | Allowed range (both ends included) |
|---|---|---|
| Current production rate | units per hour | 0.000001 to 1,000,000 |
| Target production rate | units per hour | 0.000001 to 1,000,000 |
| Operating hours per shift | hours | 0.000001 to 24 |

**Why the limits?**
- They keep every result a realistic size that can be stored and displayed.
- The minimum stops a tiny current rate from producing an enormous percentage.
- Results are also checked as a safety net, in case the limits are ever changed.

**Accepted formats:** American style, with `.` as the decimal point and `,` between thousands.
- Whole numbers or decimals: `50`, `12.5`
- Correctly placed thousands commas: `1,000`, `12,500.5`, `1,000,000`
  - The first group has 1–3 digits, and each later group exactly 3.
- Scientific notation, such as `1e3`, is also understood.
- International formats, such as `1.000,5`, are out of scope.

**Rejected, each with an explanatory message:**
- Text and blanks
- Zero and negative numbers
- `nan`, `inf`, and numbers too large to store (such as `1e999`)
- Badly placed commas (such as `1,00`)
- Values outside the ranges above

### Number display rules
Calculations always use full precision; only the displayed value is rounded.

| Value | Display | Example |
|---|---|---|
| Normal | 1 decimal place, thousands commas | `1,234.6` |
| Exactly zero | `0.0` (never `-0.0`) | `0.0` |
| Non-zero but below 0.05 | 2 significant figures, so it is never shown as `0.0` | `0.0012`, `-1e-05` |
| Would display as one trillion or more | Scientific notation, decided after rounding | `1.000e+12` |

### Edge cases
These are known, minor behaviours left as they are:
- A comma group starting with zero, such as `0,500`, is accepted and read as 500.
- A value too small to store, such as `1e-400`, is read as 0, so it gets the "greater than zero" message rather than the minimum-value message.
- The desktop window changes size slightly when a note or error message appears.

### Version history
**Version 1: terminal calculator**
- Command-line tool with input validation, including rejecting `nan` and `inf`.
- Unit tests for the formulas and input handling.

**Version 2: desktop app and hardening**
- **Desktop app:** added the tkinter version, with validation, calculation and formatting shared with the terminal version.
- **Inputs:** added minimum and maximum limits and comma-formatted input.
- **Results:** made the display rounding consistent, and made both versions use the same order and formatting.
- **Fixes:** stopped long results being cut off, made Enter work on focused buttons, and made the terminal quit cleanly on Ctrl+C.
- **Reviews:** two independent code reviews. All moderate findings were fixed except the leading-zero comma case (see "Edge cases"), which was left out of scope; minor cosmetic findings were left as they are.
- **Tests:** grew to 76 automated tests.
