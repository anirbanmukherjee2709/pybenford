---
file_format: mystnb
kernelspec:
  name: python3
  display_name: Python 3
myst:
  html_meta:
    description: "Run Nigrini's Benford summation test in Python with pybenford to find abnormally large amounts: sums by first-two digits against a uniform 1/90."
---

# Summation test

The summation test groups values by their first-two digits (10 to 99) and compares each group's share of the grand total with 1/90. It rests on the fact that "the sums of all the numbers in a Benford Set with first-two digits 10, 11, 12, . . . , 99 should be equal" (Nigrini 2012, p. 90). It is there "to detect large errors": a spike points to a single very large amount or a group of repeated mid-size amounts (p. 90).

Nigrini computes no Z-statistic for this test (p. 95). pybenford reports per-bin Z-scores and a chi-square as heuristic screens only: their variance models assume proportions of counts, not proportions of sums. The printed report labels them heuristic and says "exceeds critical" or "within critical" rather than pass or fail. Read the plot and the size of the deviations, then use the [number duplication test](number-duplication.md) to find the amounts behind a spike.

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
result = analysis.summation()
print(result)
```

## Read the result

- `Grand Sum`: the total of all values with valid first-two digits.
- `Flagged Digits`: bins whose heuristic Z exceeds the critical value for `alpha`, with the sum, its share of the grand total, and the expected 1/90.
- `Chi-Square (heuristic)`: a screen, not a test of conformity.

The largest shares, from the result arrays:

```{code-cell} python
import numpy as np

top = np.argsort(result.observed)[::-1][:5]
for d, s, p in zip(result.digits[top], result.sums[top], result.observed[top]):
    print(f"{d}: {s:,.0f} ({p:.2%})")
```

## Plot it

Plotting needs the `plot` extra: `pip install "pybenford[plot]"`.

```{code-cell} python
from pybenford import plot_summation

fig, ax = plot_summation(result)
```

## Reference

- Nigrini, M.J. (2012). *Benford's Law: Applications for Forensic Accounting, Auditing, and Fraud Detection*. Wiley. Ch. 5, "Summation Test", pp. 90-95.
- API: {py:meth}`pybenford.BenfordAnalysis.summation`, {py:class}`pybenford.SummationResult`, {py:func}`pybenford.visualization.plot_summation`.
