# Spec: Comparison Page (Pass 8)

**Status:** Rev 1
**Implementer:** Claude (Ani is sole commit author)
**Baseline:** `main` at `ec56fbf` (0.2.2, docs site live)
**Scope:** one executed page, `docs/site/comparison.md`, comparing pybenford
with benford_py and benfordslaw, plus the docs dependency pins it needs. No
package code changes.

## Why

Deferred from Pass 6 (`docs_site_spec.md`). People who already search for "a
Python Benford's Law package" find the two older packages first. A factual
side-by-side page answers "which one should I use?" on the site that ranks for
it.

## Packages compared

Latest PyPI releases, checked on PyPI on 2026-12-13:

| Distribution | Import | Version | Uploaded to PyPI |
|---|---|---|---|
| `benford-py` | `benford` | 0.5.0 | 2021-06-29 |
| `benfordslaw` | `benfordslaw` | 2.1.1 | 2026-10-22 |

## Decision: run them at build time

Both packages go in the `docs` dependency group with exact pins, and the page
runs them on every build, like every other page.

- For: no hand-typed output, consistent with the Pass 6 guardrail; a pin bump
  re-runs everything.
- Cost: the docs group gains pandas, `datazets` and `requests` (pulled by
  benfordslaw). Build-only; nothing changes for package users.
- Risk: benford_py has had no release since 2021, so a future pandas or NumPy
  release could break it and fail the docs build. The pins hold the two
  packages; their transitive dependencies float, as Sphinx's already do. If
  that happens, pin the breaking dependency in the docs group.
- A hidden cell asserts the installed versions equal the pins. The feature
  table is prose verified against the source of exactly these versions, so a
  version change must fail the build until the table is re-checked.

## Guardrails

- Every number on the page is printed by an executed cell. Prose does not
  restate numbers from the output; it says which way and why they differ.
- Feature claims about the other packages come from reading their installed
  source at the pinned versions (file and function named in the PR), never
  from their READMEs or memory.
- Where another package does something pybenford does not, say so.
- No roadmap claims. No "better/worse" language; describe behaviour.
- Nigrini citations use the page whose running footer follows the passage.

## Page content

1. Intro: what the page is, versions (rendered from `importlib.metadata`),
   same 3,144 county records.
2. Package facts table (executed): version, licence and runtime requirements
   from installed metadata; PyPI upload dates as dated prose.
3. Feature matrix (static, verified from source): digit tests, advanced and
   associated tests, conformity statistics, data preparation, outputs.
4. Same data, same tests (executed): first digit, second digit, first-two
   digits in all three; N, MAD, MAD label as each package reports it,
   chi-square and its 5% verdict.
5. Why results differ (executed evidence for each):
   - benfordslaw second- and third-digit expected proportions are rounded to
     0.1 percentage points.
   - benfordslaw labels conformity with Nigrini's MAD bands only for
     first-two digits; other tests use Excess MAD bands.
   - benfordslaw `method="ks"` runs `scipy.stats.ks_2samp` on the observed and
     expected count vectors; pybenford and benford_py use Nigrini's K-S on
     cumulative proportions with critical value C/sqrt(N) (C = 1.358 at 95%
     in both codebases).
   - benford_py extracts digits from `int(|x| * 10**decimals)`; its default
     `decimals=2` makes every last-two digit `00` on whole numbers, and with
     `decimals=0` its first-three and last-two tests keep only values >= 100
     and >= 1000. pybenford reads significant digits of every non-zero value
     and offers `min_abs_value` for Nigrini's optional delete-below-10 step.
6. What the others have that pybenford does not (from source).

## Other edits

- `pyproject.toml` `[dependency-groups] docs`: add `benford-py==0.5.0`,
  `benfordslaw==2.1.1`.
- `docs/site/index.md`: toctree entry and one link.
- `docs/docs_site_spec.md`: the "Deferred" line points here.

## Validation gate

1. `sphinx-build -W --keep-going -b html docs/site docs/_build/html` passes.
2. Spot-check the rendered tables against a direct run of the same calls.
3. `pytest -q`, `ruff check src tests docs/site/conf.py`,
   `ruff format --check src tests docs/site/conf.py`, `mypy src` pass.
