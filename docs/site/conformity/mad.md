---
file_format: mystnb
kernelspec:
  name: python3
  display_name: Python 3
myst:
  html_meta:
    description: "Nigrini MAD conformity levels for Benford's Law (close, acceptable, marginally acceptable, nonconformity) and how pybenford applies them."
---

# MAD conformity levels

The mean absolute deviation (MAD) is the average absolute gap between the actual and expected proportions over the $K$ bins of a test (Nigrini 2012, Eqs. 2.4 and 7.7):

$$\mathrm{MAD} = \frac{1}{K} \sum_{i=1}^{K} \lvert AP_i - EP_i \rvert$$

N does not appear in the formula. Chi-square and K-S take N into account, and as N grows they require near perfection: Nigrini calls them "somewhat impractical for real-world data" and proposes MAD as the test "that ignores the number of records" (p. 158).

## Critical values

Nigrini derived MAD critical values from an analysis of 25 diverse data sets (Nigrini 2012, pp. 159-160, Table 7.1). The table below is generated from `pybenford.constants.MAD_CONFORM`, the values the code applies:

```{code-cell} python
:tags: [remove-input]
from IPython.display import Markdown

from pybenford.constants import MAD_CONFORM

labels = {  # display name and decimals, as in Nigrini's Table 7.1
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

Each bound is inclusive: a MAD equal to a boundary goes to the better zone. Nigrini's table writes the ranges as "0.006 to 0.012" and does not say which zone a boundary value belongs to.

The third digit and last-two digits tests have no published MAD critical values. pybenford reports their MAD with `mad_conformity == "not_applicable"`. The second-order test is labelled with the first-two digits values, although Nigrini suggests "more liberal conformity bounds" for it without giving numbers (pp. 99-100); see [Second-order test](../tests/second-order.md).

## When tests disagree

The first, second, first-two and first-three digit tests can reach different conclusions. Nigrini: "A conservative approach would be to use the most pessimistic conclusion" (p. 160).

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
    print(f"{test:<20} MAD={result.mad:.5f}  {result.mad_conformity}")
```

## Reference

- Nigrini, M.J. (2012). *Benford's Law: Applications for Forensic Accounting, Auditing, and Fraud Detection*. Wiley. Eq. 2.4; Ch. 7, "Mean Absolute Deviation Test", pp. 158-160 (Eq. 7.7, Table 7.1).
- Drake, P.D. & Nigrini, M.J. (2000). "Computer Assisted Analytical Procedures Using Benford's Law." *Journal of Accounting Education*, 18, 127-146. Earlier MAD guidelines that Table 7.1 updates.
