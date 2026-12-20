---
file_format: mystnb
kernelspec:
  name: python3
  display_name: Python 3
myst:
  html_meta:
    description: "Z-statistic, chi-square and Kolmogorov-Smirnov tests for Benford's Law as computed by pybenford, with Nigrini's formulas and the excess power problem."
---

# Z-statistic, chi-square and K-S

Every digit test in pybenford reports three significance measures besides [MAD](mad.md). All three depend on N.

## Z-statistic (per digit)

The Z-statistic tests whether one digit's actual proportion (AP) differs from its expected proportion (EP), with a continuity correction (Nigrini 2012, Eq. 7.1, adapted from Fleiss 1981):

$$Z = \frac{\lvert AP - EP \rvert - \frac{1}{2N}}{\sqrt{\frac{EP(1 - EP)}{N}}}$$

Nigrini applies the correction "only when it is smaller than the first term in the numerator" (p. 150), that is, he leaves it out otherwise. pybenford instead sets Z to 0 when $\lvert AP - EP \rvert \le \frac{1}{2N}$, so in those bins its Z is lower than Nigrini's. Z is unsigned: a bin is flagged when Z exceeds the two-sided critical value for `alpha`, whether the digit is over- or under-represented. The direction is the sign of `observed - expected`.

```{code-cell} python
from scipy.stats import norm

for alpha in (0.10, 0.05, 0.01):
    print(alpha, round(float(norm.ppf(1 - alpha / 2)), 3))
```

Nigrini calls the Z-statistic "the correct test to test whether the actual proportion for a digit differs significantly from the expectation of Benford's Law" (p. 150). It judges one digit at a time, so with many bins some flags are expected by chance: at the 5 percent level, "we expect four or five significant spikes" among the 90 first-two digit combinations (p. 151). The two tests below judge the whole distribution.

## Chi-square (whole distribution)

$$\chi^2 = \sum_{i=1}^{K} \frac{(AC_i - EC_i)^2}{EC_i}$$

with actual and expected counts AC and EC and $K - 1$ degrees of freedom (Nigrini 2012, Eq. 7.5, p. 153). pybenford takes the critical value from `scipy.stats.chi2` at `alpha`. Nigrini warns that chi-square "suffers from the excess power problem": with many records it almost always exceeds the critical value, a problem that "starts being noticeable for data sets with more than 5,000 records" (p. 154).

It also needs expected counts of at least 5 per cell (p. 21). When any cell falls short, pybenford emits a `LowExpectedCountWarning`; see the [first-three digits test](../tests/first-three-digits.md) for an example.

## Kolmogorov-Smirnov (whole distribution)

K-S takes the largest absolute gap between the actual and expected cumulative proportions and compares it with $C / \sqrt{N}$ (Nigrini 2012, Eq. 7.6, p. 157, with $C = 1.36$ at the 0.05 level). pybenford uses these values of $C$, from `pybenford.constants.CRIT_KS`, keyed by confidence level:

```{code-cell} python
from pybenford.constants import CRIT_KS

for confidence, c in CRIT_KS.items():
    print(f"{confidence}%: {c}")
```

Nigrini: "The inclusion of N in the formula makes the K-S test inappropriate in real-world forensic settings" (p. 157).

The constants $C$ come from the K-S test for continuous distributions. Digit data are discrete, with 9 to 900 bins, and on discrete data the test rejects less often than `alpha` says. Simulated from an exact Benford distribution at N = 3,144:

```{code-cell} python
import numpy as np

from pybenford.distributions import first_digit_distribution, first_two_digits_distribution

rng = np.random.default_rng(0)
n = 3144
critical = CRIT_KS[95] / np.sqrt(n)
for name, p in [("first digit", first_digit_distribution()),
                ("first-two digits", first_two_digits_distribution())]:
    props = rng.multinomial(n, p, size=20_000) / n
    ks = np.abs(np.cumsum(props, axis=1) - np.cumsum(p)).max(axis=1)
    print(f"{name:<17} rejected at the nominal 5%: {np.mean(ks > critical):.1%}")
```

The test is conservative here: it rejects less often than `alpha` says, so a pass is weaker evidence than the nominal level suggests.

## Reference

- Nigrini, M.J. (2012). *Benford's Law: Applications for Forensic Accounting, Auditing, and Fraud Detection*. Wiley. Ch. 1, p. 21; Ch. 7, pp. 150-157 (Eqs. 7.1, 7.5, 7.6).
- Fleiss, J.L. (1981). *Statistical Methods for Rates and Proportions*, 2nd ed. Wiley.
