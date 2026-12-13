---
file_format: mystnb
kernelspec:
  name: python3
  display_name: Python 3
myst:
  html_meta:
    description: "Drill down from a Benford's Law digit spike to the records behind it in Python with pybenford: input positions and original values, largest first."
---

# Drill-down

A spike in a digit test is a lead, not a finding; the next step is to look at the records behind it. Nigrini (2012) describes the number duplication test as "a drill-down test that identifies the specific numbers that were causing the spikes on the first-order and summation graphs" (Ch. 6, p. 117). His Fig. 6.13 (pp. 127-128) is a query that takes one first-two digit combination and lists those amounts, "the largest amounts first".

`BenfordAnalysis.drill_down(test, digits)` does this for any digit test. It returns the input positions and original values of the records whose bin is in `digits`. There are no thresholds.

## Run it

```{code-cell} python
:tags: [remove-cell]
import os
import warnings
from pathlib import Path

root = next(p for p in Path.cwd().resolve().parents if (p / "pyproject.toml").exists())
os.chdir(root / "examples" / "data")

# Print warnings without the kernel's temporary file path.
warnings.formatwarning = lambda message, category, *args, **kwargs: (
    f"{category.__name__}: {message}\n"
)
```

The examples use the 3,144 county-level records of the US Census 2025 county population estimates. [Quickstart](../quickstart.md) says where to get the file.

```{code-cell} python
import csv

from pybenford import BenfordAnalysis

with open("co-est2025-alldata.csv", encoding="latin-1", newline="") as f:
    data = [
        float(row["POPESTIMATE2025"])
        for row in csv.DictReader(f)
        if row["SUMLEV"].strip() == "050"
    ]

analysis = BenfordAnalysis(data)
result = analysis.first_two_digits()
flagged = result.digits[result.significant_flags]
print(flagged)
```

Drill down to the records behind first-two digits 66:

```{code-cell} python
spike = analysis.drill_down("first_two_digits", 66)
print(len(spike.positions), "of", spike.n_tested)
for position, value in zip(spike.positions[:10], spike.values[:10]):
    print(f"{position:>5}  {value:>12,.0f}")
```

Several bins at once, here every flagged one:

```{code-cell} python
spikes = analysis.drill_down("first_two_digits", flagged.tolist())
print(len(spikes.positions))
print(spikes.bins[:10])
```

## Read the result

- `positions`: 0-based positions in the input after it is flattened to one NumPy array. For a pandas Series, select the rows with `series.iloc[result.positions]`.
- `values`: the original values at those positions, with their sign. With `sign_filter="negative"` they are the negative numbers as passed.
- `bins`: the bin of each record.
- `n_tested`: the number of records the test ran on, the `n` of the matching test result.

Rows are sorted by absolute value, largest first, and ties keep input order. For each bin, the number of records equals that bin's count in the matching test result:

```{code-cell} python
print(result.counts[result.digits == 66])
```

The accepted tests are `first_digit`, `second_digit`, `third_digit`, `first_two_digits`, `first_three_digits`, `last_two_digits` and `summation`, which uses the first-two digits. `second_order` raises `ValueError`: its records are differences between sorted neighbours, not input rows.

## Reference

- Nigrini, M.J. (2012). *Benford's Law: Applications for Forensic Accounting, Auditing, and Fraud Detection*. Wiley. Ch. 6, p. 117; Fig. 6.13, pp. 127-128.
- API: {py:meth}`pybenford.BenfordAnalysis.drill_down`, {py:class}`pybenford.core.DrillDownResult`.
