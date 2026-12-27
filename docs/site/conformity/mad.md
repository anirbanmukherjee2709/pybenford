---
file_format: mystnb
kernelspec:
  name: python3
  display_name: Python 3
myst:
  html_meta:
    description: "MAD conformity levels for Benford's Law (close, acceptable, marginally acceptable, nonconformity) and how pybenford applies them."
---

# MAD conformity levels

The mean absolute deviation (MAD) is the average absolute gap between the actual and expected proportions over the $K$ bins of a test (Nigrini 2012, Eqs. 2.4 and 7.7):

$$\mathrm{MAD} = \frac{1}{K} \sum_{i=1}^{K} \lvert AP_i - EP_i \rvert$$

N does not appear in the formula. Chi-square and K-S take N into account, and as N grows they require near perfection, which makes them "somewhat impractical for real-world data", and MAD is the alternative "that ignores the number of records" (Nigrini 2012, p. 158). That makes MAD the better measure for large data sets. It does not make MAD free of sample size; see [MAD and sample size](#mad-and-sample-size) below.

## Critical values

The MAD critical values come from an analysis of 25 diverse data sets (Nigrini 2012, pp. 159-160, Table 7.1). The table below is generated from `pybenford.constants.MAD_CONFORM`, the values the code applies:

```{code-cell} python
:tags: [remove-input]
from IPython.display import Markdown

from pybenford.constants import MAD_CONFORM

labels = {  # display name and decimals, as in Table 7.1
    "first": ("First digit", 3),
    "second": ("Second digit", 3),
    "first_two": ("First-two digits", 4),
    "first_three": ("First-three digits", 5),
}
rows = [
    "| Test | Close conformity | Acceptable conformity | Marginally acceptable | Nonconformity |",
    "|---|---|---|---|---|",
]
for key, (close, acceptable, marginal) in MAD_CONFORM.items():
    name, d = labels[key]
    rows.append(
        f"| {name} | ≤ {close:.{d}f} | ≤ {acceptable:.{d}f} | ≤ {marginal:.{d}f} "
        f"| > {marginal:.{d}f} |"
    )
Markdown("\n".join(rows))
```

Each bound is inclusive: a MAD equal to a boundary goes to the better zone. Table 7.1 writes the ranges as "0.006 to 0.012" and does not say which zone a boundary value belongs to.

The third digit and last-two digits tests have no published MAD critical values. pybenford reports their MAD with `mad_conformity == "not_applicable"`. The second-order test is labelled with the first-two digits values, although "more liberal conformity bounds" are suggested for it, without numbers (Nigrini 2012, pp. 99-100); see [Second-order test](../tests/second-order.md).

## MAD and sample size

A sample drawn from an exact Benford distribution still has a positive MAD, and that MAD shrinks roughly as $1/\sqrt{N}$. The critical values "were based on the deviations found in several large and diverse real-world data sets" (Nigrini 2012, p. 170), and for a small data set "the MAD should be given a little slack" (p. 288). pybenford reports the expected MAD of such a sample as `mad_null_mean`, printed as `Expected by chance`. Each bin count is binomial, and the binomial mean absolute deviation has an exact closed form (de Moivre), so the value is exact, not simulated.

The labels that perfect Benford samples get, from 20,000 simulated samples per row:

```{code-cell} python
:tags: [remove-input]
import numpy as np
from IPython.display import Markdown

from pybenford.constants import MAD_CONFORM
from pybenford.distributions import (
    first_digit_distribution,
    first_three_digits_distribution,
    first_two_digits_distribution,
)
from pybenford.statistics import mad_null_mean

rng = np.random.default_rng(0)
tests = [
    ("First digit", "first", first_digit_distribution()),
    ("First-two digits", "first_two", first_two_digits_distribution()),
    ("First-three digits", "first_three", first_three_digits_distribution()),
]
rows = [
    "| Test | N | Expected MAD | Close | Acceptable | Marginally acceptable | Nonconformity |",
    "|---|---|---|---|---|---|---|",
]
for name, key, p in tests:
    close, acceptable, marginal = MAD_CONFORM[key]
    for n in (1_000, 3_144, 10_000):
        mad = np.abs(rng.multinomial(n, p, size=20_000) / n - p).mean(axis=1)
        zone = np.select([mad <= close, mad <= acceptable, mad <= marginal], [0, 1, 2], 3)
        share = np.bincount(zone, minlength=4) / zone.size
        rows.append(
            f"| {name} | {n:,} | {mad_null_mean(p, n):.5f} | "
            + " | ".join(f"{x:.0%}" for x in share)
            + " |"
        )
Markdown("\n".join(rows))
```

At a few thousand records, a perfect Benford sample rarely earns "close conformity" on the first-two or first-three digits. pybenford emits a `MADSampleSizeWarning` when the MAD expected by chance is above the Acceptable bound of the test. Compare MAD with `Expected by chance` before reading its label: a MAD near that value is what sampling noise alone produces. [`chance_fit()`](chance-fit.md) makes that comparison for you and works at any sample size.

## When tests disagree

The first, second, first-two and first-three digit tests can reach different conclusions. "A conservative approach would be to use the most pessimistic conclusion" (Nigrini 2012, p. 160).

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

On the 3,144 US county populations used throughout this site:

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
for test in ("first_digit", "second_digit", "first_two_digits", "first_three_digits"):
    result = getattr(analysis, test)()
    print(
        f"{test:<20} MAD={result.mad:.5f}  expected by chance={result.mad_null_mean:.5f}"
        f"  {result.mad_conformity}"
    )
```

Here the first-two and first-three digits labels are lower than the first digit label, but both MADs are only slightly above what a perfect Benford sample of 3,144 records has by chance. The most pessimistic label would call these data marginally acceptable, but the table above shows that perfect Benford data of this size get the same first-two and first-three digits labels most of the time.

## Reference

- Nigrini, M.J. (2012). *Benford's Law: Applications for Forensic Accounting, Auditing, and Fraud Detection*. Wiley. Eq. 2.4; Ch. 7, "Mean Absolute Deviation Test", pp. 158-160 (Eq. 7.7, Table 7.1), p. 170; Ch. 12, p. 288.
- Drake, P.D. & Nigrini, M.J. (2000). "Computer Assisted Analytical Procedures Using Benford's Law." *Journal of Accounting Education*, 18, 127-146. Earlier MAD guidelines that Table 7.1 updates.
