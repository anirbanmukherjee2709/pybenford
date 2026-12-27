---
file_format: mystnb
kernelspec:
  name: python3
  display_name: Python 3
myst:
  html_meta:
    description: "Run the last-two digits test in Python with pybenford to detect number invention and rounding: uniform 1/100 expectation, Z-statistics, chi-square."
---

# Last-two digits test

The last-two digits test checks whether the last two digits (00 to 99) are uniform, each with expected proportion 0.01. It is not a Benford distribution test. It is "a powerful test for number invention", based on the fact that "the digit frequencies become uniform (equal) as we move to the right in a number" (Nigrini 2012, p. 129).

What counts as the last two digits depends on the data. The usual choice is the cents for currency and the tens and units for integers such as population counts (Nigrini 2012, p. 129). pybenford takes the last two digits of $|x|$ rounded to the nearest integer. For currency, multiply amounts by 100 first so the cents become the last two digits; pybenford warns when values have a fractional part.

No MAD thresholds exist for this test, so `mad_conformity` is `"not_applicable"`.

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
result = analysis.last_two_digits()
print(result)
```

## Read the result

- `Z-Score` and `*`: the per-digit Z-statistic with a continuity correction. A `*` marks a bin whose Z exceeds the two-sided critical value for `alpha` (1.96 at the default 0.05). See [Z-statistic, chi-square and K-S](../conformity/z-chi-square-ks.md).
- `MAD`: mean absolute deviation (reported, not classified). See [MAD conformity levels](../conformity/mad.md).
- `SSD`: Kossovsky's distance band. `Expected by chance`: the MAD and SSD that a sample of this size, drawn from the test's expected distribution, has on average. See [SSD distance bands](../conformity/ssd.md).
- `Chi-Square` and `KS`: whole-distribution tests that take N into account, so they reject more readily as N grows. Read them alongside MAD.

## Plot it

Plotting needs the `plot` extra: `pip install "pybenford[plot]"`.

```{code-cell} python
from pybenford import plot_digit_test

fig, ax = plot_digit_test(result)
```

## Reference

- Nigrini, M.J. (2012). *Benford's Law: Applications for Forensic Accounting, Auditing, and Fraud Detection*. Wiley. Ch. 6, "Last-Two Digits Test", p. 129.
- API: {py:meth}`pybenford.BenfordAnalysis.last_two_digits`, {py:class}`pybenford.TestResult`, {py:func}`pybenford.visualization.plot_digit_test`.
