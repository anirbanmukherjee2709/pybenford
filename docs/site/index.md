---
myst:
  html_meta:
    google-site-verification: "-YRPFOJZLtvXFSaI1Arohi2kSV6MDedOtvQpVL3pQf8"
    description: "pybenford: Benford's Law analysis in Python for forensic accounting, auditing and fraud detection: digit tests, MAD and SSD conformity, and plots."
---

# pybenford: Benford's Law in Python

pybenford runs the Benford's Law tests used in forensic accounting, auditing and fraud detection, with methods from Nigrini (2012) and Kossovsky (2014). It is an independent implementation and is not affiliated with or endorsed by the authors it cites; see [References](references.md).

```bash
pip install pybenford
```

```python
from pybenford import BenfordAnalysis

analysis = BenfordAnalysis(amounts)   # list, NumPy array, pandas or polars Series
print(analysis.first_two_digits())
```

## What it covers

- **Digit tests**: [first digit](tests/first-digit.md), [second digit](tests/second-digit.md), [third digit](tests/third-digit.md), [first-two digits](tests/first-two-digits.md), [first-three digits](tests/first-three-digits.md), [last-two digits](tests/last-two-digits.md).
- **Advanced tests**: [second-order](tests/second-order.md), [summation](tests/summation.md), Kossovsky's [Digital Development Pattern](tests/digital-development.md).
- **Associated tests**: [number duplication](tests/number-duplication.md), [distortion factor model](tests/distortion-factor.md), [drill-down](tests/drill-down.md) to the records behind a spike, Kossovsky's [order of magnitude](tests/magnitude.md).
- **Conformity**: [MAD conformity levels](conformity/mad.md), [fit against chance](conformity/chance-fit.md) for samples of any size, [Kossovsky's SSD distance bands](conformity/ssd.md), per-digit [Z-statistics, chi-square and K-S](conformity/z-chi-square-ks.md), and the [mantissa arc test](tests/mantissa-arc.md).
- **Data preparation**: [data profile, sign filtering and sample size warnings](data-preparation.md).
- **Plots**: six matplotlib plot functions that return `(Figure, Axes)`, with the optional `plot` extra.

How pybenford compares with benford_py and benfordslaw, run on the same data: [Comparison](comparison.md).

Every example on this site runs on the 2025 population estimates of the 3,144 US counties, and every printed result is generated from the code when the site is built. Start with the [Quickstart](quickstart.md).

## Project links

- [pybenford on GitHub](https://github.com/anirbanmukherjee2709/pybenford): source code, issues and the changelog.
- [pybenford on PyPI](https://pypi.org/project/pybenford/): releases.
- [Benford's Law forensic workflow in Python](https://www.kaggle.com/code/anmukherjee/benford-s-law-forensic-workflow-in-python): a runnable Kaggle notebook that runs the full set of digit tests on the same 3,144 US counties, then plants a manipulation and shows which tests catch it.

```{toctree}
:hidden:
:caption: Start

install
quickstart
data-preparation
```

```{toctree}
:hidden:
:caption: Tests

tests/first-digit
tests/second-digit
tests/third-digit
tests/first-two-digits
tests/first-three-digits
tests/last-two-digits
tests/second-order
tests/summation
tests/number-duplication
tests/distortion-factor
tests/mantissa-arc
tests/drill-down
tests/magnitude
tests/digital-development
```

```{toctree}
:hidden:
:caption: Conformity

conformity/mad
conformity/chance-fit
conformity/ssd
conformity/z-chi-square-ks
```

```{toctree}
:hidden:
:caption: Reference

api
comparison
references
```
