# Spec: 0.3.2 accuracy release

## Why

An independent review of the README and every docs page (2026-12-20) found
two statistical claims that are wrong, six medium errors and a set of minor
ones. Ani chose to fix the docs, the plot and print labels, and the two code
behaviours behind the high findings in one release.

Read first: `README.md`, `docs/site/**`, `src/pybenford/core.py`
(`TestResult`, `SummationResult`, `_run_digit_test`), `statistics.py`
(`mad_test`, `ssd_test`), `visualization.py` (`plot_digit_test`,
`plot_mantissa_arc`). Book text: the knowledge/ extractions of Nigrini (2012)
and Kossovsky (2014).

Guardrails: no number, page or quote goes into the docs unless it was checked
against pybenford output or the book text in this pass. Printed outputs in
the README are pasted from a real run, never retyped.

## Code changes

### 1. Expected MAD by chance: `TestResult.mad_null_mean`

MAD has no N in its formula, but its sampling distribution depends on N: a
sample drawn from the exact expected distribution has expected MAD

    E[MAD] = (1/K) * sum_i E|X_i - N p_i| / N,   X_i ~ Binomial(N, p_i)

and the binomial mean absolute deviation has de Moivre's closed form

    E|X - N p| = 2 (m + 1) C(N, m + 1) p^(m+1) (1 - p)^(N - m),   m = floor(N p)

computed in log space with `scipy.special.gammaln` (vectorised over the K
bins, O(K), exact for any N). Checked against brute-force binomial sums for
N in {1, 7, 300, 3144} on the first, first-two and first-three digit
expectations (agreement to 1e-12).

- New function `statistics.mad_null_mean(expected, n) -> float`.
  `n >= 1`; bins with `p == 0` contribute 0; `p` must be in [0, 1).
- New field `TestResult.mad_null_mean: float`, after `ssd_null_mean`.
  Computed for every digit test, including those with no MAD bands.
- Labels are unchanged: Nigrini's Table 7.1 bands still classify `mad`.
  The new value is context, not a verdict.

### 2. Printed digit-test report

The SSD line loses "(floor x)". A new line after it gives both expected
values:

```
 MAD:        0.0036 — Close Conformity
 SSD:        1.98 — Ideal
 Expected by chance: MAD 0.0042, SSD 2.65
```

"by chance" because the reference is the test's own expected distribution
(uniform for last-two digits), not always Benford. Width stays <= 55.

### 3. Summation report

The per-bin heuristic Z flags and the heuristic chi-square are dropped from
the printed report. On 100 exact log-uniform samples of N = 3,144 they
flagged 32 of 90 bins on average and the chi-square exceeded its critical
value every time. The result fields (`z_scores`, `significant_flags`,
`chi_square*`) stay, with the docstring saying what they do on Benford data.
New report:

```
 Grand Sum:      341,784,857
 Expected share: 1.11% per bin
 Largest share:  x.xx% (digits dd)
 -------------------------------------------------------
 Real data usually show higher sums for low digits
 (Nigrini 2012, p. 115). Look for spikes against
 that trend, e.g. with plot_summation.
```

Ties for the largest share: the first (lowest) bin. Zero grand sum cannot
reach `__str__` (summation raises before that); no special case.

### 4. Labels

- `plot_mantissa_arc` annotation: `L²=` becomes `L=` (the value is the
  mean-vector length; Nigrini's L² is its square).
- `plot_digit_test` band legend: `"95 % CI"` becomes
  `f"Z bounds (z={confidence_z:g})"`. It is the null acceptance band of
  Nigrini Eqs. 7.3/7.4, not a confidence interval, and z is a parameter.
- `LowExpectedCountWarning` text drops "prefer MAD": at small expected
  counts MAD is also far from its large-N behaviour (finding H1).
- Docstrings: `mad_test` ("does NOT penalize large N" gets the small-N
  caveat), `ssd_test` (last-two band assumes values >= 1,000),
  `TestResult` (floor -> expected), `SummationResult`, DDP description
  (Kossovsky p. 108 wording).

## Docs changes (README + docs/site)

H1 README "MAD is sample-size independent" replaced; mad.md and
first-three-digits.md get the small-N caveat with `mad_null_mean`.
H2 summation.md: Nigrini p. 115 and Kossovsky Ch. 41 (pp. 141-146) caveat.
M1 README "L-squared". M2 comparison "any alpha" (digit tests use the K-S
table, 80% to 99.99999%). M3 README "Why pybenford?" no longer contradicts
the comparison page. M4 comparison "Three packages on PyPI". M5
distortion-factor.md: Nigrini runs it on positives (p. 144 step 1). M6
magnitude.md "fail both rules" (OOM 5.27 passes).
Low: floor -> expected wording; last-two SSD band and values under 1,000
(Kossovsky p. 130); chance-level flags (Nigrini p. 151); second-order
qualifier (p. 114); DDP wording (Kossovsky p. 108); Nigrini runs positives
and negatives separately (p. 71); K-S conservative on discrete bins; Z is
unsigned; mantissa arc sees only the first circular moment; 8,346 -> 8,345;
Miller (Ed.); README "every result object prints"; benfordslaw pos=3 floor.

Every new sentence gets a fact check and a hostile-expert check before the
PR (standing rule for public text).

## Tests

- `mad_null_mean` equals the brute-force binomial sum (first digit, N=1, 7,
  300) and a 20,000-draw simulation mean within 2% (first-two, N=3,144).
- `p == 0` bin contributes 0; `n == 1` works.
- Every digit test result has `mad_null_mean > 0`.
- Census regression: first-digit `mad_null_mean` pinned.
- Display: new "Expected by chance" line, width <= 55, no "floor".
- Summation display: no "Flagged", no "Chi-Square"; grand sum, expected
  share, largest share and the note present; lines <= 55.
- Plot label strings (`L=`, `Z bounds (z=1.96)`).

## Release

Version 0.3.2 in `pyproject.toml`, CHANGELOG `[0.3.2]`, README test badge
count, demo notebook re-executed so its printed outputs match. Ani tags
`v0.3.2` from the Mac after merge.

## Validation gate

Python 3.10 with numpy 2.2.6: `pytest -q` (100% coverage), `ruff check src
tests`, `ruff format --check src tests`, `mypy src`. Python 3.13:
`sphinx-build -W --keep-going -b html docs/site docs/_build/html`.
