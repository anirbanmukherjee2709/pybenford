---
file_format: mystnb
kernelspec:
  name: python3
  display_name: Python 3
myst:
  html_meta:
    description: "Run Kossovsky's Digital Development Pattern test for Benford's Law in Python with pybenford: digit skew per order of magnitude, ES12 and SPD, Tests I to IV."
---

# Digital Development Pattern

Real-life data that follow Benford's Law as a whole usually do not follow it within each order of magnitude. Kossovsky (2014) observes that the digits develop, from "an approximate digital equality or even predominance of high digits" in the lowest orders of magnitude to "severe inequality" in favour of low digits in the highest (p. 108). His Digital Development Pattern test in Ch. 43 measures that progression (pp. 149-153):

1. Split the data at integral powers of ten into intervals $[10^k, 10^{k+1})$, so 100 belongs to $[100, 1000)$ (p. 149).
2. Take the first-digit distribution of each interval as its own data set (p. 149).
3. Drop edge intervals holding "less than 0.1% of overall data", repeating inward while the next edge interval is also below it (p. 150).
4. Count the remaining intervals equally, unweighted (pp. 150, 153-154).
5. Measure each interval's skew: ES12, the observed percent of first digits 1 and 2 minus their Benford percent (p. 150), and SPD, the sum of $(O_i - B_i)/B_i$ over digits 1-2 plus $(B_i - O_i)/B_i$ over digits 3-9 (p. 155).
6. Regress the skew on the interval index $1..L$ and read the line at both ends: left $= b + a$, right $= bL + a$ (pp. 151-153).

The second-digit version uses the same partition with ES04, the observed percent of second digits 0-4 minus their Benford percent, and SPD2 with 0-4 low and 5-9 high (pp. 160-161).

## The four tests

| Order | Test | ES rule | SPD rule | Page |
| --- | --- | --- | --- | --- |
| First digit | I (endpoints) | ES12(left) < −25% and ES12(right) > +25% | SPD(left) < −4 and SPD(right) > +5 | 159 |
| First digit | II (spread) | Σ\|ES12\| > 110% | Σ\|SPD\| > 18 | 159 |
| Second digit | III (endpoints) | ES04(left) < −2% and ES04(right) > +6% | SPD2(left) < −1.0 and SPD2(right) > +1.0 | 161 |
| Second digit | IV (spread) | Σ\|ES04\| > 15% | Σ\|SPD2\| > 3 | 161 |

All thresholds are the author's empirical ones, "based on the studies and careful observations of actual results from a diverse set of real-life random data performed by the author" (p. 152). A pass means the data show the development pattern. The Test II and IV sums grow with the number of intervals; the source makes no adjustment for it.

**How pybenford computes it.** The expected proportions are pybenford's exact Benford values, not the book's rounded 47.7% and 54.7%. Interval membership uses the same significand as the digit tests, so an exact power of ten lands in the interval it starts. An empty interval between included ones is skipped but keeps its index slot in the regression, and pybenford warns. Kossovsky's own p. 162 example drops a 0.14% edge interval that his stated 0.1% rule would keep; pybenford follows the stated rule.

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
result = analysis.digital_development()
print(result)
```

The second-digit version:

```{code-cell} python
print(analysis.digital_development(order=2))
```

## Read the result

- `Interval`, `Count`, `Share`: every power-of-ten interval that has data. `dropped` marks edge intervals removed by the 0.1% rule.
- `ES12`/`SPD` (or `ES04`/`SPD2`): the skew of each included interval.
- `Left`, `Right`: the regression line read at the first and last interval. `L` in the title is the number of index slots from the first to the last included interval.
- `Sum |x|`: the sum of the absolute skews, used by Tests II and IV.

## Caveats

- Fewer than 2 intervals after the edge rule raises `ValueError`. Exactly 2 are allowed, but with a small L the slopes are "relatively large" (p. 158).
- Kossovsky says the second-digit version "should not be performed on small data sets" (p. 160), without giving a size.

## Reference

- Kossovsky, A.E. (2014). *Benford's Law: Theory, The General Law of Relative Quantities, and Forensic Fraud Detection Applications*. World Scientific. Ch. 43, pp. 149-162.
- API: {py:meth}`pybenford.BenfordAnalysis.digital_development`, {py:class}`pybenford.DevelopmentResult`, {py:data}`pybenford.constants.DDP_CUTOFFS`.
