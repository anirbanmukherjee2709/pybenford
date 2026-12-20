---
file_format: mystnb
kernelspec:
  name: python3
  display_name: Python 3
myst:
  html_meta:
    description: "Run Nigrini's Benford second-order test in Python with pybenford: first-two digits of the differences between sorted values, and how to read it."
---

# Second-order test

The second-order test sorts the values, takes the differences between consecutive values, and runs a first-two digits test (or first-three, with `digits="first_three"`) on those differences. Ties give zero differences, which are dropped, so N is smaller than for the other tests.

Nigrini expects "almost Benford" results most of the time, and suggests reading the result with judgment or with MAD using "more liberal conformity bounds" than for the first-two digits test (Nigrini 2012, pp. 99-100). He gives no numbers for those bounds. pybenford labels the MAD with the standard first-two (or first-three) digits critical values, so a `Nonconformity` label here is not a finding by itself.

For discrete data such as integer counts the result has a different shape: "a series of large spikes on the prime first-two digits" (p. 113), with the largest spike expected at 10 and smaller ones at 20, 30 and so on (p. 114). County populations are integers, so the census run below shows that pattern.

For such integer data the test can also detect when the values were multiplied by a constant that is not a power of 10, because the spikes no longer fall on 10, 20, 30 and so on. The first-order tests cannot detect this "when the original data conforms to Benford's Law" (p. 114).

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
result = analysis.second_order()
print(result)
```

## Read the result

- `Z-Score` and `*`: the per-digit Z-statistic with a continuity correction (Nigrini 2012, Eq. 7.1). A `*` marks a bin whose Z exceeds the two-sided critical value for `alpha` (1.96 at the default 0.05). See [Z-statistic, chi-square and K-S](../conformity/z-chi-square-ks.md).
- `MAD`: mean absolute deviation, labelled with the standard first-two digits critical values (see above). See [MAD conformity levels](../conformity/mad.md).
- `SSD`: Kossovsky's distance band. `Expected by chance`: the MAD and SSD that a sample of this size, drawn from the test's expected distribution, has on average. See [SSD distance bands](../conformity/ssd.md).
- `Chi-Square` and `KS`: whole-distribution tests that take N into account, so they reject more readily as N grows. Read them alongside MAD.

## Plot it

Plotting needs the `plot` extra: `pip install "pybenford[plot]"`.

```{code-cell} python
from pybenford import plot_digit_test

fig, ax = plot_digit_test(result)
```

## Reference

- Nigrini, M.J. (2012). *Benford's Law: Applications for Forensic Accounting, Auditing, and Fraud Detection*. Wiley. Ch. 5, "Second-Order Test", pp. 97-100; "Scale Invariance and the Second-Order Test", pp. 113-114.
- API: {py:meth}`pybenford.BenfordAnalysis.second_order`, {py:func}`pybenford.second_order_differences`, {py:class}`pybenford.TestResult`.
