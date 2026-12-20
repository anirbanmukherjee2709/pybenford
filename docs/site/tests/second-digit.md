---
file_format: mystnb
kernelspec:
  name: python3
  display_name: Python 3
myst:
  html_meta:
    description: "Run the Benford's Law second digit test in Python with pybenford to detect rounding and threshold bias, with Z-statistics and Nigrini MAD conformity."
---

# Second digit test

The second digit test compares the distribution of the second significant digit (0 to 9) with Benford's Law, $P(D_2 = d_2) = \sum_{d_1=1}^{9} \log_{10}\left(1 + \frac{1}{10 d_1 + d_2}\right)$ (Nigrini 2012, Eq. 1.2).

Nigrini notes that "the second digits test works very well to detect biases in data", for example people aiming for amounts just under a control threshold, and that it has been used to detect rounding up of reported earnings (Nigrini 2012, pp. 75-76). In payments and price data an excess of second-digit 0s and 5s from round numbers "is normal and should not be a cause for concern" (p. 75).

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
result = analysis.second_digit()
print(result)
```

## Read the result

- `Z-Score` and `*`: the per-digit Z-statistic with a continuity correction (Nigrini 2012, Eq. 7.1). A `*` marks a bin whose Z exceeds the two-sided critical value for `alpha` (1.96 at the default 0.05). See [Z-statistic, chi-square and K-S](../conformity/z-chi-square-ks.md).
- `MAD`: mean absolute deviation, classified against Nigrini's second-digit critical values. See [MAD conformity levels](../conformity/mad.md).
- `SSD`: Kossovsky's distance band. `Expected by chance`: the MAD and SSD that a sample of this size, drawn from the test's expected distribution, has on average. See [SSD distance bands](../conformity/ssd.md).
- `Chi-Square` and `KS`: whole-distribution tests that take N into account, so they reject more readily as N grows. Read them alongside MAD.

## Plot it

Plotting needs the `plot` extra: `pip install "pybenford[plot]"`.

```{code-cell} python
from pybenford import plot_digit_test

fig, ax = plot_digit_test(result)
```

## Reference

- Nigrini, M.J. (2012). *Benford's Law: Applications for Forensic Accounting, Auditing, and Fraud Detection*. Wiley. Eq. 1.2; Ch. 4, "Playing Second Fiddle", pp. 75-76; Ch. 7.
- API: {py:meth}`pybenford.BenfordAnalysis.second_digit`, {py:class}`pybenford.TestResult`, {py:func}`pybenford.visualization.plot_digit_test`.
