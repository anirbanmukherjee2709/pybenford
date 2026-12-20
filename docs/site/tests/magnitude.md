---
file_format: mystnb
kernelspec:
  name: python3
  display_name: Python 3
myst:
  html_meta:
    description: "Kossovsky's order of magnitude (OOM) and order of magnitude of variability (OMV) for Benford's Law data in Python with pybenford, reported without a verdict."
---

# Order of magnitude

Benford's Law needs data that spread over several orders of magnitude. Kossovsky (2014) gives two measures of that spread:

- OOM, the order of magnitude: "A very liberal definition of this crucial and general criterion in Benford's Law is: Order Of Magnitude (OOM) = Log(Max) – Log(Min) > 3" (p. 33). He calls it "too liberal, unless the definitions of maximum and minimum values exclude outliers".
- OMV, the order of magnitude of variability: OMV = log10(90th percentile) − log10(10th percentile) > 3 (pp. 34, 187), "the more appropriate and general rule". OMV "should always constitute the criteria for compliance, not OOM" (p. 91).

In his simulations "approximately only 2.2 OMV is required" (p. 274). His US county area example has P90 = 1843.1 and P10 = 286.0, OMV 0.81 (p. 175).

**How pybenford reports it.** `BenfordAnalysis.magnitude()` computes both measures on the cleaned data and gives no pass/fail. pybenford's own reference data pass the OOM rule (5.27) but fail the OMV rule at both 3 and 2.2, yet conform to Benford's Law on the first digit; see below.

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
result = analysis.magnitude()
print(result)
```

## Read the result

- `Minimum`, `Maximum`, `P10`, `P90`: of the cleaned data. Percentiles use NumPy's default linear interpolation.
- `OOM`: `log10(maximum) - log10(minimum)`.
- `OMV`: `log10(p90) - log10(p10)`.

One record, or constant data, gives 0 for both.

## Why there is no verdict

The census county populations have an OMV of 1.68, below both 3 and 2.2, yet their first-digit MAD is close conformity:

```{code-cell} python
first = analysis.first_digit()
print(f"OMV {result.omv:.2f}   first-digit MAD {first.mad:.4f} {first.mad_conformity}")
```

A verdict built on the OMV rule would reject data that conform, and Kossovsky himself calls the OOM rule too liberal. pybenford reports the measures for information and leaves the judgement to the analyst.

## Reference

- Kossovsky, A.E. (2014). *Benford's Law: Theory, The General Law of Relative Quantities, and Forensic Fraud Detection Applications*. World Scientific. pp. 33-34, 91, 175, 187, 274.
- API: {py:meth}`pybenford.BenfordAnalysis.magnitude`, {py:class}`pybenford.MagnitudeResult`.
