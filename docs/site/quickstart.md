---
file_format: mystnb
kernelspec:
  name: python3
  display_name: Python 3
myst:
  html_meta:
    description: "Benford's Law analysis in Python, step by step: run every pybenford test on 3,144 US county populations and read the results."
---

# Quickstart

This page runs pybenford on a real data set: the 2025 population estimates for the 3,144 US counties and county equivalents from the US Census Bureau. Every output below is produced by running the code when the site is built.

## Get the data

Download [`co-est2025-alldata.csv`](https://raw.githubusercontent.com/anirbanmukherjee2709/pybenford/main/examples/data/co-est2025-alldata.csv) from the repository (it is not in the PyPI package). The file also has state-level rows; `SUMLEV == "050"` keeps the counties.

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

```{code-cell} python
import csv

with open("co-est2025-alldata.csv", encoding="latin-1", newline="") as f:
    data = [
        float(row["POPESTIMATE2025"])
        for row in csv.DictReader(f)
        if row["SUMLEV"].strip() == "050"
    ]

print(len(data))
```

A pandas or polars Series works as input too.

## Run a test

```{code-cell} python
from pybenford import BenfordAnalysis

analysis = BenfordAnalysis(data)
print(analysis.first_two_digits())
```

The constructor cleans the data once (see [Data preparation](data-preparation.md)); every test method then runs on the cleaned values.

## Every test at a glance

```{code-cell} python
for test in (
    "first_digit",
    "second_digit",
    "third_digit",
    "first_two_digits",
    "first_three_digits",
    "last_two_digits",
    "second_order",
):
    r = getattr(analysis, test)()
    print(f"{test:<20} n={r.n:<6,} MAD={r.mad:.5f} {r.mad_conformity:<24} "
          f"flagged={int(r.significant_flags.sum())}/{len(r.digits)}")
```

Each test has its own page with the full output, how to read it, and its plot where pybenford has one:

| Method | Page |
|---|---|
| `first_digit()` | [First digit test](tests/first-digit.md) |
| `second_digit()` | [Second digit test](tests/second-digit.md) |
| `third_digit()` | [Third digit test](tests/third-digit.md) |
| `first_two_digits()` | [First-two digits test](tests/first-two-digits.md) |
| `first_three_digits()` | [First-three digits test](tests/first-three-digits.md) |
| `last_two_digits()` | [Last-two digits test](tests/last-two-digits.md) |
| `second_order()` | [Second-order test](tests/second-order.md) |
| `summation()` | [Summation test](tests/summation.md) |
| `distortion_factor()` | [Distortion factor model](tests/distortion-factor.md) |
| `mantissa_arc()` | [Mantissa arc test](tests/mantissa-arc.md) |
| `number_duplication()` | [Number duplication test](tests/number-duplication.md) |

## Plot

With the `plot` extra installed, every plot function takes a result and returns `(Figure, Axes)`. Nothing is shown or saved unless you do it:

```{code-cell} python
from pybenford import plot_digit_test

fig, ax = plot_digit_test(analysis.first_two_digits())
fig.savefig("first_two_digits.png", dpi=150)
```

```{code-cell} python
:tags: [remove-cell]
os.remove("first_two_digits.png")
```
