# Spec: Accuracy Batch (Pass 4, targets 0.2.1)

**Status:** Rev 1
**Implementer:** Claude Code (Ani is sole author; no Claude co-author lines)
**Baseline:** `main` at `061071e`, CI green (271 tests, 100% coverage)
**Branch:** `claude/project-thread-7h95ql`
**Scope:** documentation accuracy, one new warning, `__version__`. Claude Code
edits and commits on the branch; version bump, PyPI upload, tag of 0.2.1 and
GitHub Release stay with Ani.

## Read-first instructions (mandatory, in order)

1. Read this spec completely.
2. Read `src/pybenford/__init__.py`, `src/pybenford/core.py` (`SmallSampleWarning`,
   `_run_digit_test`), `src/pybenford/statistics.py` (`mad_test`,
   `chi_square_test`, mantissa arc section), `src/pybenford/constants.py`
   (`MAD_CONFORM`), `README.md`, `CHANGELOG.md`, `docs/reference.md` §3.6 and §8,
   `tests/test_core.py`, `tests/test_statistics.py`, `tests/test_regression.py`.
3. Baseline gate from `pybenford-dev`: `pytest -q` (expect 271 passed, 100%),
   `ruff check src tests`, `ruff format --check src tests`, `mypy src`. STOP if red.

## Anti-hallucination guardrails

- Implement exactly the tasks below. Other issues found: report, don't fix.
- Do NOT edit `.github/workflows/ci.yml`; do NOT upgrade numpy.
- Do NOT run `twine upload`, push tags, or `gh release`.
- Every citation and threshold below was checked against the uploaded Nigrini
  (2012) text; do not add others without the same check.
- Notebook outputs must come from executing the notebook, never hand edits.

## Verified sources

- Mantissa arc test: Nigrini (2012) Ch. 7, pp. 165-169, credits the test to
  "Alexander (2009)", full reference in Nigrini's bibliography:
  Alexander, J. (2009). *Remarks on the use of Benford's Law*. Working paper,
  Case Western Reserve University, Department of Mathematics and Cognitive Science.
- Chi-square expected cell counts: Nigrini (2012) Ch. 1, p. 20: "The usual
  requirement is that the expected cell count is at least 5."
- MAD thresholds: `constants.MAD_CONFORM` and `docs/statistics_py_spec.md` table
  (inclusive upper bounds, `<=`). Code is the source of truth; README drifted.

## Task A — keep and complete the Alexander (2009) citation

Decision (Ani, 2026-12-12): keep Alexander (2009); add the full reference and
the pointer "as presented in Nigrini (2012), Ch. 7".

1. `README.md` feature bullet: `Mantissa arc test (Alexander, 2009, as presented
   in Nigrini, 2012, Ch. 7) with L-squared statistic`. Add the Alexander entry
   to `## References`.
2. `docs/reference.md`: §3.6 heading gets the Nigrini pointer; §8 gains the
   Alexander entry.
3. `core.py` `mantissa_arc` docstring and the `statistics.py` section comment:
   `Alexander (2009), as presented in Nigrini (2012) Ch. 7`.
4. Historical CHANGELOG entries stay as written.

## Task B — README MAD table matches the code

Replace `<` with `≤` and `>=` with `>` in the README "MAD Conformity
Thresholds" table. Values unchanged (they already match `MAD_CONFORM`).

## Task C — exact-boundary MAD test (float-safe)

In `tests/test_statistics.py`, parametrize over all four digit tests and all
three thresholds. Build `expected = zeros(k)` and `observed` with a single
non-zero entry `c`, so `sum(|obs - exp|) == c` exactly and `mad == c / k`.
Search `c` with `np.nextafter` from `threshold * k` until `c / k == threshold`
(assert found), and `c_above` as the smallest float with `c_above / k > threshold`.
Assert: at the threshold, the lower class; just above, the next class.

## Task D — `pybenford.__version__`

In `__init__.py`: `importlib.metadata.version("pybenford")`, falling back to
`"0+unknown"` on `PackageNotFoundError`. Not added to `__all__`. Test:
equals `importlib.metadata.version("pybenford")`.

## Task E — `LowExpectedCountWarning`

1. `core.py`: `class LowExpectedCountWarning(UserWarning)`, NOT a subclass of
   `SmallSampleWarning` (the census regression test treats
   `SmallSampleWarning` as an error on n = 3,144, where the first-three test
   has expected cells below 5 by design). Export from `pybenford`.
2. `_run_digit_test`: compute `expected * n`; if any cell `< 5`, warn once
   (`stacklevel=3`) with the test name, how many of `k` cells are below 5, the
   smallest expected count, and that MAD is the preferred measure (Nigrini
   Ch. 1). Applies to every digit-level test routed through `_run_digit_test`.
   The summation test's chi-square is already labelled heuristic; untouched.
   `statistics.chi_square_test` is untouched.
3. Tests: warns for first-two at n = 1,000 (min expected 4.36, Nigrini's own
   example); silent for first-digit at n = 1,000; message carries the counts.

## Task F — deprecation messages name 0.3.0

Decision (Ani, 2026-12-12): remove the deprecated mantissa-plot signatures in
0.3.0. Append "It will be removed in pybenford 0.3.0." to both
`DeprecationWarning` messages in `visualization.py`, and say so in the
docstrings. No removal now.

## Task G — demo notebook on the county set

Add `df = df[df["SUMLEV"] == 50]` (with a comment) before the profile cell in
`examples/demo.ipynb`, update any prose that cites 3,195, then execute:
`jupyter nbconvert --to notebook --execute examples/demo.ipynb --inplace`
from `examples/`. Confirm outputs show n = 3,144.

## Task H — CHANGELOG `[Unreleased]`

Added: `__version__`, `LowExpectedCountWarning`. Changed: README MAD table,
Alexander reference completed, deprecation removal scheduled for 0.3.0, demo
notebook on the county set. No version bump in this pass.

## Done criteria

- Gate green: pytest (100% coverage), ruff check, ruff format --check, mypy.
- Commits: (1) this spec, (2) implementation.
