---
file_format: mystnb
kernelspec:
  name: python3
  display_name: Python 3
myst:
  html_meta:
    description: "pybenford vs benford_py vs benfordslaw: Benford's Law Python packages compared on features and on the same data, with every result run at build time."
---

# Comparison with benford_py and benfordslaw

This page compares pybenford with the two most complete other Benford's Law packages on PyPI, benford_py (`pip install benford-py`, imported as `benford`) and benfordslaw. It compares what each one covers and runs all three on the same 3,144 US county populations used throughout this site. The two other packages are installed at the versions below when the site is built, and every result on this page is printed by that build.

## In short

- **pybenford** covers the forensic tests described in Nigrini (2012): the data profile and sign filter, the digit tests, the second-order and summation tests, number duplication, the distortion factor model and the mantissa arc test with a p-value, with the MAD conformity bands of Nigrini (2012, Table 7.1). Its only runtime dependencies are NumPy and SciPy.
- **benford_py** covers most of the same tests and adds statistics pybenford does not have: MSE, Bhattacharyya distance, Kullback-Leibler divergence, rolling MAD and MSE, summation for first, first-two and first-three digits, and the second-order test on all five of its digit tests. Its latest PyPI release, 0.5.0, was uploaded on 2021-06-29.
- **benfordslaw** runs one digit position per object, with chi-square, K-S, a Fisher-combined p-value, and Excess MAD (Barney & Schulzke 2016), which neither of the other two packages reports. It has no second-order, summation, mantissa, duplication or first-three digits test. Its latest PyPI release, 2.1.1, was uploaded on 2026-10-22.

Release dates are from PyPI, checked on 2026-12-13.

## Versions on this page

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
# benford_py 0.5.0 calls np.log(..., where=...) without out= in its
# Kullback-Leibler helper, and NumPy warns on every test. Not a result.
warnings.filterwarnings("ignore", category=UserWarning, module=r"benford\.stats")

# The feature table below was checked against the source of these exact
# versions. A version change must fail the build until it is re-checked.
from importlib.metadata import version

assert version("benford-py") == "0.5.0", "re-verify the comparison page"
assert version("benfordslaw") == "2.1.1", "re-verify the comparison page"
```

```{code-cell} python
:tags: [remove-input]
from importlib.metadata import metadata
from IPython.display import Markdown


def runtime_requirements(dist: str) -> str:
    reqs = metadata(dist).get_all("Requires-Dist") or []
    return ", ".join(r.split(";")[0].strip() for r in reqs if "extra ==" not in r)


rows = [
    "| Distribution | Import | Version | Licence | Runtime requirements |",
    "|---|---|---|---|---|",
]
for dist, module in [
    ("pybenford", "pybenford"),
    ("benford-py", "benford"),
    ("benfordslaw", "benfordslaw"),
]:
    md = metadata(dist)
    licence = md.get("License-Expression") or md.get("License")
    rows.append(
        f"| `{dist}` | `{module}` | {md['Version']} | {licence} | {runtime_requirements(dist)} |"
    )
Markdown("\n".join(rows))
```

pybenford's plots need the optional `plot` extra (matplotlib). The table is read from each package's installed metadata. benfordslaw's `datazets` dependency downloads example data sets for `import_example()` and brings in `requests`.

## What each package covers

Checked against the source code of the versions above.

| | pybenford | benford_py | benfordslaw |
|---|---|---|---|
| First digit | yes | yes | yes |
| Second digit | yes | yes | yes, expected proportions rounded to 0.1 percentage points |
| Third digit | yes | no | yes, expected proportions rounded to 0.1 percentage points |
| First-two digits | yes | yes | yes |
| First-three digits | yes | yes | no |
| Last-two digits | yes | yes | no; single digits counted from the right (`pos=-1`, `-2`, ...) against a uniform expectation |
| Digit positions 4 and beyond | no | no | yes, against a uniform expectation |
| Second-order test | on first-two and first-three digits | on first, second, first-two, first-three and last-two digits | no |
| Summation test | first-two digits | first, first-two and first-three digits | no |
| Mantissa arc test | yes, with Rayleigh p-value | arc plot and centre of gravity, no p-value; mantissa mean, variance, skewness, kurtosis and K-S against uniform | no |
| Number duplication | yes | yes | no |
| Drill-down to the records behind a bin | yes, positions and original values, largest first | no method | no |
| Distortion factor model | yes | no | no |
| Kossovsky's Digital Development Pattern | first and second digit, Tests I to IV | no | no |
| Data profile | yes | no | no |
| Negative numbers | `sign_filter="all"`, `"positive"` or `"negative"` | `sign="all"`, `"pos"` or `"neg"` | dropped: keeps values ≥ 1, and for digit position d values ≥ 10^(d−1) (≥ 10 for first-two digits) |
| Per-digit Z-statistics | yes | yes | no |
| Chi-square | yes, against the critical value | yes, against the critical value | yes, as a p-value |
| K-S | Nigrini (2012) Eq. 7.6, on cumulative proportions | Nigrini (2012) Eq. 7.6, on cumulative proportions | `scipy.stats.ks_2samp` on the observed and expected count vectors |
| MAD with Table 7.1 conformity bands | first, second, first-two and first-three digits | first, second, first-two and first-three digits | first-two digits only; other tests are labelled from Excess MAD |
| Excess MAD | no | no | yes |
| MAD against random Benford samples of the same size | yes, `chance_fit()` on the first, second, third, first-two and first-three digits, with a p-value for a worse fit and one for a closer fit than chance | no | no; Excess MAD subtracts an approximate expected MAD, without a p-value |
| Kossovsky's SSD distance bands | first, second, first-two and last-two digits; SSD value only for the other digit tests | no | no |
| MSE, Bhattacharyya, Kullback-Leibler | no | yes | no |
| Rolling MAD and MSE | no | yes | no |
| Fisher-combined p-value | no | no | yes, chi-square with K-S |
| Significance level | digit tests: fixed list, 80% to 99.99999% (K-S table); summation and distortion factor: any `alpha` | fixed list, 80% to 99.99999% | any `alpha` |
| Small-sample warnings | yes | no | no |
| Results | frozen dataclasses with a text report | pandas DataFrames, reports printed | dict |
| Plots | six functions that return `(Figure, Axes)` | drawn by each test with `plt.show()` | `plot()` draws and returns `(fig, ax)` |

## Same data, same tests

The first digit, second digit and first-two digits tests are the three that all packages run. benford_py gets `decimals=0`, which its docstring asks for when the data are integers.

```{code-cell} python
import contextlib
import csv
import io

