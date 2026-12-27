---
file_format: mystnb
kernelspec:
  name: python3
  display_name: Python 3
myst:
  html_meta:
    description: "Test whether data fit Benford's Law worse or better than random samples of the same size, with pybenford's chance_fit in Python. Works on small samples."
---

# Fit against chance

The [MAD conformity levels](mad.md) do not depend on sample size, and they come from large data sets. On a small sample, noise alone can push perfect Benford data into "nonconformity". `chance_fit()` asks a question that a sample of any size can answer: is this MAD different from the MAD of random Benford samples with the same number of records?

It looks at both sides:

- `further_than_chance`: sampling noise does not explain the gap from Benford's Law.
- `within_chance`: sampling noise is enough to explain it.
- `closer_than_chance`: the digits fit better than random sampling would. Numbers made to match Benford's Law can show this, because whoever makes them, a person, a script or an AI model, tends to give each digit its exact share and leaves out the noise.

## Run it

```{code-cell} python
:tags: [remove-cell]
import os
import warnings
from pathlib import Path

root = next(p for p in Path.cwd().resolve().parents if (p / "pyproject.toml").exists())
os.chdir(root / "examples" / "data")
warnings.simplefilter("ignore")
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

print(BenfordAnalysis(data).chance_fit())
```

Now 1,000 amounts that give every first-two digit combination its Benford share, rounded to whole records:

```{code-cell} python
import numpy as np

from pybenford.distributions import first_two_digits_distribution

shares = first_two_digits_distribution()
made_up = np.repeat(np.arange(10, 100), np.rint(shares * 1000).astype(int)) * 100
print(BenfordAnalysis(made_up).chance_fit())
```

`test` selects the digits (`first_digit`, `second_digit`, `third_digit`, `first_two_digits`, `first_three_digits`). `alpha` is the threshold for each side, 0.01 by default. The p-values come from 10,000 simulated samples with a fixed seed, so a result can be reproduced.

## What a small sample can show

A small sample shows large problems and misses small ones. The table plants amounts between 4,900 and 4,999, just under a 5,000 approval limit, in otherwise exact Benford data, and gives the share of 2,000 simulated samples that come out as `further_than_chance` on the first-two digits.

```{code-cell} python
:tags: [remove-input]
from IPython.display import Markdown

rng = np.random.default_rng(0)


def mads(counts, n):
    return np.abs(counts / n - shares).mean(axis=1)


rows = ["| Records | 5% planted | 10% planted | 20% planted |", "|---|---|---|---|"]
for n in (100, 300, 500, 1000, 2000):
    limit = np.quantile(mads(rng.multinomial(n, shares, size=10_000), n), 0.99)
    cells = []
    for share in (0.05, 0.10, 0.20):
        planted = round(n * share)
        counts = rng.multinomial(n - planted, shares, size=2_000)
        counts[:, 49 - 10] += planted
        cells.append(f"{np.mean(mads(counts, n) > limit):.0%}")
    rows.append(f"| {n:,} | " + " | ".join(cells) + " |")
Markdown("\n".join(rows))
```

With few records, pool months, sites or vendors that share one process before testing.

The first digit's MAD label holds up on far fewer records than the first-two digits label. This is how often exact Benford data are labelled "nonconformity", in 20,000 simulated samples:

```{code-cell} python
:tags: [remove-input]
from pybenford.constants import MAD_CONFORM
from pybenford.distributions import first_digit_distribution

rows = ["| Records | First digit | First-two digits |", "|---|---|---|"]
for n in (300, 500, 750, 1000, 1500, 2000):
    cells = []
    for name, p in (("first", first_digit_distribution()), ("first_two", shares)):
        mad = np.abs(rng.multinomial(n, p, size=20_000) / n - p).mean(axis=1)
        cells.append(f"{np.mean(mad > MAD_CONFORM[name][2]):.1%}")
    rows.append(f"| {n:,} | " + " | ".join(cells) + " |")
Markdown("\n".join(rows))
```

## Read the result with care

- No verdict is evidence of fraud. Fixed prices, recurring bills, approval limits and whole-dollar amounts all move honest data away from Benford's Law. Where you can, run the same test on an earlier period or a comparable site and look for what changed.
- `within_chance` does not clear the data. Numbers drawn at random from Benford's Law pass, and so do small problems in small samples.
- `closer_than_chance` needs the full set of records. A random part of a set that fits too well gets ordinary sampling noise back. Mixing in ordinary records, such as recurring bills, hides it too. Anyone who knows about this check can avoid it.
- `closer_than_chance` also has honest causes. Powers of 2 and Fibonacci numbers follow Benford's Law more evenly than random samples do.
- Random Benford data get one of the two flags about 2% of the time at the default `alpha`. Testing many data sets will produce some.
- On large samples nearly all real data are `further_than_chance`, because small real differences become visible. Use the [MAD conformity levels](mad.md) there.

## See also

- [MAD conformity](mad.md), [first-two digits test](../tests/first-two-digits.md) and [drill-down](../tests/drill-down.md) to the records behind a spike.
- API: {py:meth}`pybenford.BenfordAnalysis.chance_fit`, {py:class}`pybenford.ChanceFitResult`, {py:func}`pybenford.statistics.mad_null_mean`.
