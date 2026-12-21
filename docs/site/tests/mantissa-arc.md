---
file_format: mystnb
kernelspec:
  name: python3
  display_name: Python 3
myst:
  html_meta:
    description: "Run the mantissa arc test (Alexander 2009, as presented in Nigrini 2012) in Python with pybenford: mantissas on the unit circle and their center of gravity."
---

# Mantissa arc test

Benford's Law holds when the mantissas of the logs, $\log_{10} x \bmod 1$, are uniform on [0, 1). The mantissa arc test of Alexander (2009), as presented in Nigrini (2012, Ch. 7), maps each mantissa to a point on the unit circle and checks whether their center of gravity differs from the origin (pp. 165-167):

$$\bar{x} = \frac{1}{N}\sum \cos(2\pi m_i), \qquad \bar{y} = \frac{1}{N}\sum \sin(2\pi m_i)$$

The test is "theoretically sound" but "very sensitive", tolerating "only small deviations from Benford's Law" (Nigrini 2012, p. 170).

The test uses only the center of gravity, so a large `p_value` is not evidence of conformity on its own. Mantissas bunched at two opposite points of the circle, such as 0 and 0.5, have a center at the origin and a `p_value` near 1, yet their first digits are far from Benford. Read it with the digit tests.

**How pybenford reports it.** `L2` is the length of the mean vector, $\sqrt{\bar{x}^2 + \bar{y}^2}$. `p_value` is $e^{-N \cdot \mathrm{L2}^2}$, the upper tail of the chi-squared distribution with 2 degrees of freedom, so a small `p_value` means the mantissas are not uniform. Eq. 7.18 in Nigrini (2012) uses $L^2$ for the squared length, and his Eq. 7.19 reports the complement, $1 - e^{-L^2 N}$ (p. 167).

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
result = analysis.mantissa_arc()
print(result)
```

## Read the result

- `Gravity Center`: $(\bar{x}, \bar{y})$.
- `L Statistic`: the length of the mean vector, `result.L2` (see above).
- `Mean Angle`: the direction of the center of gravity. It has no diagnostic value when the center is near the origin.
- `P-Value`: small values reject uniform mantissas.

The mantissas are kept on the result, so the plots need nothing else:

```{code-cell} python
print(len(result.mantissas), result.mantissas.min(), result.mantissas.max())
```

## Plot it

Plotting needs the `plot` extra: `pip install "pybenford[plot]"`.

```{code-cell} python
from pybenford import plot_mantissa_arc, plot_ordered_mantissas

fig, ax = plot_mantissa_arc(result)
fig2, ax2 = plot_ordered_mantissas(result)
```

## Reference

- Nigrini, M.J. (2012). *Benford's Law: Applications for Forensic Accounting, Auditing, and Fraud Detection*. Wiley. Ch. 7, "Mantissa Arc Test", pp. 165-170 (Eqs. 7.14-7.19).
- Alexander, J. (2009). *Remarks on the use of Benford's Law*. Working paper, Case Western Reserve University, Department of Mathematics and Cognitive Science.
- API: {py:meth}`pybenford.BenfordAnalysis.mantissa_arc`, {py:class}`pybenford.statistics.MantissaArcResult`, {py:func}`pybenford.visualization.plot_mantissa_arc`, {py:func}`pybenford.visualization.plot_ordered_mantissas`.