import benford as bf
import numpy as np
import pandas as pd
from benfordslaw import benfordslaw
from pybenford import BenfordAnalysis

with open("co-est2025-alldata.csv", encoding="latin-1", newline="") as f:
    data = [
        float(row["POPESTIMATE2025"])
        for row in csv.DictReader(f)
        if row["SUMLEV"].strip() == "050"
    ]

# pybenford: one object, one method per test
pyb = BenfordAnalysis(data)
pyb_results = {
    "first": pyb.first_digit(),
    "second": pyb.second_digit(),
    "first_two": pyb.first_two_digits(),
}

# benford_py: one object runs every test; its constructor prints a summary
with contextlib.redirect_stdout(io.StringIO()):
    bp = bf.Benford(pd.Series(data), decimals=0, confidence=95)
bp_results = {"first": bp.F1D, "second": bp.SD, "first_two": bp.F2D}

# benfordslaw: one object per digit position
bl_results = {
    key: benfordslaw(pos=pos, method="chi2", verbose="silent").fit(np.array(data))
    for key, pos in [("first", 1), ("second", 2), ("first_two", "first_two")]
}
```

```{code-cell} python
:tags: [remove-input]
import re


def bp_mad_label(test) -> str:
    """benford_py's own MAD verdict, taken from its printed report."""
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        test.report(show_plot=False)
    return re.search(r"MAD.*?: (.+?)\.\n", buffer.getvalue()).group(1)


names = {"first": "First digit", "second": "Second digit", "first_two": "First-two digits"}
rows = [
    "| Test | Package | N | MAD | MAD conformity (as reported) | Chi-square | Chi-square at 5% |",
    "|---|---|---|---|---|---|---|",
]
for key, name in names.items():
    r = pyb_results[key]
    chi_verdict = "significant" if r.chi_square_significant else "not significant"
    rows.append(
        f"| {name} | pybenford | {r.n:,} | {r.mad:.6f} | `{r.mad_conformity}` "
        f"| {r.chi_square:.4f} | {chi_verdict} (critical {r.chi_square_critical:.4f}) |"
    )
    t = bp_results[key]
    crit = t.critical_values["chi2"]
    chi_verdict = "significant" if t.chi_square > crit else "not significant"
    rows.append(
        f"| {name} | benford_py | {t.limit_N:,} | {t.MAD:.6f} | {bp_mad_label(t)} "
        f"| {t.chi_square:.4f} | {chi_verdict} (critical {crit:.4f}) |"
    )
    b = bl_results[key]
    chi_verdict = "significant" if b["P_significant"] else "not significant"
    rows.append(
        f"| {name} | benfordslaw | {b['N']:,} | {b['mad']:.6f} | {b['conformity_mad']} "
        f"| {b['t']:.4f} | {chi_verdict} (p = {b['P']:.4f}) |"
    )
Markdown("\n".join(rows))
```

On the first digit and first-two digits tests the three packages count the same digits and agree on N, MAD and chi-square. On the second digit test benfordslaw's MAD and chi-square differ from the other two, and its conformity label differs. The sections below show why.

## Why the results differ

### Expected proportions

benfordslaw stores the second and third digit expected proportions as percentages rounded to one decimal place. pybenford and benford_py compute them from Benford's formula. The second digit expectations side by side:

```{code-cell} python
exact = pyb_results["second"].expected
rounded = np.array(benfordslaw(pos=2, verbose="silent").leading_digits) / 100

