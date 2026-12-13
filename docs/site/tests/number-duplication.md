---
file_format: mystnb
kernelspec:
  name: python3
  display_name: Python 3
myst:
  html_meta:
    description: "Run Nigrini's number duplication test in Python with pybenford: the most frequent exact amounts and their first-two digits, to explain Benford spikes."
---

# Number duplication test

The number duplication test lists the amounts that occur most often, sorted by count. Nigrini calls it "a drill-down test that identifies the specific numbers that were causing the spikes on the first-order and summation graphs" (Nigrini 2012, pp. 117-118). Usual targets include amounts behind large positive spikes on the first-two digits graph, amounts just below psychological or control thresholds, and large round numbers (p. 118). He usually runs it on each stratum of the [data profile](../data-preparation.md) separately (p. 118).

pybenford returns the `top_n` values (default 10) with their counts and first-two digits, ties broken by the larger value first.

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
result = analysis.number_duplication(top_n=10)
print(result)
```

## Read the result

- `Total Records` and `Unique Values`: how much duplication there is overall.
- Each row: the amount, how many times it occurs, and its first-two digits, to match against spikes in the [first-two digits test](first-two-digits.md) and the [summation test](summation.md).

```{code-cell} python
print(result.total_records - result.total_unique, "records share a value with another record")
```

## Reference

- Nigrini, M.J. (2012). *Benford's Law: Applications for Forensic Accounting, Auditing, and Fraud Detection*. Wiley. Ch. 6, "Number Duplication Test", pp. 117-118.
- API: {py:meth}`pybenford.BenfordAnalysis.number_duplication`, {py:class}`pybenford.DuplicationResult`.
