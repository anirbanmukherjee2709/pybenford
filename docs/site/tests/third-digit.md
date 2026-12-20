---
file_format: mystnb
kernelspec:
  name: python3
  display_name: Python 3
myst:
  html_meta:
    description: "Run a Benford's Law third digit test in Python with pybenford. Expected proportions come from Nigrini Table 1.2; no MAD thresholds are published for it."
---

# Third digit test

The third digit test compares the distribution of the third significant digit (0 to 9) with the Benford proportions in Nigrini (2012), Table 1.2. These are close to uniform: Nigrini notes that "from the third digit onward, the digit frequencies are for all practical purposes equal" (p. 129).

Nigrini's MAD critical values (Table 7.1) cover the first, second, first-two and first-three digits only. For this test pybenford still reports the MAD value, but `mad_conformity` is `"not_applicable"` and the printed label says no threshold is defined.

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
result = analysis.third_digit()
print(result)
```

## Read the result

- `Z-Score` and `*`: the per-digit Z-statistic with a continuity correction (Nigrini 2012, Eq. 7.1). A `*` marks a bin whose Z exceeds the two-sided critical value for `alpha` (1.96 at the default 0.05). See [Z-statistic, chi-square and K-S](../conformity/z-chi-square-ks.md).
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

- Nigrini, M.J. (2012). *Benford's Law: Applications for Forensic Accounting, Auditing, and Fraud Detection*. Wiley. Table 1.2; Ch. 6, p. 129; Table 7.1.
- API: {py:meth}`pybenford.BenfordAnalysis.third_digit`, {py:class}`pybenford.TestResult`, {py:func}`pybenford.visualization.plot_digit_test`.
