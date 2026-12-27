---
file_format: mystnb
kernelspec:
  name: python3
  display_name: Python 3
myst:
  html_meta:
    description: "Run the Benford's Law first-two digits test (10-99) in Python with pybenford: flagged digit combinations, Z-statistics and MAD conformity."
---

# First-two digits test

The first-two digits test compares the 90 first-two digit combinations 10 to 99 with Benford's Law, $P(D_1D_2 = d) = \log_{10}(1 + 1/d)$ (Nigrini 2012, Eq. 1.3).

It is "a more focused test than the first digits test", there "to detect abnormal duplications of digits and possible biases in the data" (Nigrini 2012, p. 78). Typical findings include spikes just below control thresholds, such as 24 where expenses of \$25 and over need a voucher, and spikes at 48, 49, 98 and 99 just below psychological cutoffs such as \$500 or \$1,000 (pp. 78-79). He advises against running it on fewer than 300 records (p. 20); pybenford emits a `SmallSampleWarning` below that size. The MAD conformity label needs more records than that. Below about 1,950, sampling noise alone gives an average MAD above the Acceptable bound, so pybenford emits a `MADSampleSizeWarning`; use [`chance_fit()`](../conformity/chance-fit.md) there instead of the label.

With 90 bins, the printed report lists only the flagged combinations. The full arrays are on the result.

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
print(result)
```

## Read the result

- `Z-Score` and `*`: the per-digit Z-statistic with a continuity correction. A `*` marks a bin whose Z exceeds the two-sided critical value for `alpha` (1.96 at the default 0.05). See [Z-statistic, chi-square and K-S](../conformity/z-chi-square-ks.md).
- `MAD`: mean absolute deviation, classified against the first-two digits critical values (Nigrini 2012, Table 7.1). See [MAD conformity levels](../conformity/mad.md).
- `SSD`: Kossovsky's distance band. `Expected by chance`: the MAD and SSD that a sample of this size, drawn from the test's expected distribution, has on average. See [SSD distance bands](../conformity/ssd.md).
- `Chi-Square` and `KS`: whole-distribution tests that take N into account, so they reject more readily as N grows. Read them alongside MAD.

The full table for all 90 bins is available as arrays:

```{code-cell} python
print(len(result.digits), result.digits[:5], result.counts[:5])
```

## Plot it

Plotting needs the `plot` extra: `pip install "pybenford[plot]"`.

```{code-cell} python
from pybenford import plot_digit_test

fig, ax = plot_digit_test(result)
```

## Reference

- Nigrini, M.J. (2012). *Benford's Law: Applications for Forensic Accounting, Auditing, and Fraud Detection*. Wiley. Eq. 1.3; Ch. 1, p. 20; Ch. 4, "First-Two Digits Test", pp. 78-79; Ch. 7.
- API: {py:meth}`pybenford.BenfordAnalysis.first_two_digits`, {py:class}`pybenford.TestResult`, {py:func}`pybenford.visualization.plot_digit_test`.
