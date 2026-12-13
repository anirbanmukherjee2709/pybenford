# Spec: pybenford 0.3.0 (Pass 10)

Approved by Ani 2026-12-13. Source: Claude Doc "pybenford 0.3.0 scope spec".

## Verdict

0.3.0 has five items: Kossovsky SSD bands, removal of the deprecated mantissa plot signatures, record drill-down, an order-of-magnitude report and Kossovsky's Digital Development Pattern test. All five are grounded in the source texts. Two need care: the order-of-magnitude rule fails pybenford's own reference data, so it ships without a verdict, and Development Pattern is the largest item. Kuiper is deferred (Ani, 2026-12-12) because none of the four source texts gives a critical value or p-value for it. Excess MAD stays out until Barney & Schulzke (2016) is in knowledge/.

Status: Rev 3 (Pass 10), approved 2026-12-13. Baseline: main at 304be74 (v0.2.2 plus the docs site, comparison page and search-indexing passes). Target: 0.3.0 (minor bump; removes deprecated API, adds fields to TestResult).

Three findings shape the SSD work, all checked in Kossovsky (2014) §38, pp. 128-133:

1. The existing function is on the wrong scale for the thresholds. `statistics.sum_squared_differences` returns Σ(Po − Pe)² on proportions. Kossovsky's SSD is on percents, "SSD = 10000 ∗ ∑(Po − Pe)²" (p. 130).
2. Kossovsky's "second order" means the second digit, not Nigrini's second-order test: "{12.0, 11.4, 10.9, …, 8.5} for the unconditional second order" (p. 128). Those cutoffs belong on `second_digit()`. They must never reach `second_order()`, which passes `DigitTest.FIRST_TWO`.
3. Kossovsky says SSD is not a conformity test: "we are not seeking to measure compliance or conformity with Benford's Law" (p. 128), and he calls the cutoffs "arbitrary" (p. 132). Name the field as a distance band.

Approved decisions:
- D1: SSD lives as new fields on TestResult, appended after `alpha`.
- D2: `sum_squared_differences` stays unchanged; its docstring states its scale.
- D3: band names ideal / acceptable / marginal / non_benford ("marginal" is our label for a band Kossovsky leaves unnamed).
- D4: Kuiper deferred.
- D5: rename `plot_ordered_mantissas` parameter `result_or_data` to `result`.
- D6: add `ssd_null_mean` field, printed.
- D7: `drill_down(test, digits)` returning input positions and original values.
- D8: `magnitude()` with OOM and OMV, information only, no verdict.
- D9: Development Pattern for first and second digit, all four tests, both measures.
- D9b: an empty interior interval is dropped, keeps its index slot, and warns.

## Read first (implementer)

1. Read this spec completely. Implement exactly what it says; report other issues, don't fix them.
2. Read `src/pybenford/statistics.py` (`MADResult`, `mad_test`, `sum_squared_differences`), `src/pybenford/core.py` (`TestResult`, `_MAD_CONFORMITY_MAP`, `_run_digit_test`, every public digit-test method), `src/pybenford/constants.py` (`NUM_BINS`, `MAD_CONFORM`), `src/pybenford/visualization.py` (`plot_mantissa_arc`, `plot_ordered_mantissas`), `src/pybenford/utils.py` (`clean_numeric_array`, `DataProfile`, `number_duplication`), `src/pybenford/digits.py` (`_significand`, `extract_second_digit`), `tests/test_statistics.py` (`TestSSD`, the exact-boundary MAD tests), `tests/test_visualization.py`, `tests/test_regression.py`, `README.md`, `CHANGELOG.md`, `docs/reference.md`, `docs/site/` (structure and `tests/mantissa-arc.md` as the page template).
3. Confirm signatures with `inspect.signature` before calling anything.

Guardrails: add no threshold, constant or citation not in this spec. README output blocks, notebook outputs and docs-site outputs come from executing code, never hand edits.

## Item 1: SSD distance bands (Kossovsky 2014)

Every digit test gains an SSD value on Kossovsky's percent scale; four of them gain a distance band.

Definition (pp. 128-130): SSD = 10000 × Σ_d (P_o − P_e)².

