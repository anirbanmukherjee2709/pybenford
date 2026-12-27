# pybenford

Professional-grade Benford's Law analysis toolkit for forensic accounting, auditing, and fraud detection.

[![PyPI version](https://img.shields.io/pypi/v/pybenford)](https://pypi.org/project/pybenford/)
[![Python versions](https://img.shields.io/pypi/pyversions/pybenford)](https://pypi.org/project/pybenford/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Tests](https://img.shields.io/badge/tests-433%20passing-brightgreen)]()
[![Coverage](https://img.shields.io/badge/coverage-100%25-brightgreen)]()
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25192345.svg)](https://doi.org/10.5281/zenodo.25192345)

**Documentation:** [anirbanmukherjee2709.github.io/pybenford](https://anirbanmukherjee2709.github.io/pybenford/), one page per test with worked examples.

## Why pybenford?

`pybenford` runs the digit tests, conformity measures and associated tests used in forensic accounting and auditing, with methods from Nigrini (2012) and Kossovsky (2014), and prints next to MAD and SSD the value that sampling noise alone would produce at your sample size. How it compares with benford_py and benfordslaw, run on the same data: [comparison page](https://anirbanmukherjee2709.github.io/pybenford/comparison.html). pybenford is an independent implementation and is not affiliated with or endorsed by the authors it cites.

- MAD conformity classification with the empirical thresholds of Nigrini (2012, Table 7.1) (close, acceptable, marginally acceptable, nonconformity), with the MAD expected by chance at the sample size
- SSD (sum of squared deviations) distance bands from Kossovsky (2014), with the SSD expected by chance at the sample size
- Distortion factor model for detecting overstatement vs. understatement
- Second-order test on differences of sorted values
- Summation test on the first-two digits
- Mantissa arc test (Alexander, 2009, as presented in Nigrini, 2012, Ch. 7), with the mean-vector length and its p-value
- Number duplication analysis
- Record drill-down: the input positions and original values behind any digit or digit combination
- Order-of-magnitude report (Kossovsky's OOM and OMV), information only
- Kossovsky's Digital Development Pattern test on the first and second digits
- All standard digit tests: first, second, third, first-two, first-three, last-two
- Z-statistic with Fleiss continuity correction, chi-square, Kolmogorov-Smirnov
- Publication-quality matplotlib visualizations
- Pure NumPy internals, no pandas dependency

## Installation

```bash
pip install pybenford             # analysis (numpy + scipy)
pip install "pybenford[plot]"     # analysis + matplotlib visualizations
```

Requires Python >= 3.10.

**Breaking change in 0.2.0:** matplotlib is no longer a required dependency. If you use the six `plot_*` functions, install the `[plot]` extra. On an analysis-only install, accessing a plot function — including via `from pybenford import *`, which resolves every exported name — raises an `ImportError` pointing at `pip install "pybenford[plot]"`.

## Quick Start

```python
from pybenford import BenfordAnalysis

analysis = BenfordAnalysis(data)  # list, numpy array, or pandas/polars Series
result = analysis.first_digit()
print(result)
```

Every test result prints as a formatted report. The two reports below are produced from the 3,144 county-level records (`SUMLEV == "050"`) of the US Census 2025 county population estimates, by this exact code:

```python
import csv

from pybenford import BenfordAnalysis

with open("co-est2025-alldata.csv", encoding="latin-1", newline="") as f:
    data = [
        float(row["POPESTIMATE2025"])
        for row in csv.DictReader(f)
        if row["SUMLEV"].strip() == "050"
    ]

print(BenfordAnalysis(data).first_digit())
```

> **Reproducibility note:** the census dataset ships in the GitHub repository, not in the PyPI package. Download [`examples/data/co-est2025-alldata.csv`](https://raw.githubusercontent.com/anirbanmukherjee2709/pybenford/main/examples/data/co-est2025-alldata.csv) (raw file) or clone the repo.

```
=======================================================
  First Digit Test  (n=3,144  alpha=0.05)
=======================================================
 Digit   Count   Observed   Expected   Z-Score   Sig
     1    943   29.99%    30.10%      0.11
     2    588   18.70%    17.61%      1.59
     3    382   12.15%    12.49%      0.56
     4    295    9.38%     9.69%      0.55
     5    250    7.95%     7.92%      0.04
     6    191    6.08%     6.69%      1.35
     7    175    5.57%     5.80%      0.52
     8    169    5.38%     5.12%      0.62
     9    151    4.80%     4.58%      0.57
-------------------------------------------------------
 MAD:        0.0036 — Close Conformity
 SSD:        1.98 — Ideal
 Expected by chance: MAD 0.0042, SSD 2.65
 Chi-Square: 5.6231  (critical: 15.5073) — Pass
 KS:         0.0098  (critical: 0.0242)  — Pass
=======================================================
```

For tests with many digit bins (first-two, first-three), the display shows only flagged digits instead of all 90 or 900 rows. On the same `data`:

```python
print(BenfordAnalysis(data).first_two_digits())
```

```
=======================================================
  First Two Digits Test  (n=3,144  alpha=0.05)
=======================================================
 Flagged Digits (6 of 90):
 Digit   Count   Observed   Expected   Z-Score
    35     23    0.73%     1.22%      2.43  *
    49     16    0.51%     0.88%      2.12  *
    66     33    1.05%     0.65%      2.65  *
    70     29    0.92%     0.62%      2.08  *
    75     28    0.89%     0.58%      2.22  *
    76      8    0.25%     0.57%      2.22  *
-------------------------------------------------------
 MAD:        0.0016 — Acceptable Conformity
 SSD:        3.53 — Acceptable
 Expected by chance: MAD 0.0014, SSD 3.13
 Chi-Square: 111.1969  (critical: 112.0220) — Pass
 KS:         0.0118  (critical: 0.0242)  — Pass
=======================================================
```

Z-scores are unsigned, so a flag can mark a combination that falls short of Benford (35, 49 and 76 here) as well as a spike. At alpha 0.05, "four or five" of the 90 first-two digit combinations are expected to be flagged by chance alone (Nigrini 2012, p. 151), so six flags are not a finding by themselves.

"Expected by chance" is the MAD and SSD that a sample of this size, drawn from the exact expected distribution, has on average. MAD has no N in its formula but still depends on N: a perfect Benford sample of 1,000 records usually lands in the nonconformity band on the first-two digits test. Read MAD against this value when N is in the low thousands or below.

All results are also accessible programmatically:

```python
result = analysis.first_digit()

result.mad                     # 0.0036
result.mad_conformity          # "close_conformity"
result.ssd                     # 1.98 (Kossovsky's percent scale)
result.ssd_band                # "ideal"
result.ssd_null_mean           # 2.65 (SSD expected by chance at this n)
result.mad_null_mean           # 0.0042 (MAD expected by chance at this n)
result.chi_square              # 5.6231
result.chi_square_significant  # False
result.ks_statistic            # 0.0098
result.ks_critical             # 0.0242
result.z_scores                # array of per-digit |Z| (unsigned)
result.significant_flags       # bool array of flagged digits
result.observed                # array of observed proportions
result.expected                # array of expected Benford proportions
result.digits                  # array of digit labels
result.counts                  # array of raw counts
result.n                       # number of records analyzed
result.alpha                   # significance level used
result.test_name               # e.g. "first_digit"
```

## Demo Notebook

A complete walkthrough of every test and visualization is available in [`examples/demo.ipynb`](https://github.com/anirbanmukherjee2709/pybenford/blob/main/examples/demo.ipynb). It runs against US Census county population data and shows the output of 11 tests (every test in the table below except the third digit test, plus the Digital Development Pattern), the drill-down and order-of-magnitude reports, 6 plot functions, and programmatic result access.

The same 3,144 US counties are also in a runnable Kaggle notebook, [Benford's Law forensic workflow in Python](https://www.kaggle.com/code/anmukherjee/benford-s-law-forensic-workflow-in-python). It runs the full set of digit tests, then plants a manipulation and shows which tests catch it.


## Data Preparation

```python
analysis = BenfordAnalysis(
    data,                        # list, array, or Series of numbers
    sign_filter="positive",      # "all", "positive", or "negative"
    min_abs_value=10.0,          # exclude small values (optional)
    drop_zero=True,              # exclude zeros (default: True)
)

print(analysis.profile)          # count and total per stratum
```

`sign_filter` separates income from expense items for independent analysis. The primary digit tests are usually run on positive and negative numbers separately, "because the incentive to manipulate is opposite" (Nigrini 2012, p. 71); the default `"all"` pools them as absolute values. `min_abs_value` excludes values below a minimum magnitude, since very small numbers distort digit distributions.

## Visualization

Plot functions return `(Figure, Axes)` with no side effects.

```python
from pybenford.visualization import plot_digit_test, plot_mantissa_arc

result = analysis.first_two_digits()
fig, ax = plot_digit_test(result, show_confidence=True)
fig.savefig("first_two_digits.png", dpi=150)

arc = analysis.mantissa_arc()
fig, ax = plot_mantissa_arc(arc)

from pybenford.visualization import plot_z_scores
fig, ax = plot_z_scores(result, critical_value=1.96)
```

The mantissa plots take only a `MantissaArcResult`: the old `data` argument of `plot_mantissa_arc` and raw-array input to `plot_ordered_mantissas` were removed in 0.3.0.

## Available Tests

| Method | Description | Chapter in Nigrini (2012) |
|--------|-------------|-----------|
| `first_digit()` | First significant digit (1-9) | Ch. 4 |
| `second_digit()` | Second significant digit (0-9) | Ch. 4 |
| `third_digit()` | Third significant digit (0-9) | Ch. 1 (Table 1.2) |
| `first_two_digits()` | First two digits (10-99) | Ch. 4 |
| `first_three_digits()` | First three digits (100-999) | Ch. 7 (Table 7.1) |
| `last_two_digits()` | Last two digits (00-99), uniform expected | Ch. 6 |
| `second_order()` | Digit test on sorted differences | Ch. 5 |
| `summation()` | Sum proportions vs. uniform 1/90 | Ch. 5 |
| `distortion_factor()` | Overstatement/understatement detection | Ch. 6 |
| `mantissa_arc()` | Uniformity of mantissas on unit circle | Ch. 7 |
| `chance_fit()` | MAD against random Benford samples of the same size | not in the book |
| `number_duplication()` | Most frequently duplicated values | Ch. 6 |

## Drill-Down

`drill_down(test, digits)` returns the records behind one or more bins of a digit test, the step that finds "the specific numbers that were causing the spikes" (Nigrini 2012, Ch. 6, p. 117; Fig. 6.13 on pp. 127-128 lists the amounts for one first-two digit combination, largest first). On the census `data` above, first-two digits 66 is flagged:

```python
analysis = BenfordAnalysis(data)
spike = analysis.drill_down("first_two_digits", 66)
print(len(spike.positions), "of", spike.n_tested)
print(spike.positions[:5])
print(spike.values[:5])
```

```
33 of 3144
[1797   36  326 1195 1137]
[667601. 665742. 663982.  66848.  66846.]
```

`positions` are 0-based positions in the input (for a pandas Series, use `series.iloc[spike.positions]`), `values` are the original signed values, sorted by absolute value, largest first. Accepted tests: `first_digit`, `second_digit`, `third_digit`, `first_two_digits`, `first_three_digits`, `last_two_digits` and `summation` (first-two digits). `second_order` is not accepted: its records are differences between sorted neighbours, not input rows.

## Order of Magnitude

`magnitude()` reports Kossovsky's (2014) two spread measures on the cleaned data: OOM = log10(max) − log10(min) (p. 33) and OMV = log10(P90) − log10(P10) (pp. 34, 187). Kossovsky gives OMV > 3 as the rule (p. 34) and finds about 2.2 enough in simulations (p. 274). pybenford reports both without a verdict: the census data below have OMV 1.68, under both, yet close conformity on the first-digit MAD.

```python
print(BenfordAnalysis(data).magnitude())
```

```
=======================================================
  Order of Magnitude  (n=3,144)
=======================================================
 Minimum:  52               Maximum:  9,694,934
 P10:      4,810.8          P90:      227,641.8
-------------------------------------------------------
 OOM = log10(Max) - log10(Min):   5.27
 OMV = log10(P90) - log10(P10):   1.68
-------------------------------------------------------
 Kossovsky (2014): OMV > 3 (p. 34); about 2.2 in
 simulations (p. 274). Information only.
=======================================================
```

## Digital Development Pattern

`digital_development(order=1)` runs Kossovsky's (2014, Ch. 43) Digital Development Pattern test. The data are split at integral powers of ten and each interval's digit distribution is measured on its own (p. 149). Kossovsky finds that real-life data develop from "an approximate digital equality or even predominance of high digits" in their lowest intervals to "severe inequality" in favour of low digits in their highest (p. 108). The skew is measured as ES12 (first digits 1 and 2 against Benford, p. 150) and SPD (p. 155), regressed on the interval index, and read at both ends (pp. 151-153). Edge intervals holding less than 0.1% of the data are dropped (p. 150). `order=2` runs the second-digit version with ES04 and SPD2 (pp. 160-161).

```python
print(BenfordAnalysis(data).digital_development())
```

```
=======================================================
  Digital Development Pattern  (first digit, L=5)
=======================================================
 Interval               Count   Share     ES12      SPD
 [10^1, 10^2)               2   0.06%  dropped
 [10^2, 10^3)              34   1.08%   -44.77   -10.21
 [10^3, 10^4)             701  22.30%   -26.17    -5.92
 [10^4, 10^5)           1,786  56.81%     6.04     1.55
 [10^5, 10^6)             571  18.16%    17.96     3.25
 [10^6, 10^7)              50   1.59%    40.29     6.97
-------------------------------------------------------
                     Left    Right   Sum |x|
 ES12              -44.18   +41.52    135.23
 SPD                -9.58    +7.84     27.91
-------------------------------------------------------
 Test I (endpoints):   ES12 Pass   SPD Pass
 Test II (spread):     ES12 Pass   SPD Pass
 Author's empirical thresholds (Kossovsky 2014, p. 159)
=======================================================
```

| Order | Test | ES rule | SPD rule | Page |
|-------|------|---------|----------|------|
| First digit | I (endpoints) | ES12(left) < −25% and ES12(right) > +25% | SPD(left) < −4 and SPD(right) > +5 | 159 |
| First digit | II (spread) | Σ\|ES12\| > 110% | Σ\|SPD\| > 18 | 159 |
| Second digit | III (endpoints) | ES04(left) < −2% and ES04(right) > +6% | SPD2(left) < −1.0 and SPD2(right) > +1.0 | 161 |
| Second digit | IV (spread) | Σ\|ES04\| > 15% | Σ\|SPD2\| > 3 | 161 |

All thresholds are the author's own empirical ones, set from observing many real-life data sets (p. 152). Test II and IV sums grow with the number of intervals, and the source makes no adjustment for it.

## Statistical Measures

Each digit test result includes:

- Z-statistic per digit bin (Fleiss continuity correction)
- Chi-square goodness-of-fit with critical value
- Kolmogorov-Smirnov statistic with critical value
- MAD (Mean Absolute Deviation) with the Table 7.1 conformity classification
- SSD (Sum of Squared Deviations) with Kossovsky's distance band
- The MAD and SSD expected by chance at the sample size
- Per-bin significance flags at a chosen alpha (digit tests accept the K-S confidence levels 80% to 99.99999%)

### MAD Conformity Thresholds

MAD is the preferred conformity measure because chi-square and KS become overly sensitive with large datasets: "near perfection was required for data sets of 25,000 records or more" (Nigrini 2012, p. 158). N is not in the MAD formula, but MAD is not free of sample size: small samples score worse by chance alone, and the MAD thresholds come from large data sets (p. 170). Each result reports the MAD expected by chance as `mad_null_mean`.

| Test | Close | Acceptable | Marginal | Nonconformity |
|------|-------|------------|----------|---------------|
| First digit | ≤ 0.006 | ≤ 0.012 | ≤ 0.015 | > 0.015 |
| Second digit | ≤ 0.008 | ≤ 0.010 | ≤ 0.012 | > 0.012 |
| First two digits | ≤ 0.0012 | ≤ 0.0018 | ≤ 0.0022 | > 0.0022 |
| First three digits | ≤ 0.00036 | ≤ 0.00044 | ≤ 0.00050 | > 0.00050 |

When a sample is too small for these levels, pybenford warns. Use `chance_fit()` there: it compares the MAD with random Benford samples of the same size and reports `further_than_chance`, `within_chance` or `closer_than_chance`. The last one means the digits fit better than random sampling would, which numbers made to match Benford's Law can show. None of the three is evidence of fraud.

```python
print(BenfordAnalysis(data).chance_fit("first_two_digits"))
```

### SSD Distance Bands

SSD is Kossovsky's sum of squared deviations on the percent scale, `SSD = 10000 * sum((Po - Pe)^2)` (Kossovsky 2014, p. 130). It is a distance, not a conformity test (p. 128). The bands are from p. 132; "marginal" is pybenford's label for the band Kossovsky leaves unnamed.

| Test | Ideal | Acceptable | Marginal | Non-Benford |
|------|-------|------------|----------|-------------|
| First digit | < 2 | 2 to < 25 | 25 to 100 | > 100 |
| Second digit | < 2 | 2 to < 10 | 10 to 50 | > 50 |
| First two digits | < 2 | 2 to < 10 | 10 to 50 | > 50 |
| Last two digits | < 4 | 4 to < 40 | 40 to 100 | > 100 |

Bounds are strict, following the text's "below" and "over": an SSD of exactly 2.0 on the first digit is acceptable, and exactly 100.0 is marginal (unlike MAD's inclusive bounds). The third digit, first-three digits and second-order tests have no published cutoffs and report `ssd_band == "not_applicable"`.

Even a perfect Benford sample has an expected SSD of `10000 * (1 - sum(Pe^2)) / N` (reported as `ssd_null_mean` and printed as "expected by chance"), so with fewer than a few thousand records even perfect Benford data is expected to land above the "ideal" cutoff. It is a mean, not a floor: an observed SSD can fall below it, as in the first-digit report above.

The last-two digits bands come from data with small values removed, so that the last two digits are third-order digits or later (Kossovsky drops places under 1,000 inhabitants, p. 130). To match, run the test with `min_abs_value=1000`.

## References

- Nigrini, M.J. (2012). *Benford's Law: Applications for Forensic Accounting, Auditing, and Fraud Detection*. Wiley.
- Alexander, J. (2009). *Remarks on the use of Benford's Law*. Working paper, Case Western Reserve University, Department of Mathematics and Cognitive Science.
- Miller, S.J. (Ed.) (2015). *Benford's Law: Theory and Applications*. Princeton University Press.
- Kossovsky, A.E. (2014). *Benford's Law: Theory, the General Law of Relative Quantities, and Forensic Fraud Detection Applications*. World Scientific.

## License

MIT License. See [LICENSE](LICENSE) for details.
