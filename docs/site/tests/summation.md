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

Equal sums are the theory. Nigrini adds that "experience with real-world data usually shows higher sums for the lower digits" (p. 115). Kossovsky goes further and calls the test "erroneous and misleading" (Kossovsky 2014, p. 143): sums fall from the low to the high first-two digits, "roughly by a factor of six" in his US cities data, with deterministic exponential growth series as the only exception (p. 146). So a downward slope across the 90 bins is normal. What matters is a bin that sticks out against that trend.

Nigrini computes no Z-statistic for this test (p. 95). pybenford keeps per-bin Z-scores and a chi-square on the result (`z_scores`, `significant_flags`, `chi_square`) but leaves them out of the printed report. Their variance model is for proportions of counts, not proportions of sums, and they fire on data with nothing wrong. Below, 100 samples of 3,144 values drawn log-uniformly over five whole powers of ten, a case where the expected sums are exactly equal:

```{code-cell} python
import numpy as np
from pybenford import BenfordAnalysis

rng = np.random.default_rng(0)
flagged, exceeded = [], []
for _ in range(100):
    sample = 10 ** rng.uniform(2, 7, 3144)
    r = BenfordAnalysis(sample).summation()
    flagged.append(int(r.significant_flags.sum()))
    exceeded.append(r.chi_square_significant)
print(f"mean flagged bins: {np.mean(flagged):.1f} of 90")
print(f"chi-square above its critical value: {np.mean(exceeded):.0%} of samples")
```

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
- `Expected share`: 1/90 of the grand sum per bin, the theoretical equal-sums value.
- `Largest share`: the bin with the largest sum and its share of the grand total.

Read the plot for spikes against the downward trend, then use the [number duplication test](number-duplication.md) or [drill-down](drill-down.md) to find the amounts behind a spike.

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

- Nigrini, M.J. (2012). *Benford's Law: Applications for Forensic Accounting, Auditing, and Fraud Detection*. Wiley. Ch. 5, "Summation Test", pp. 90-95; p. 115.
- Kossovsky, A.E. (2014). *Benford's Law: Theory, The General Law of Relative Quantities, and Forensic Fraud Detection Applications*. World Scientific. Ch. 41, pp. 141-146.
- API: {py:meth}`pybenford.BenfordAnalysis.summation`, {py:class}`pybenford.SummationResult`, {py:func}`pybenford.visualization.plot_summation`.