Cutoffs, p. 132, verbatim: "For the first digits, SSD generally should be below 25; those over 100 are considered to deviate too far from the logarithmic; and a reading below 2 is considered to be ideally Benford. For the second-order as well as for the first-two-digits, SSD should be below 10; a reading over 50 is considered non-logarithmic for the most part; while a reading below 2 is considered to be ideally Benford. For the last two digits, SSD should be below 40; a reading over 100 is considered non-logarithmic; while a reading below 4 is considered to be ideally Benford."

| pybenford method | Kossovsky's term | ideal | acceptable | marginal (our label) | non_benford |
| --- | --- | --- | --- | --- | --- |
| first_digit | first digits | < 2 | 2 to < 25 | 25 to 100 | > 100 |
| second_digit | second order (unconditional) | < 2 | 2 to < 10 | 10 to 50 | > 50 |
| first_two_digits | first-two-digits (FTD) | < 2 | 2 to < 10 | 10 to 50 | > 50 |
| last_two_digits | last-two-digits (LTD) | < 4 | 4 to < 40 | 40 to 100 | > 100 |
| third_digit, first_three_digits, second_order | no cutoffs given | not_applicable | | | |

No cutoffs exist in the texts for third digit, first-three digits, Nigrini's second-order test or summation. Those report the SSD value with band "not_applicable".

Sampling floor (our derivation, not a source threshold; confirmed by a 20,000-draw simulation, numpy seed 0): for a sample from an exact Benford distribution, E[SSD] = 10,000 × (1 − Σ Pe²) / N.

| Test | E[SSD] for a perfect Benford sample | N needed for E[SSD] < ideal cutoff | P("acceptable" or better) at N = 1,000 |
| --- | --- | --- | --- |
| first digit | 8,346 / N | 4,173 | 0.99 |
| second digit | 8,988 / N | 4,494 | 0.65 |
| first-two digits | 9,830 / N | 4,916 | 0.58 |
| last-two digits | 9,900 / N | 2,475 | 1.00 |

