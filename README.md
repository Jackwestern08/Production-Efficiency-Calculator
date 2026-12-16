# Production Efficiency Calculator

A simple command-line tool that compares a current production rate with a target rate.

## Inputs
- **Current output**: units per hour
- **Target output**: units per hour
- **Operating hours**: length of one shift, in hours

## Outputs
- **Percentage improvement** = (target − current) ÷ current × 100
- **Additional units per shift** = (target − current) × operating hours
- Current and target output per shift

## Running it
Requires Python 3 only, with no extra packages.

```
python efficiency_calculator.py
```

Example: current 50, target 60, hours 8 gives **20.0 %** improvement and **80 extra units per shift**.

## Running the tests
```
python -m unittest
```
