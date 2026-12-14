# Spec: 0.3.1 patch release

## Why

Four small items left open after 0.3.0. None changes a computed result.

## Changes

1. `examples/demo.ipynb`, "First Two Digits Test" markdown cell: the cite
   reads "Nigrini Ch. 5". The first-two digits test is in Chapter 4,
   "Primary Benford's Law Tests" (Nigrini 2012, table of contents: Chapter 4
   starts p. 71, "First-Two Digits Test" p. 78; Chapter 5 is "Advanced
   Benford's Law Tests", p. 89). Change it to "Nigrini 2012, Ch. 4", the form
   the Number Duplication cell already uses. Markdown only, no re-execution.
2. README PyPI version badge: it already points at
   `https://img.shields.io/pypi/v/pybenford`, which reads the latest version
   from PyPI. It is not hard-coded, so no change. An old version showing is
   shields.io / GitHub image caching after a release.
   The tests badge is hard-coded; update its count to the number of tests
   pytest reports as passing after this change.
3. README "Demo Notebook" section: add a link to the Kaggle notebook
   `https://www.kaggle.com/code/anmukherjee/benford-s-law-forensic-workflow-in-python`.
   The docs site already links it (Pass 10, `docs/site/index.md`); reuse that
   description so the two match.
4. Export `DrillDownResult`, `MagnitudeResult` and `DevelopmentResult` from
   `pybenford` (import in `__init__.py`, add to `__all__`). They are the return
   types of `drill_down`, `magnitude` and `digital_development`, and users
   type-hint against them. `pybenford.core.X` keeps working.
   Docs: `docs/site/api.md` and the three test pages reference the top-level
   names, matching `TestResult` and `SummationResult`.
5. Version 0.3.1 in `pyproject.toml`; CHANGELOG `[0.3.1]` section.

Out of scope: Zenodo DOI badge. Zenodo mints the first DOI when the v0.3.1
GitHub Release is created; add the badge in a follow-up once the DOI exists.

## Tests

- `pybenford.DrillDownResult is pybenford.core.DrillDownResult`, same for the
  other two.
- The three names are in `pybenford.__all__`.
- `from pybenford import *` binds all three.
- Return types of `drill_down`, `magnitude` and `digital_development` are
  instances of the top-level classes.

## Validation gate

Run on Python 3.10 with numpy 2.2.x (the CI lint-type job resolves numpy
2.2.6, whose stubs are stricter than later numpy):

1. `pytest -q` passes, coverage stays at 100%.
2. `ruff check src tests` and `ruff format --check src tests` pass.
3. `mypy src` passes.
4. `sphinx-build -W --keep-going -b html docs/site docs/_build/html` passes.

## Follow-up: Zenodo DOI badge (after the v0.3.1 release)

Zenodo archived the v0.3.1 GitHub Release on 2026-12-14: version DOI
`10.5281/zenodo.25192346`, concept DOI `10.5281/zenodo.25192345` (record
25192345). The README badge uses the concept DOI, which always resolves to
the latest version, so it never needs updating on later releases. Badge image:
`https://zenodo.org/badge/DOI/10.5281/zenodo.25192345.svg`. README only, no
package change, no release needed.
