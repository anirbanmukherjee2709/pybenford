---
myst:
  html_meta:
    description: "Install pybenford, the Python package for Benford's Law forensic analysis, from PyPI with pip. Python 3.10+, NumPy and SciPy; matplotlib optional."
---

# Install

Install from [PyPI](https://pypi.org/project/pybenford/):

```bash
pip install pybenford             # analysis (numpy + scipy)
pip install "pybenford[plot]"     # analysis + matplotlib plots
```

pybenford needs Python 3.10 or later. The runtime dependencies are NumPy and SciPy. matplotlib is optional and comes with the `plot` extra; without it, using any `plot_*` function raises an `ImportError` that names the extra.

Check the installed version:

```python
import pybenford

print(pybenford.__version__)
```

## Input data

`BenfordAnalysis` takes any one-dimensional numeric input: a list, a tuple, a NumPy array, or a pandas or polars Series. pandas and polars are not dependencies; pybenford converts the input to a NumPy array.

## From source

```bash
git clone https://github.com/anirbanmukherjee2709/pybenford.git
cd pybenford
pip install -e ".[dev]"
```

The US Census example data used on this site ships in the repository under `examples/data/`, not in the PyPI package.
