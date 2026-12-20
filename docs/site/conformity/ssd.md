---
file_format: mystnb
kernelspec:
  name: python3
  display_name: Python 3
myst:
  html_meta:
    description: "Kossovsky's Sum of Squared Deviations (SSD) for Benford's Law: the formula, the distance bands for first, second, first-two and last-two digits, and the SSD expected by chance."
---

# SSD distance bands

The sum of squared deviations (SSD) of Kossovsky (2014, Ch. 38) is the squared distance between the actual and expected digit proportions, on the percent scale (p. 130):

$$\mathrm{SSD} = 10000 \sum_{d} (P_o - P_e)^2$$

Kossovsky is explicit that SSD is a distance, not a conformity test: "we are not seeking to measure compliance or conformity with Benford's Law" (p. 128). He calls his cutoffs "arbitrary" (p. 132). pybenford reports SSD next to MAD on every digit test result, as `ssd`, with a distance band in `ssd_band`.

## Distance bands

Kossovsky gives cutoffs for the first digits, the second digit (his "second order", the unconditional second digit, not the second-order test of differences), the first-two digits and the last-two digits (p. 132). The table below is generated from `pybenford.constants.SSD_CUTOFFS`, the values the code applies:

```{code-cell} python
:tags: [remove-input]
from IPython.display import Markdown

from pybenford.constants import SSD_CUTOFFS

labels = {
    "first": ("`first_digit`", "first digits"),
    "second": ("`second_digit`", "second order (unconditional)"),
    "first_two": ("`first_two_digits`", "first-two-digits (FTD)"),
    "last_two": ("`last_two_digits`", "last-two-digits (LTD)"),
}
rows = [
    "| pybenford method | Kossovsky's term | ideal | acceptable | marginal (our label) | non_benford |",
    "|---|---|---|---|---|---|",
]
for key, (ideal, acceptable, non_benford) in SSD_CUTOFFS.items():
    method, term = labels[key]
    rows.append(
        f"| {method} | {term} | < {ideal:g} | {ideal:g} to < {acceptable:g} "
        f"| {acceptable:g} to {non_benford:g} | > {non_benford:g} |"
    )
rows.append(
    "| `third_digit`, `first_three_digits`, `second_order` | no cutoffs given "
    "| not_applicable | | | |"
)
Markdown("\n".join(rows))
```

The bounds are strict, following the text's "below" and "over": an SSD of exactly 2.0 on the first digit is acceptable, and exactly 100.0 is marginal. This differs on purpose from MAD's inclusive bounds. "marginal" is pybenford's label for the band Kossovsky leaves unnamed.

No cutoffs exist in the texts for the third digit, the first-three digits, the second-order test or the summation test. The first three report the SSD value with `ssd_band == "not_applicable"`; the summation result has no SSD.

For the last-two digits, Kossovsky drops small values first: "those cities and town with less than 1,000 inhabitants should be eliminated" (p. 130). That way the last two digits are third-order digits or later. pybenford keeps small values unless you remove them, so to match the data the bands were set on, run the last-two digits test on `BenfordAnalysis(data, min_abs_value=1000)`.

## Expected by chance

A sample drawn from an exact Benford distribution still has a positive SSD. Its expected value is

$$E[\mathrm{SSD}] = \frac{10000 \, (1 - \sum P_e^2)}{N}$$

This is pybenford's derivation, not a source threshold; it was confirmed by a 20,000-draw simulation (NumPy seed 0). pybenford reports it as `ssd_null_mean` and prints it on the `Expected by chance` line. It is a mean, not a floor: an observed SSD often falls below it, as the census first digit does below.

| Test | E[SSD] for a perfect Benford sample | N needed for E[SSD] < ideal cutoff | P("acceptable" or better) at N = 1,000 |
| --- | --- | --- | --- |
| first digit | 8,345 / N | 4,173 | 0.99 |
| second digit | 8,988 / N | 4,494 | 0.65 |
| first-two digits | 9,830 / N | 4,916 | 0.57 |
| last-two digits | 9,900 / N | 2,475 | 1.00 |

With fewer than a few thousand records, even perfect Benford data is expected to land above the "ideal" cutoff. Compare the SSD with its expected value before reading the band.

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
for test in ("first_digit", "second_digit", "first_two_digits", "last_two_digits"):
    result = getattr(analysis, test)()
    print(
        f"{test:<18} SSD={result.ssd:6.2f}  expected={result.ssd_null_mean:5.2f}  {result.ssd_band}"
    )
```

## Reference

- Kossovsky, A.E. (2014). *Benford's Law: Theory, The General Law of Relative Quantities, and Forensic Fraud Detection Applications*. World Scientific. Ch. 38, pp. 128-133 (formula p. 130, cutoffs p. 132).
- API: {py:func}`pybenford.statistics.ssd_test`, {py:class}`pybenford.statistics.SSDResult`, {py:class}`pybenford.statistics.SSDBand`, {py:class}`pybenford.TestResult`.
