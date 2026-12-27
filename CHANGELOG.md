# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.4.0] - 2026-12-27

No change to any value computed by earlier versions.

### Added

- `BenfordAnalysis.chance_fit()` and `ChanceFitResult`: compares the MAD of a
  digit test with random Benford samples of the same size and reports
  `further_than_chance`, `within_chance` or `closer_than_chance`. It can be
  read on samples too small for the MAD conformity levels, and it shows data
  that fit Benford's Law better than random sampling would. New docs page:
  Fit against chance
- `MADSampleSizeWarning`: raised when a sample is too small for the MAD
  conformity label of a test, that is, when the MAD expected from sampling
  noise alone is above the Acceptable bound. On 1,000 records, 93% of samples
  drawn from the exact Benford distribution are labelled nonconforming on the
  first-two digits test. Not a `SmallSampleWarning` subclass
- `last_two_digits()` warns when values have a fractional part. It rounds to
  whole units, so cents were never tested; the docstring now says to multiply
  currency by 100 first

## [0.3.4] - 2026-12-21

Plot and label release. No change to any computed value.

### Changed

- `plot_summation` no longer colours flagged bins red by default
  (`highlight_significant` now defaults to `False`). The summation flags are
  heuristic and flag many bins even on data that follow Benford's Law; pass
  `highlight_significant=True` to show them
- `plot_summation` info box drops the chi-square, matching the printed report
  since 0.3.2, and sits below the legend instead of on top of it
- The mantissa arc report labels the length of the mean vector
  `L Statistic` instead of `L2 Statistic`. The value was always L, not L
  squared. The attribute is still `MantissaArcResult.L2`

## [0.3.3] - 2026-12-21

Attribution and wording release. No change to any computed value.

### Changed

- README and docs site describe pybenford as an independent implementation
  of published methods (Nigrini 2012, Kossovsky 2014), not affiliated with or
  endorsed by the authors. Prose now makes the test or pybenford the subject;
  every quotation and page citation is kept
- `SmallSampleWarning` and `LowExpectedCountWarning` messages no longer carry
  a book citation, and the summation report's trend note no longer prints one.
  The docstrings keep the citations
- Citations of the form "Nigrini §4.2" were wrong (the book has no numbered
  sections) and now give chapter and page, e.g. Nigrini (2012), Ch. 1, p. 20
- Docs page descriptions name the test instead of the author
- Removed `nigrini` from the package keywords and CITATION.cff keywords
- A repeated long quotation from Kossovsky (2014, p. 152) is paraphrased
  outside the Digital Development Pattern page

### Removed

- Internal planning specs (`docs/*_spec.md`) and `docs/reference.md` are no
  longer in the repository or the sdist

## [0.3.2] - 2026-12-20

Accuracy release after an independent review of the README and the docs site.

### Added