Preview (today's code plus the formula, census n = 3,144): first-digit SSD 1.98 against a floor of 2.65. Preview only; regression expectations come from the implemented code.

### constants.py

```python
SSD_SCALE: Final[float] = 10_000.0
"""Kossovsky (2014) p. 130: SSD = 10000 * sum((Po - Pe)**2), i.e. on percents."""

SSD_CUTOFFS: Final[dict[str, tuple[float, float, float]]] = {
    "first": (2.0, 25.0, 100.0),
    "second": (2.0, 10.0, 50.0),
    "first_two": (2.0, 10.0, 50.0),
    "last_two": (4.0, 40.0, 100.0),
}
"""(ideal_below, acceptable_below, non_benford_above), Kossovsky (2014) p. 132.

Strict bounds, following the text's "below" and "over". "second" is the
second digit (Kossovsky's "second order"), never Nigrini's second-order test.
"""
```

Add both to `constants.__all__`.

### statistics.py

```python
SSDKey = Literal["first", "second", "first_two", "last_two"]

class SSDBand(Enum):
    """Distance band from Kossovsky (2014) p. 132. Not a conformity test."""
    IDEAL = "ideal"
    ACCEPTABLE = "acceptable"
    MARGINAL = "marginal"
    NON_BENFORD = "non_benford"

@dataclass(frozen=True)
class SSDResult:
    ssd: float                 # percent scale
    band: SSDBand
    key: str                   # one of SSDKey
    cutoffs: dict[str, float]  # {"ideal": .., "acceptable": .., "non_benford": ..}

def ssd_test(
    observed: npt.NDArray[np.floating],
    expected: npt.NDArray[np.floating],
    key: SSDKey,
) -> SSDResult: ...
```

Rules: `ssd = float(SSD_SCALE * np.sum((obs - exp) ** 2))`. Band: `ssd < ideal` → IDEAL; elif `ssd < acceptable` → ACCEPTABLE; elif `ssd <= non_benford` → MARGINAL; else NON_BENFORD. Raise ValueError on unequal lengths, on `len(observed) != NUM_BINS[key]`, and on an unknown key (message lists valid keys). Export SSDBand, SSDResult, ssd_test in `statistics.__all__`. `sum_squared_differences` unchanged; its docstring gains "proportion scale; Kossovsky's SSD is 10,000 × this value, see `ssd_test`".

### core.py

1. TestResult gains, appended after `alpha`: `ssd: float`, `ssd_band: str` (an SSDBand value or "not_applicable"), `ssd_null_mean: float`.
2. `_run_digit_test` gains a required keyword `ssd_key: SSDKey | None` with no default. Do not derive it from `digit_test`.
3. Callers: first_digit → "first", second_digit → "second", first_two_digits → "first_two", last_two_digits → "last_two"; third_digit, first_three_digits and both second_order branches → None (value computed, band "not_applicable").
4. `ssd_null_mean = SSD_SCALE * (1.0 - np.sum(expected ** 2)) / n`.
5. `__str__`: one line after the MAD line, `f" SSD:        {self.ssd:.2f} — {label}"` followed by `(floor {self.ssd_null_mean:.2f})`. Labels via a new `_SSD_BAND_MAP`: Ideal, Acceptable, Marginal, Non-Benford, "N/A (no cutoff defined)". The line must fit `_WIDTH = 55`; shorten the label wording if needed and report what you chose.
6. SummationResult unchanged.

### Edge cases

1. Exact cutoffs: SSD = 2.0 on first digit is "acceptable"; 100.0 is "marginal"; the next float above 100.0 is "non_benford". This differs from MAD's inclusive <= on purpose; the docstring says so.
2. second_order never receives a band, whichever `digits=` is passed.
3. Last-two digits: Kossovsky drops small values before LTD ("those cities and town with less than 1,000 inhabitants should be eliminated", p. 130). pybenford keeps them. The band uses pybenford's definition; the docstring says so. No filtering change.
4. Kossovsky's examples use one-decimal expected values; pybenford uses exact. Tests use tolerances.
5. n = 0 and NaN handling unchanged.
6. SmallSampleWarning and LowExpectedCountWarning untouched. No SSD-specific warning.

## Item 3: remove the deprecated mantissa plot signatures

Both deprecated paths go, as the 0.2.1 warnings promised.

```python
def plot_mantissa_arc(
    result: MantissaArcResult,
    *,
    title: str | None = None,
    figsize: tuple[float, float] = (8, 8),
    ax: Axes | None = None,
) -> tuple[Figure, Axes]: ...

def plot_ordered_mantissas(
    result: MantissaArcResult,   # renamed from result_or_data (D5)
    *,
    title: str | None = None,
    figsize: tuple[float, float] = (10, 8),
    ax: Axes | None = None,
) -> tuple[Figure, Axes]: ...
```

1. plot_mantissa_arc: delete the `data` parameter, its docstring entry, the `warnings` import and the branch that recomputes mantissas; always use `result.mantissas`.
2. plot_ordered_mantissas: delete the raw-array branch. If `result` is not a MantissaArcResult, raise `TypeError("plot_ordered_mantissas() takes a MantissaArcResult; raw arrays were removed in pybenford 0.3.0. Use BenfordAnalysis(data).mantissa_arc().")`.
3. Positional `plot_mantissa_arc(result, data)` now fails with Python's own TypeError. No custom check.
4. Remove the deprecation wording from docstrings, docs/reference.md and docs/site.

Edge cases: `plot_mantissa_arc(result, data=arr)` → TypeError; `plot_ordered_mantissas(np.array([...]))` and `plot_ordered_mantissas([1, 2, 3])` → the TypeError above; `plot_ordered_mantissas(result_or_data=res)` → TypeError; `grep -n DeprecationWarning src/` returns nothing.

## Item 4: record drill-down

Returns the input positions and original values behind any digit or digit combination. No thresholds.

Source: Nigrini (2012) Ch. 6, p. 117: "The number duplication test is a drill-down test that identifies the specific numbers that were causing the spikes on the first-order and summation graphs." Nigrini pp. 127-128, Fig. 6.13, "Query to Drill Down to the Transactions of Interest from the Summation Test": the user enters a first-two digit (example 26) and the query returns those amounts with "the largest amounts first".

Design constraint: `clean_numeric_array` drops NaN, inf, zeros and sign-filtered values, so positions are lost. Its public return type must not change.

```python
DrillTest = Literal[
    "first_digit", "second_digit", "third_digit", "first_two_digits",
    "first_three_digits", "last_two_digits", "summation",
]

@dataclass(frozen=True)
class DrillDownResult:
    test_name: str
    digits: NDArray[np.int64]        # the bins asked for
    positions: NDArray[np.int64]     # 0-based positions in the input as passed
    values: NDArray[np.float64]      # original signed values at those positions
    bins: NDArray[np.int64]          # bin of each returned record
    n_tested: int                    # records the test ran on (== TestResult.n)

def drill_down(self, test: DrillTest, digits: int | Sequence[int]) -> DrillDownResult: ...
```

Rows are sorted by absolute value, largest first; ties keep input order (stable sort). "summation" uses first-two digits.

Implementation:
1. utils.py: new private `_clean_with_positions(...)` running the same four cleaning steps and also returning surviving positions as int64. `clean_numeric_array` becomes a thin wrapper. Public behaviour unchanged.
2. `BenfordAnalysis.__init__` keeps `self._raw` (array from `to_numeric_array`) and `self._positions`.
3. `drill_down` applies the test's extractor to `self.clean_data`, masks with `np.isin(bins, digits)`, returns `self._positions[mask]` and `self._raw[self._positions[mask]]`. Vectorised.

Edge cases:
1. "second_order" → ValueError (records are differences between sorted neighbours, not rows).
2. A digit outside the test's range → ValueError naming the valid range.
3. A valid digit with no records → empty arrays.
4. Positions refer to the input after `to_numeric_array` flattens it; for a pandas Series use `.iloc[positions]`. Docstring says so.
5. With sign_filter="negative", `values` are the original negative numbers.
6. `len(positions)` for a digit equals that digit's count in the matching TestResult (core invariant).

## Item 5: order-of-magnitude report

Information-only; no pass/fail.

Source (Kossovsky 2014):
- p. 33: "A very liberal definition of this crucial and general criterion in Benford's Law is: Order Of Magnitude (OOM) = Log(Max) – Log(Min) > 3", then "too liberal, unless the definitions of maximum and minimum values exclude outliers".
- pp. 34, 187: "Order of Magnitude of Variability (OMV) = LOG(90th percentile) − LOG(10th percentile) > 3", "the more appropriate and general rule". p. 91: OMV "should always constitute the criteria for compliance, not OOM".
- p. 175 (US county area): P90 = 1843.1, P10 = 286.0, OMV = 0.81.
- p. 274: in simulations "approximately only 2.2 OMV is required".

Why no verdict: census county populations (n = 3,144) give OOM 5.27, OMV 1.68 (P10 4,811, P90 227,642), below both 3 and 2.2, yet first-digit MAD is close conformity (0.0036).

```python
@dataclass(frozen=True)
class MagnitudeResult:
    oom: float       # log10(max) - log10(min)
    omv: float       # log10(P90) - log10(P10)
    minimum: float
    maximum: float
    p10: float
    p90: float
    n: int

def magnitude(self) -> MagnitudeResult: ...   # method on BenfordAnalysis
```

Computed on `self.clean_data`. `__str__` prints both measures plus "Kossovsky (2014): OMV > 3 (p. 34); about 2.2 in simulations (p. 274). Information only."

Edge cases: `np.percentile` default linear interpolation (docstring says so); n = 1 gives 0 for both; constant data gives 0; no new warning.

## Item 6: Digital Development Pattern (Kossovsky Ch. 43)

All thresholds are the author's empirical ones (p. 152: "based on the studies and careful observations of actual results from a diverse set of real-life random data performed by the author") and must be labelled so.

Algorithm, pp. 149-153:
1. Partition at integral powers of ten, intervals [L, R), so 100 belongs to [100, 1000) (p. 149).
2. First-digit distribution per interval, each its own data set (p. 149).
3. Drop edge intervals holding "less than 0.1% of overall data", repeating inward while the next edge interval is also below it (p. 150).
4. Remaining intervals count equally, unweighted (pp. 150, 153-154).
5. ES12 = observed % of digits 1 and 2 − 47.7 (p. 150). SPD = Σ (Oi − Bi)/Bi for digits 1-2 plus Σ (Bi − Oi)/Bi for digits 3-9 (p. 155).
6. Regress skew on index 1..L; left = b + a, right = b·L + a (pp. 151-153).

Second-digit variant, pp. 160-161: same partition, ES04 = observed % of second digits 0-4 − 54.7; SPD2 with 0-4 low and 5-9 high.

| Order | Test | ES rule | SPD rule | Page |
| --- | --- | --- | --- | --- |
| First digit | I (endpoints) | ES12(left) < −25% and ES12(right) > +25% | SPD(left) < −4 and SPD(right) > +5 | 159 |
| First digit | II (spread) | Σ\|ES12\| > 110% | Σ\|SPD\| > 18 | 159 |
| Second digit | III (endpoints) | ES04(left) < −2% and ES04(right) > +6% | SPD2(left) < −1.0 and SPD2(right) > +1.0 | 161 |
| Second digit | IV (spread) | Σ\|ES04\| > 15% | Σ\|SPD2\| > 3 | 161 |

Reproduced from the book: p. 152 ES12 {−25.5, −34.4, −11.2, 9.3, 18.6, 32.8} gives b = 13.46, a = −48.83, left −35.38, right +31.91 (book: −35.3, +32.2 from rounded b, a). p. 162 ES04 {−3.6, −2.7, 2.8, 5.1, 12.7} gives left −5.22, right +10.94 (book −5.3, +10.7), Σ|ES04| = 26.9. Census preview: [10, 100) holds 0.064% and is dropped, L = 5; ES12 left −44.2, right +41.5, Σ 135.3; SPD left −9.6, right +7.8, Σ 27.9.

```python
@dataclass(frozen=True)
class DevelopmentResult:
    order: int                         # 1 or 2
    interval_lows: NDArray[np.float64] # 10**k for every interval with data
    counts: NDArray[np.int64]
    included: NDArray[np.bool_]        # False for 0.1%-rule edge drops
    es: NDArray[np.float64]            # ES12 or ES04 per included interval, percent
    spd: NDArray[np.float64]           # SPD or SPD2 per included interval
    es_left: float
    es_right: float
    spd_left: float
    spd_right: float
    es_abs_sum: float
    spd_abs_sum: float
    endpoints_pass_es: bool            # Test I or III
    endpoints_pass_spd: bool
    spread_pass_es: bool               # Test II or IV
    spread_pass_spd: bool

def digital_development(self, *, order: Literal[1, 2] = 1) -> DevelopmentResult: ...
```

Constants: `DDP_CUTOFFS` keyed by order with the page for each value, plus `DDP_EDGE_SHARE = 0.001` (p. 150). Expected proportions from the existing distributions, not the book's rounded values. Closed-form least squares; no new dependency.

Edge cases:
1. Interval assignment reuses `digits._significand`: k = round(log10(x / _significand(x))). Raw floor(log10(x)) can misplace powers of ten.
2. Fewer than 2 included intervals → ValueError. Exactly 2 allowed; docstring quotes p. 158 that a small L gives "relatively large" slopes.
3. Empty interior interval (D9b): drop the point, keep its index slot, warn.
4. Second order: Kossovsky says it "should not be performed on small data sets" (p. 160) with no size given. Docstring caveat only.
5. His p. 162 example drops a 0.14% interval that his 0.1% rule would keep. Follow the stated rule.
6. Test II/IV sums grow with L; no adjustment in the source. Docstring says so.

## Tests

tests/test_statistics.py, new TestSSDTest:
1. Kossovsky worked examples (one-decimal percents / 100), abs=0.15: first digit US cities {29.4, 18.1, 12.0, 9.5, 8.0, 7.0, 6.0, 5.3, 4.6} → 1.3 (p. 129; exact-expected value 1.19); Canadian rivers {21.5, 17.1, 14.6, 15.8, 9.5, 6.3, 6.3, 5.1, 3.8} → 119.5 (p. 129), band non_benford; second digit US cities {11.9, 11.4, 11.3, 10.5, 10.2, 9.4, 9.6, 8.7, 8.8, 8.1} → 0.6 (pp. 129-130); Canford price list first digit {30.8, 16.9, 12.4, 8.9, 7.4, 7.3, 6.3, 5.1, 4.9} → 2.6 and second digit {12.5, 10.8, 11.9, 10.8, 9.6, 9.5, 9.8, 8.6, 8.1, 8.6} → 2.9 (p. 171). Do not use the p. 129 earthquake example or the 503.4 example on p. 175 (unreproducible from printed inputs).
2. Exact-boundary tests (np.nextafter, style of 0.2.1's MAD boundary tests) over all four keys and three cutoffs: exactly at ideal and acceptable → upper band; exactly at non_benford → marginal; next float above → non_benford.
3. ValueError for unequal lengths, wrong bin count, unknown key.
4. Existing TestSSD passes untouched.

tests/test_core.py:
5. All seven TestResult methods set ssd, ssd_band, ssd_null_mean; third_digit, first_three_digits, second_order (both `digits=`) give "not_applicable".
6. `ssd == 10_000 * sum((observed - expected) ** 2)` on the result's own arrays.
7. ssd_null_mean equals the formula; seeded multinomial check (default_rng(0), 20,000 draws, first digit, n = 1,000): simulated mean within 2%.
8. Drill-down: for every allowed test and bin, len(positions) equals the bin count in the matching TestResult; values equal raw[positions], signed; sort by absolute value desc with stable ties; second_order, out-of-range digit and unknown test raise ValueError; empty bin returns empty arrays; positions survive NaN, zero and sign_filter drops (hand-built 10-element input).
9. Magnitude: Kossovsky p. 175 P90 = 1843.1 and P10 = 286.0 give OMV 0.81 (test the log difference); n = 1 and constant data give 0; respects sign_filter.
10. Development: regression helper on the p. 152 ES12 vector gives left/right within 0.5 of −35.3/+32.2; p. 162 ES04 within 0.5 of −5.3/+10.7 and Σ|ES04| = 26.9 ± 0.05; edge rule drops an interval at 0.09% and keeps one at 0.11%; 1000.0 lands in [1000, 10000); fewer than 2 intervals raises; empty interior interval warns.

tests/test_display.py: SSD line present, fits 55 characters for SSD 99999.99, N/A label for third digit. MagnitudeResult and DevelopmentResult __str__ also fit 55.
tests/test_regression.py: census SSD/band (first, second, first-two, last-two), magnitude and development (order 1 and 2), recorded from the implemented code's output.
tests/test_visualization.py: delete test_deprecated_data_arg and test_deprecated_raw_array; add the Item 3 TypeError cases incl. a plain list.

## Docs

README: feature list adds SSD bands, drill-down, magnitude report, Development Pattern; SSD band table with the strict-bound note and one-sentence sampling-floor caveat; a section per new method with a census example pasted from a real run and the Kossovsky page cites; every print(result) block re-cut from real output; one line saying the old mantissa signatures were removed in 0.3.0; Kossovsky (2014) in References if missing.
CHANGELOG [0.3.0]: Added TestResult.ssd, ssd_band, ssd_null_mean, statistics.ssd_test, SSDResult, SSDBand, constants.SSD_CUTOFFS, SSD_SCALE, drill_down, DrillDownResult, magnitude, MagnitudeResult, digital_development, DevelopmentResult, DDP_CUTOFFS, DDP_EDGE_SHARE. Changed: TestResult.__str__ prints an SSD line; plot_ordered_mantissas parameter renamed to result. Removed: data argument of plot_mantissa_arc; raw-array input to plot_ordered_mantissas.
docs/reference.md: SSD subsection (formula, cutoff table, p. 128 caveat); drop deprecated-signature notes.
examples/demo.ipynb: one cell per new method, then re-execute with `jupyter nbconvert --to notebook --execute examples/demo.ipynb --inplace`.
Docs site: new MyST-NB pages under docs/site/tests/ for drill-down, magnitude and digital development in the style of mantissa-arc.md (executed census examples, page cites, html_meta description), linked from the index toctree; docs/site/conformity/ssd.md with the Item 1 tables; mantissa-arc.md loses any deprecated-signature mention; docs/site/comparison.md updates only pybenford's rows for SSD bands, drill-down and Development Pattern; docs/site/api.md autodoc entries for new public classes and methods. `sphinx-build -W --keep-going -b html docs/site docs/_build/html` must pass.

## Done criteria

- Commits: spec; pass A; pass B; pass C; version bump. Each gated green, all under Ani's identity.
- PR opened, assigned to anirbanmukherjee2709, not merged. Pushing the v0.3.0 tag (publishes to PyPI) stays with Ani.
