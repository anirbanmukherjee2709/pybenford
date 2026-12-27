---
file_format: mystnb
kernelspec:
  name: python3
  display_name: Python 3
myst:
  html_meta:
    description: "Run the Benford's Law first-three digits test (100-999) in Python with pybenford, with MAD critical values and a low expected count warning."
---

# First-three digits test

The first-three digits test compares the 900 first-three digit combinations 100 to 999 with Benford's Law, $P(D_1D_2D_3 = d) = \log_{10}(1 + 1/d)$. The MAD table includes critical values for it (Nigrini 2012, Table 7.1).

With 900 bins most expected cell counts are small unless N is large. When any expected count is below 5, pybenford emits a `LowExpectedCountWarning`: the chi-square result is then unreliable. The usual requirement is that "the expected cell count is at least 5" (Nigrini 2012, p. 21). A `MADSampleSizeWarning` says that the sample is too small for the MAD label; see [MAD and sample size](../conformity/mad.md#mad-and-sample-size). The warnings in the output below are part of the real run.

MAD is not a clean substitute at this size. With 900 bins, a sample of a few thousand records drawn from an exact Benford distribution already has a MAD near the first-three digits cutoffs, so compare the MAD with the `Expected by chance` value in the report before reading its label. See [MAD conformity levels](../conformity/mad.md).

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
result = analysis.first_three_digits()
print(result)
```

## Read the result

- `Z-Score` and `*`: the per-digit Z-statistic with a continuity correction. A `*` marks a bin whose Z exceeds the two-sided critical value for `alpha` (1.96 at the default 0.05). See [Z-statistic, chi-square and K-S](../conformity/z-chi-square-ks.md).
- `MAD`: mean absolute deviation, classified against the first-three digits critical values (Nigrini 2012, Table 7.1). See [MAD conformity levels](../conformity/mad.md).
- `SSD`: Kossovsky's distance band. `Expected by chance`: the MAD and SSD that a sample of this size, drawn from the test's expected distribution, has on average. See [SSD distance bands](../conformity/ssd.md).
- `Chi-Square` and `KS`: whole-distribution tests that take N into account, so they reject more readily as N grows. Read them alongside MAD.

## Plot it

Plotting needs the `plot` extra: `pip install "pybenford[plot]"`.

```{code-cell} python
from pybenford import plot_digit_test

fig, ax = plot_digit_test(result)
```

## Reference

- Nigrini, M.J. (2012). *Benford's Law: Applications for Forensic Accounting, Auditing, and Fraud Detection*. Wiley. Ch. 1, p. 21; Table 7.1, p. 160.
- API: {py:meth}`pybenford.BenfordAnalysis.first_three_digits`, {py:class}`pybenford.TestResult`, {py:func}`pybenford.visualization.plot_digit_test`.