- `TestResult.mad_null_mean` and `statistics.mad_null_mean`: the exact
  expected MAD of a sample of the same size drawn from the test's expected
  distribution (binomial mean absolute deviation, de Moivre's closed form).
  MAD has no N in its formula, but small samples score worse by chance; the
  Nigrini labels are unchanged and this value is context for them

### Changed

- Digit-test report: the SSD line no longer says "floor"; a new line,
  `Expected by chance: MAD x, SSD y`, gives both expected values. They are
  means, not floors
- Summation report: the heuristic per-bin flags and chi-square are no longer
  printed. In simulations of exact Benford samples they flagged about a third
  of the 90 bins and the chi-square always exceeded its critical value. The
  report now shows the grand sum, the expected 1/90 share, the largest share
  and Nigrini's note that real data usually show higher sums for low digits
  (p. 115). The fields stay on `SummationResult`
- `plot_digit_test` legend says `Z bounds (z=...)` instead of `95 % CI`; the
  band is Nigrini's null bounds (Eqs. 7.3, 7.4) at `confidence_z`
- `plot_mantissa_arc` annotation says `L=`: the value is the mean-vector
  length, not Nigrini's L²
- `LowExpectedCountWarning` no longer says "prefer MAD"

### Fixed

- README: "MAD is sample-size independent" removed; "L-squared" corrected;
  "Why pybenford?" no longer contradicts the comparison page
- Docs: summation caveat (Nigrini p. 115; Kossovsky Ch. 41); comparison page
  significance levels and package count; distortion factor and negative
  amounts (Nigrini p. 144); magnitude page said the census data fail both
  rules (they pass OOM); last-two digits SSD bands assume values of 1,000 or
  more (Kossovsky p. 130); chance-level flags (Nigrini p. 151); K-S on
  discrete bins; unsigned Z; mantissa arc caveat; second-order qualifier
  (p. 114); Digital Development Pattern wording (Kossovsky p. 108); minor
  number and reference fixes

## [0.3.1] - 2026-12-14

### Added

- `DrillDownResult`, `MagnitudeResult` and `DevelopmentResult` are exported
  from `pybenford`, so `from pybenford import DrillDownResult` works. The
  `pybenford.core` paths still work
- README links the Kaggle notebook that runs the digit tests on the Census
  county data

### Fixed

- Demo notebook: the first-two digits test cites Nigrini (2012) Ch. 4, not
  Ch. 5

## [0.3.0] - 2026-12-13

### Added

- `TestResult.ssd`, `TestResult.ssd_band` and `TestResult.ssd_null_mean`:
  Kossovsky's sum of squared deviations on the percent scale,
  `10000 * sum((Po - Pe)**2)` (Kossovsky 2014, p. 130), its distance band
  from p. 132 (`"ideal"`, `"acceptable"`, `"marginal"`, `"non_benford"`) for
  the first, second, first-two and last-two digit tests, `"not_applicable"`
  for the third digit, first-three digits and second-order tests, and the
  expected SSD of a perfect Benford sample of the same size. SSD is a
  distance, not a conformity test (p. 128). Bounds are strict
- `statistics.ssd_test`, `statistics.SSDResult`, `statistics.SSDBand`
- `constants.SSD_CUTOFFS`, `constants.SSD_SCALE`
- `BenfordAnalysis.drill_down(test, digits)` and `DrillDownResult`: the input
  positions and original signed values behind any bin of the first, second,
  third, first-two, first-three, last-two digits or summation test, largest
  absolute value first (Nigrini 2012, Ch. 6, pp. 117, 127-128)
- `BenfordAnalysis.magnitude()` and `MagnitudeResult`: Kossovsky's order of
  magnitude (OOM, p. 33) and order of magnitude of variability (OMV, pp. 34,
  187). Information only, no verdict
- `BenfordAnalysis.digital_development(order=1)` and `DevelopmentResult`:
  Kossovsky's Digital Development Pattern on the first digit (ES12 and SPD,
  Tests I and II) and the second digit (ES04 and SPD2, Tests III and IV),
  with the author's empirical thresholds (Kossovsky 2014, Ch. 43,
  pp. 149-161). An empty interior interval is skipped, keeps its index slot
  and warns
- `constants.DDP_CUTOFFS` and `constants.DDP_EDGE_SHARE`
- Docs site pages "SSD distance bands", "Drill-down", "Order of magnitude"
  and "Digital Development Pattern"

### Changed

- `TestResult.__str__` prints an SSD line after the MAD line, with the band
  and the sampling floor
- `plot_ordered_mantissas` parameter renamed from `result_or_data` to `result`
- `statistics.sum_squared_differences` docstring states its proportion scale;
  its result is unchanged

### Removed

- `data` argument of `plot_mantissa_arc` (deprecated in 0.2.1)
- Raw-array input to `plot_ordered_mantissas` (deprecated in 0.2.1); it now
  raises `TypeError`

## [0.2.2] - 2026-12-13

Documentation and citation fixes only; no change to any computed result.

### Fixed

- README programmatic-access example now shows the values a real run on the
  3,144 county records returns: `mad` 0.0036, `mad_conformity`
  `"close_conformity"`, `chi_square` 5.6231, `ks_statistic` 0.0098,
  `ks_critical` 0.0242, `test_name` `"first_digit"` (the block had stale
  values that disagreed with the `print()` output above it)
- README "Available Tests" table now cites the correct Nigrini (2012)
  chapters: first, second and first-two digits are Ch. 4; second-order is
  Ch. 5; last-two digits and number duplication are Ch. 6; third-digit
  proportions are Ch. 1 (Table 1.2); first-three digits MAD bands are
  Ch. 7 (Table 7.1)
- `MIN_EXPECTED_CELL_COUNT` citation corrected to Nigrini (2012) Ch. 1,
  p. 21 (the 0.2.1 entry below says p. 20)

## [0.2.1] - 2026-12-12

### Added

- `pybenford.__version__`, read from the installed package metadata
- `LowExpectedCountWarning` — emitted by the digit-level tests when any
  expected chi-square cell count is below 5 (Nigrini 2012, Ch. 1, p. 20);
  the chi-square result is then unreliable and MAD is the preferred measure.
  Deliberately not a `SmallSampleWarning` subclass
- Exact-boundary MAD classification tests for all four digit tests

### Changed

- README MAD threshold table now shows the inclusive upper bounds (`≤`) the
  code has always applied; classification is unchanged