print("digit  exact     benfordslaw  difference")
for digit, e, r in zip(range(10), exact, rounded):
    print(f"{digit:>5}  {e:.5f}   {r:.5f}      {r - e:+.5f}")
```

With N in the thousands, gaps of this size move MAD and chi-square, which is the second digit difference in the table above. The first digit and first-two digits expectations in benfordslaw are computed from the formula, which is why those rows agree.

### Conformity labels

pybenford and benford_py label MAD with the critical values for each test (Nigrini 2012, Table 7.1; see [MAD conformity levels](conformity/mad.md)). benfordslaw uses those bands only for the first-two digits test. For every other position it labels the result from Excess MAD, the MAD minus the MAD expected for a Benford-conforming sample of the same size (Barney & Schulzke 2016), with cut-offs at 0, 0.001 and 0.002 in its source. On the second digit test:

```{code-cell} python
second = bl_results["second"]
print(f"MAD          {second['mad']:.6f}")
print(f"Expected MAD {second['expected_mad']:.6f}")
print(f"Excess MAD   {second['excess_mad']:+.6f}")
print(f"Label        {second['conformity_mad']}")
```

The same county data are therefore "close conformity" for the second digit in pybenford and benford_py and a different band in benfordslaw. Neither reading is a computation error: they apply different rules. Excess MAD is a measure pybenford does not report.

### K-S statistic

pybenford and benford_py follow Nigrini (2012, Eq. 7.6, p. 157): the largest gap between the actual and expected cumulative proportions, compared with $C/\sqrt{N}$. benfordslaw's `method="ks"` passes the observed count vector and the expected count vector to `scipy.stats.ks_2samp`, which treats them as two samples of 9 (or 90) values each.

```{code-cell} python
first = pyb_results["first"]
print(f"pybenford   K-S {first.ks_statistic:.6f}, critical {first.ks_critical:.6f}")
print(f"benford_py  K-S {bp_results['first'].KS:.6f}, critical {bp_results['first'].critical_values['KS']:.6f}")

ks = benfordslaw(pos=1, method="ks", verbose="silent").fit(np.array(data))
print(f"benfordslaw K-S {ks['t']:.6f}, p = {ks['P']:.4f}")
```

The two statistics measure different things and are not comparable.

### Which records a test uses

benford_py turns each value into the integer `int(|x| * 10**decimals)` and reads digits from that integer. Its `decimals` default is 2, for currency. On whole numbers left at the default, every value ends in `00`, and the last-two digits test sees nothing else:

```{code-cell} python
with contextlib.redirect_stdout(io.StringIO()):
    bp_default = bf.Benford(pd.Series(data))  # decimals=2

print(bp_default.L2D.loc[[0], ["Counts", "Found"]])
```

With `decimals=0`, benford_py keeps values of at least 100 for the first-three digits test and at least 1,000 for the last-two digits test. pybenford reads the significant digits of every non-zero value, so a county of 82 people counts as 820 in the first-three digits test, and takes the last two digits of the rounded integer part:

```{code-cell} python
for name, pyb_test, bp_test in [
    ("First-three digits", pyb.first_three_digits(), bp.F3D),
    ("Last-two digits", pyb.last_two_digits(), bp.L2D),
]:
    print(f"{name:<19} pybenford N = {pyb_test.n:,}   benford_py N = {bp_test.limit_N:,}")
```

Deleting numbers below 10 is an optional step for the primary tests (Nigrini 2012, p. 71) and a suggested one for the last-two digits test (p. 129). In pybenford that is `BenfordAnalysis(data, min_abs_value=10)`; no county here is below 10. For currency, pybenford's last-two digits test needs amounts multiplied by 100 first (see [Last-two digits test](tests/last-two-digits.md)), where benford_py does this through `decimals`.

## What the others offer that pybenford does not

- **benford_py**: MSE, Bhattacharyya distance and Kullback-Leibler divergence on every test; rolling MAD and MSE over a moving window; the summation test on first and first-three digits; the second-order test on the first, second and last-two digits tests; mantissa summary statistics and a K-S test of the mantissas against the uniform distribution.
- **benfordslaw**: Excess MAD; any digit position, including positions counted from the right; a Fisher-combined chi-square and K-S p-value; built-in example data sets.

## References

- Barney, B.J. & Schulzke, K.S. (2016). "Moderating 'Cry Wolf' Events with Excess MAD in Benford's Law Research and Practice." *Journal of Forensic Accounting Research*, 1(1), A66-A90. As cited in benfordslaw's source.
- Nigrini, M.J. (2012). *Benford's Law: Applications for Forensic Accounting, Auditing, and Fraud Detection*. Wiley.
