---
file_format: mystnb
kernelspec:
  name: python3
  display_name: Python 3
myst:
  html_meta:
    description: "Prepare data for a Benford's Law analysis with pybenford: data profile, sign filtering, small-value cut-offs and sample size warnings."
---

# Data preparation

`BenfordAnalysis` profiles the raw data, cleans it once, and runs every test on the cleaned values.

```python
BenfordAnalysis(data, *, sign_filter="all", min_abs_value=None, drop_zero=True)
```

- `sign_filter`: `"all"` keeps every value as its absolute value, `"positive"` keeps only positive values, `"negative"` keeps only negative values (as absolute values). The primary digit tests are usually run on the positive or the negative numbers, analysed separately "because the incentive to manipulate is opposite for these types of numbers" (Nigrini 2012, p. 71), and runs the number duplication test on the large positive, small positive, small negative and large negative strata separately (p. 118). The default `"all"` pools both signs.
- `min_abs_value`: drop values whose absolute value is below this threshold.
- `drop_zero`: drop exact zeros (default `True`).
- NaN and infinite values are always dropped.

## A worked example

The data below is made up to show each cleaning step:

```{code-cell} python
:tags: [remove-cell]
import warnings

# Print warnings without the kernel's temporary file path.
warnings.formatwarning = lambda message, category, *args, **kwargs: (
    f"{category.__name__}: {message}\n"
)
```

```{code-cell} python
from pybenford import BenfordAnalysis

raw = [1250.0, -430.0, 0.0, 7.5, 88.0, float("nan"), -12.0, 5310.0] * 40
analysis = BenfordAnalysis(raw, sign_filter="positive", min_abs_value=10.0)
print(analysis.n)
print(analysis.cleaning_report)
```

The `SmallSampleWarning` above is expected. The general rule is at least 1,000 records before expecting good conformity, and no first-two digits test on fewer than 300 (Nigrini 2012, p. 20). pybenford warns when the cleaned sample is below 1,000, and when the effective sample of the first-two digits, first-three digits, second-order or summation test is below 300. A `LowExpectedCountWarning` is separate: it flags chi-square cells with an expected count below 5 (p. 21). A `MADSampleSizeWarning` says the sample is too small for the MAD conformity label of that test; see [MAD and sample size](conformity/mad.md#mad-and-sample-size).

## Data profile

Before any digit test, a data profile gives counts and totals for each stratum, which can reveal incomplete or wrong data, such as negative numbers where none should exist (Nigrini 2012, pp. 72-73). pybenford builds it from the raw data, before cleaning, so every stratum is visible:

```{code-cell} python
for stratum in analysis.profile.strata:
    print(f"{stratum.name:<15} count={stratum.count:<4} sum={stratum.total_sum:>12,.2f} "
          f"({stratum.percentage:.2f}% of records)")
```

NaN and infinite values appear as an `Invalid` stratum. The boundary between large and small values defaults to 10; {py:func}`pybenford.data_profile` takes a different `threshold` and extra boundaries that split the large positive stratum.

## Reference

- Nigrini, M.J. (2012). *Benford's Law: Applications for Forensic Accounting, Auditing, and Fraud Detection*. Wiley. Ch. 1, pp. 20-21; Ch. 4, p. 71 and "Data Profile", pp. 72-73; Ch. 6, p. 118.
- API: {py:class}`pybenford.BenfordAnalysis`, {py:class}`pybenford.CleaningReport`, {py:class}`pybenford.DataProfile`, {py:class}`pybenford.SmallSampleWarning`, {py:class}`pybenford.LowExpectedCountWarning`, {py:class}`pybenford.MADSampleSizeWarning`.
