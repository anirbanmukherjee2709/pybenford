# Spec: Published-Error Fixes (Pass 7, targets 0.2.2)

**Status:** Rev 1
**Implementer:** Claude Code (Ani is sole author; no Claude co-author lines)
**Baseline:** `main` at `5130254`, CI green (288 tests, 100% coverage)
**Scope:** correct published values and citations in the README and source
comments. No behaviour change. Version bump to 0.2.2 and a CHANGELOG section;
tag, PyPI publish and GitHub Release stay with Ani.

## Read-first instructions (mandatory, in order)

1. Read this spec completely.
2. Read `README.md` ("All results are also accessible programmatically" block,
   "Available Tests" table), `src/pybenford/constants.py`
   (`MIN_EXPECTED_CELL_COUNT`), `tests/test_core.py` (low expected count
   section), `CHANGELOG.md`, `pyproject.toml`.
3. Baseline gate: `pytest -q` (288 passed, 100%), `ruff check src tests`,
   `ruff format --check src tests`, `mypy src`. STOP if red.

## Anti-hallucination guardrails

- Implement exactly the tasks below. Other issues found: report, don't fix.
- Do NOT touch `docs/site/` (a parallel docs thread owns it), `.github/`, or
  any released CHANGELOG section.
- Every value below comes from a real run on `main` at `5130254`; every
  citation was checked against the Nigrini (2012) text. Page footers in that
  text sit at the END of each page.
- Do NOT run `twine upload`, push tags, or `gh release`.

## Verified sources

- Real run, 3,144 county records (`SUMLEV == "050"`, README loader),
  `BenfordAnalysis(data).first_digit()`:
  `mad = 0.0035862...`, `mad_conformity = 'close_conformity'`,
  `chi_square = 5.6231...`, `chi_square_significant = False`,
  `ks_statistic = 0.0098380...`, `ks_critical = 0.0242191...`,
  `test_name = 'first_digit'`. These agree with the README `print()` block
  (MAD 0.0036, chi-square 5.6231, KS 0.0098 / 0.0242).
- Nigrini (2012) table of contents: Ch. 4 "Primary Benford's Law Tests"
  (first digit p. 74, second digit p. 75, first-two digits p. 78);
  Ch. 5 "Advanced" (summation p. 90, second-order p. 97);
  Ch. 6 "Associated" (number duplication p. 117, last-two digits p. 129,
  distortion factor p. 138); Ch. 7 conformity (MAD Table 7.1 p. 160,
  mantissa arc pp. 165-170). Third-digit proportions: Ch. 1, Table 1.2.
  First-three digits has no test section; its MAD bands are Table 7.1.
- "The usual requirement is that the expected cell count is at least 5."
  is on Ch. 1, p. 21 (it follows the p. 20 footer).

## Tasks

1. README programmatic block: `mad` 0.0034 -> 0.0036; `mad_conformity`
   "close" -> "close_conformity"; `chi_square` 4.6922 -> 5.6231;
   `ks_statistic` 0.0083 -> 0.0098; `ks_critical` 0.0240 -> 0.0242;
   `test_name` comment "First Digit Test" -> "first_digit".
2. README "Available Tests" reference column: first, second, first-two
   digits -> Ch. 4; third digit -> Ch. 1 (Table 1.2); first-three digits ->
   Ch. 7 (Table 7.1); last-two digits -> Ch. 6; second-order -> Ch. 5;
   number duplication -> Ch. 6. Summation, distortion factor, mantissa arc
   unchanged.
3. `MIN_EXPECTED_CELL_COUNT` docstring and the matching `tests/test_core.py`
   comment: p. 20 -> p. 21.
4. `pyproject.toml` version 0.2.1 -> 0.2.2; CHANGELOG `[0.2.2]` section
   under `### Fixed`. The 0.2.1 section's "p. 20" stays as released; the
   0.2.2 entry records the correction.

## Out of scope (report only)

- `MantissaArcResult.L2` naming / `p_value` tail (0.3.0 spec).
- `SmallSampleWarning` "Nigrini §4.2" wording (Ani: keep).
- Source comments citing "Nigrini §3.5", "§3.6-3.7", "§4.3", "§6.1" etc.
  use the section numbers of `docs/reference.md`, not Nigrini (the book has
  no numbered sections; e.g. last-two digits is Nigrini Ch. 6, not "§3.5").
- README/`constants.py` "N > 25,000" excess-power figure: supported by
  Nigrini p. 158 ("near perfection was required for data sets of 25,000
  records or more"); p. 153 says chi-square's problem "starts being
  noticeable" above 5,000. Not an error; wording choice for Ani.

## Validation gate (before each commit)

`pytest -q` (288 passed, 100%), `ruff check src tests`,
`ruff format --check src tests`, `mypy src`, and re-run the README loader to
confirm the six programmatic values.