- Mantissa arc test citation completed: Alexander (2009), as presented in
  Nigrini (2012), Ch. 7, with the full reference in the README and
  `docs/reference.md`
- `examples/demo.ipynb` now filters to the 3,144 county-level records
  (`SUMLEV == 50`) used by the README and the regression suite, and was
  re-executed under the current code

### Deprecated

- The deprecated `plot_mantissa_arc(data=...)` and raw-array
  `plot_ordered_mantissas(...)` call signatures will be removed in 0.3.0;
  the warning messages now say so

## [0.2.0] - 2026-07-17

### Breaking

- matplotlib is no longer a required dependency: the six `plot_*` functions
  are now behind the optional `[plot]` extra with a lazy import. Plot users
  must upgrade with `pip install "pybenford[plot]"`; accessing a plot
  function (including via `from pybenford import *`) without matplotlib
  raises an ImportError pointing at the extra
- The sdist no longer ships `examples/` (the demo notebook and census data
  remain in the GitHub repository)

### Added

- `SmallSampleWarning` — emitted when the constructor sample is below 1,000
  or when the effective sample of the first-two, first-three, second-order,
  or summation test is below 300 (Nigrini §4.2)
- `SummationFrequencies.n_valid` — count of values with valid first-two
  digits, the effective sample of the summation test
- Census regression suite: locked end-to-end outputs on the bundled county
  population estimates (`tests/test_regression.py`)
- Distribution reference-table cross-checks: Nigrini's published digit
  probability tables pinned against the first-principles computations
  (`tests/test_distributions.py`)

### Removed

- `CRIT_CHI2` — unreferenced chi-square critical-value table
- `CRIT_Z` — unreferenced per-digit Z critical values
- `CONFS` — unreferenced alias of `CRIT_Z`
- `P_VALUES` — unreferenced p-value table
- `DOF` — unreferenced degrees-of-freedom table
- `TEST_NAMES` — unreferenced test-identifier tuple
- `MAD_CONFORM_MY_LAW` — unreferenced "My Law" MAD thresholds
- `COLORS` — unreferenced palette (plotting uses its own local palette)

### Fixed

- Digit-boundary snap: ULP-relative correction in the positional digit
  extractors so decimal-entered values a few ULPs below a digit boundary
  extract correctly (e.g. `0.29` no longer yields first-two digits `28`)
- Second-order test: `second_order_differences` returns raw sorted diffs;
  the legacy `×10 + round` formula destroyed sub-unit spacings
- `MantissaArcResult.mean_angle` is now the direction of the gravity center
  (`arctan2(mean_y, mean_x)`), not the arithmetic mean of the angles
- `z_statistic` returns 0 (not inf) when expected and observed are both 0

### Changed

- Supported Python floor raised from 3.9 to 3.10 (from Pass 1)
- Summation test inferential output labeled heuristic: the z-score and
  chi-square variance models assume count proportions, not sum shares
- Vectorized digit counting (identical counts) and summation grouping
  (order-of-magnitude speedup; grouped sums may differ from the previous
  implementation within float summation-order error, ~1e-15 relative)

## [0.1.2] - 2026-05-07

### Changed

- Store computed mantissas on `MantissaArcResult` during `mantissa_arc_test()`
- `plot_mantissa_arc(result)` no longer requires a separate `data` argument
- `plot_ordered_mantissas(result)` accepts `MantissaArcResult` instead of raw array
- Old call signatures still work with `DeprecationWarning`
- Updated demo notebook and README to new API

## [0.1.0] - 2026-04-23

### Added

- `BenfordAnalysis` class — single entry point for all Benford's Law tests
- First digit, second digit, third digit tests
- First-two digits, first-three digits tests
- Last-two digits test (uniform expectation)
- Second-order test (differences of sorted values)
- Summation test with uniform 1/90 expectation
- Distortion factor model (Nigrini) with overstatement/understatement detection
- Mantissa arc test (Alexander) with L-squared and p-value
- Number duplication analysis
- Z-statistic with Fleiss continuity correction
- Chi-square goodness-of-fit test
- Kolmogorov-Smirnov test
- MAD conformity classification: close, acceptable, marginal, nonconformity
- Sum of squared differences (SSD) measure
- Data profiling with configurable strata (Nigrini Ch. 4)
- Input cleaning: NaN/inf removal, sign filtering, minimum absolute value
- 6 publication-quality matplotlib plots: digit test, summation, mantissa arc, ordered mantissas, Z-scores, distortion factor
- All plots return (Figure, Axes) for composability
- Full type annotations (PEP 561 py.typed)
- 185 tests, 99% code coverage
