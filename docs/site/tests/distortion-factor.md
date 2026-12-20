---
file_format: mystnb
kernelspec:
  name: python3
  display_name: Python 3
myst:
  html_meta:
    description: "Run the distortion factor model in Python with pybenford to estimate whether amounts look systematically overstated or understated."
---

# Distortion factor model

The distortion factor (DF) model estimates whether a data set looks systematically overstated or understated. Values whose absolute value is below 10 are dropped, each remaining value is collapsed to the range [10, 100), and the actual mean (AM) of the collapsed values is compared with the expected mean under Benford's Law, $90 / \ln 10 \approx 39.0865$ (Nigrini 2012, Eq. 6.7):

$$DF = \frac{AM - 39.0865}{39.0865} \quad \text{(Eq. 6.8)}, \qquad Z = \frac{DF}{0.638253 / \sqrt{N}} \quad \text{(Eqs. 6.9, 6.10)}$$

A positive DF suggests overstatement and a negative DF understatement. Multiplied by 100 it gives the extent in percent, "provided that the manipulation occurs as described for UPE and that the manipulation is consistent through the number range" (p. 144). UPE (unplanned evasion) assumes amounts are moved within the same power of ten. The model "is most affected by the first-two digits" (p. 142).

The first step is to "delete all numbers less than 10 (including negative numbers)" (Nigrini 2012, p. 144). pybenford's model drops values below 10 in absolute value and, with the default `sign_filter="all"`, keeps negative amounts as absolute values. Negative amounts carry the opposite incentive (p. 71), so to follow the book, run it on `BenfordAnalysis(data, sign_filter="positive")`.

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
result = analysis.distortion_factor()
print(result)
```

## Read the result

- `Distortion Factor`: DF as a proportion; `result.percentage` holds it in percent.
- `Z-Statistic` and `p`: the two-sided test of DF = 0. `Significant` is `Yes` when the absolute Z exceeds the two-sided critical value for `alpha`.

```{code-cell} python
print(result.direction, result.percentage, result.significant)
```

## Plot it

Plotting needs the `plot` extra: `pip install "pybenford[plot]"`.

```{code-cell} python
from pybenford import plot_distortion_factor

fig, ax = plot_distortion_factor(result)
```

## Reference

- Nigrini, M.J. (2012). *Benford's Law: Applications for Forensic Accounting, Auditing, and Fraud Detection*. Wiley. Ch. 6, "Distortion Factor Model", pp. 138-145 (Eqs. 6.7-6.10).
- API: {py:meth}`pybenford.BenfordAnalysis.distortion_factor`, {py:class}`pybenford.statistics.DistortionResult`, {py:func}`pybenford.visualization.plot_distortion_factor`.
