"""Public API for Benford's Law analysis.

Users interact with the :class:`BenfordAnalysis` class, which
orchestrates cleaning, profiling, and every statistical test defined in
the lower-level modules (digits, distributions, statistics, utils).

Example
-------
>>> from pybenford import BenfordAnalysis
>>> ba = BenfordAnalysis(data, sign_filter="positive", min_abs_value=10.0)
>>> result = ba.first_digit()
>>> print(result.mad_conformity)
"""

from __future__ import annotations

import textwrap
import warnings
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Literal

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.stats import chi2 as _chi2_dist

from pybenford.constants import (
    DDP_CUTOFFS,
    DDP_EDGE_SHARE,
    LAST_TWO_DIGITS_EXPECTED,
    MIN_EXPECTED_CELL_COUNT,
    MIN_SAMPLE_SIZE_FIRST_TWO,
    MIN_SAMPLE_SIZE_RECOMMENDED,
    SSD_SCALE,
)
from pybenford.digits import (
    _significand,
    extract_first_digit,
    extract_first_three_digits,
    extract_first_two_digits,
    extract_last_two_digits,
    extract_second_digit,
    extract_third_digit,
)
from pybenford.distributions import (
    first_digit_distribution,
    first_three_digits_distribution,
    first_two_digits_distribution,
    second_digit_distribution,
    third_digit_distribution,
)
from pybenford.statistics import (
    DigitTest,
    DistortionResult,
    MantissaArcResult,
    SSDKey,
    chi_square_test,
    distortion_factor_test,
    ks_test,
    mad_null_mean,
    mad_test,
    mantissa_arc_test,
    ssd_test,
    z_significant,
    z_statistic,
)
from pybenford.utils import (
    CleaningReport,
    DataProfile,
    DuplicationResult,
    SummationFrequencies,
    _clean_with_positions,
    data_profile,
    digit_counts,
    number_duplication,
    second_order_differences,
    summation_by_digits,
    to_numeric_array,
)

__all__ = [
    "BenfordAnalysis",
    "ChanceFitResult",
    "ChanceFitTest",
    "DevelopmentResult",
    "DrillDownResult",
    "DrillTest",
    "LowExpectedCountWarning",
    "MagnitudeResult",
    "SmallSampleWarning",
    "SummationResult",
    "TestResult",
]

DrillTest = Literal[
    "first_digit",
    "second_digit",
    "third_digit",
    "first_two_digits",
    "first_three_digits",
    "last_two_digits",
    "summation",
]
"""Tests that :meth:`BenfordAnalysis.drill_down` accepts."""

ChanceFitTest = Literal[
    "first_digit",
    "second_digit",
    "third_digit",
    "first_two_digits",
    "first_three_digits",
]
"""Tests that :meth:`BenfordAnalysis.chance_fit` accepts."""


class SmallSampleWarning(UserWarning):
    """Sample below the recommended size for a reliable analysis.

    The minimums (1,000 records overall, 300 for the first-two digits
    family of tests) follow Nigrini (2012), Ch. 1, p. 20.
    """


class LowExpectedCountWarning(UserWarning):
    """Chi-square cells with an expected count below 5 (Nigrini 2012, p. 21).

    Deliberately not a :class:`SmallSampleWarning`: the first-three digits
    test has expected cells below 5 until N reaches about 11,500, well past
    the sample-size guidance.
    """


class MADSampleSizeWarning(UserWarning):
    """Sample too small for the test's MAD conformity label.

    Raised when the MAD that sampling noise alone produces
    (:func:`pybenford.statistics.mad_null_mean`) is above the test's
    Acceptable bound, so data that follow Benford's Law exactly would
    usually be labelled marginally acceptable or worse. For the first-two
    digits test this happens below about 1,950 records. Use
    :meth:`BenfordAnalysis.chance_fit` instead of reading the label: it
    compares ``mad`` with random samples of the same size.

    Separate from :class:`SmallSampleWarning`: these sizes pass the general
    sample-size guidance.
    """


# ---------------------------------------------------------------------------
# Result dataclasses
# ---------------------------------------------------------------------------


_TEST_NAME_MAP: dict[str, str] = {
    "first_digit": "First Digit Test",
    "second_digit": "Second Digit Test",
    "third_digit": "Third Digit Test",
    "first_two_digits": "First Two Digits Test",
    "first_three_digits": "First Three Digits Test",
    "last_two_digits": "Last Two Digits Test",
    "second_order": "Second Order Test",
    "summation": "Summation Test",
}

_MAD_CONFORMITY_MAP: dict[str, str] = {
    "close_conformity": "Close Conformity",
    "acceptable_conformity": "Acceptable Conformity",
    "marginally_acceptable_conformity": "Marginally Acceptable",
    "nonconformity": "Nonconformity",
    "not_applicable": "N/A (no threshold defined)",
}

_SSD_BAND_MAP: dict[str, str] = {
    "ideal": "Ideal",
    "acceptable": "Acceptable",
    "marginal": "Marginal",
    "non_benford": "Non-Benford",
    "not_applicable": "N/A (no cutoff)",
}

_WIDTH = 55


@dataclass(frozen=True)
class TestResult:
    """Complete result of a Benford digit test.

    ``ssd`` is Kossovsky's Sum of Squared Deviations on the percent scale,
    ``10000 * sum((observed - expected) ** 2)`` (Kossovsky 2014, p. 130).
    ``ssd_band`` is its distance band from p. 132 (``"ideal"``,
    ``"acceptable"``, ``"marginal"``, ``"non_benford"``) for the first,
    second, first-two and last-two digit tests, and ``"not_applicable"``
    for the third-digit, first-three-digits and second-order tests, for
    which the texts give no cutoffs. SSD is a distance, not a conformity
    test (p. 128). ``ssd_null_mean`` is the expected SSD of a sample of
    size ``n`` drawn from the exact expected distribution,
    ``10000 * (1 - sum(expected ** 2)) / n``, and ``mad_null_mean`` is the
    expected MAD of such a sample (:func:`pybenford.statistics.mad_null_mean`):
    the values sampling noise alone produces. They are means, not floors,
    and they are context only: the bands do not use them.

    ``z_scores`` are unsigned, ``|Z|``; the direction of a deviation is the
    sign of ``observed - expected``.
    """

    test_name: str
    digits: NDArray[np.int64]
    counts: NDArray[np.int64]
    observed: NDArray[np.float64]
    expected: NDArray[np.float64]
    z_scores: NDArray[np.float64]
    significant_flags: NDArray[np.bool_]
    chi_square: float
    chi_square_critical: float
    chi_square_significant: bool
    ks_statistic: float
    ks_critical: float
    ks_significant: bool
    mad: float
    mad_conformity: str
    n: int
    alpha: float
    ssd: float
    ssd_band: str
    ssd_null_mean: float
    mad_null_mean: float

    def __str__(self) -> str:
        w = _WIDTH
        border = "=" * w
        sep = "-" * w
        title = _TEST_NAME_MAP.get(self.test_name, self.test_name)
        header = f"  {title}  (n={self.n:,}  alpha={self.alpha})"

        lines: list[str] = [border, header, border]

        if len(self.digits) <= 10:
            lines.append(" Digit   Count   Observed   Expected   Z-Score   Sig")
            for i in range(len(self.digits)):
                flag = "  *" if self.significant_flags[i] else ""
                lines.append(
                    f" {self.digits[i]:>5}{self.counts[i]:>7,}"
                    f"   {self.observed[i] * 100:>5.2f}%"
                    f"    {self.expected[i] * 100:>5.2f}%"
                    f"     {self.z_scores[i]:>5.2f}{flag}"
                )
        else:
            flagged_idx = [i for i in range(len(self.digits)) if self.significant_flags[i]]
            if flagged_idx:
                lines.append(f" Flagged Digits ({len(flagged_idx)} of {len(self.digits)}):")
                lines.append(" Digit   Count   Observed   Expected   Z-Score")
                for i in flagged_idx:
                    lines.append(
                        f" {self.digits[i]:>5}{self.counts[i]:>7,}"
                        f"   {self.observed[i] * 100:>5.2f}%"
                        f"    {self.expected[i] * 100:>5.2f}%"
                        f"     {self.z_scores[i]:>5.2f}  *"
                    )
            else:
                lines.append(f" No individual digits flagged at alpha={self.alpha}.")

        lines.append(sep)
        mad_label = _MAD_CONFORMITY_MAP.get(self.mad_conformity, self.mad_conformity)
        lines.append(f" MAD:        {self.mad:.4f} — {mad_label}")
        ssd_label = _SSD_BAND_MAP.get(self.ssd_band, self.ssd_band)
        lines.append(f" SSD:        {self.ssd:.2f} — {ssd_label}")
        lines.append(
            f" Expected by chance: MAD {self.mad_null_mean:.4f}, SSD {self.ssd_null_mean:.2f}"
        )
        chi_verdict = "Pass" if not self.chi_square_significant else "FAIL"
        lines.append(
            f" Chi-Square: {self.chi_square:.4f}"
            f"  (critical: {self.chi_square_critical:.4f})"
            f" — {chi_verdict}"
        )
        ks_verdict = "Pass" if not self.ks_significant else "FAIL"
        lines.append(
            f" KS:         {self.ks_statistic:.4f}"
            f"  (critical: {self.ks_critical:.4f})"
            f"  — {ks_verdict}"
        )
        lines.append(border)
        return "\n".join(lines)


@dataclass(frozen=True)
class SummationResult:
    """Complete result of the summation test.

    ``z_scores``, ``significant_flags`` and ``chi_square*`` are heuristic:
    they use the variance of count proportions, not of sum shares. In
    simulations of exact Benford samples (N from 1,000 to 30,000 over five
    orders of magnitude) they flagged about a third of the 90 bins and the
    chi-square exceeded its critical value every time. They are kept for inspection but
    left out of the printed report.
    """

    test_name: str
    digits: NDArray[np.int64]
    sums: NDArray[np.float64]
    observed: NDArray[np.float64]
    expected: NDArray[np.float64]
    z_scores: NDArray[np.float64]
    significant_flags: NDArray[np.bool_]
    chi_square: float
    chi_square_critical: float
    chi_square_significant: bool
    grand_sum: float
    n: int
    alpha: float

    def __str__(self) -> str:
        w = _WIDTH
        border = "=" * w
        sep = "-" * w
        title = _TEST_NAME_MAP.get(self.test_name, self.test_name)
        header = f"  {title}  (n={self.n:,})"

        lines: list[str] = [border, header, border]
        top = int(np.argmax(self.observed))
        lines.append(f" Grand Sum:      {self.grand_sum:,.0f}")
        lines.append(f" Expected share: {self.expected[0] * 100:.2f}% per bin")
        lines.append(
            f" Largest share:  {self.observed[top] * 100:.2f}% (digits {self.digits[top]})"
        )
        lines.append(sep)
        lines.append(" Real data usually show higher sums for low digits.")
        lines.append(" Look for spikes against that trend, e.g. with")
        lines.append(" plot_summation.")
        lines.append(border)
        return "\n".join(lines)


@dataclass(frozen=True)
class DrillDownResult:
    """Records behind one or more bins of a digit test (Nigrini 2012, Ch. 6).

    ``positions`` are 0-based positions in the input after
    :func:`~pybenford.utils.to_numeric_array` flattens it (for a pandas
    Series, select the rows with ``series.iloc[positions]``). ``values`` are
    the original signed values at those positions and ``bins`` the bin of
    each record. Rows are sorted by absolute value, largest first; ties keep
    input order. ``n_tested`` is the number of records the test ran on.
    """

    test_name: str
    digits: NDArray[np.int64]
    positions: NDArray[np.int64]
    values: NDArray[np.float64]
    bins: NDArray[np.int64]
    n_tested: int


_CHANCE_FIT_MAP: dict[str, tuple[str, str]] = {
    "closer_than_chance": (
        "Closer than chance",
        "The digits fit better than random sampling from Benford's Law would. Ask how "
        "the numbers were produced. This alone is not evidence of fraud.",
    ),
    "within_chance": (
        "Within chance",
        "Sampling noise is enough to explain the gap from Benford's Law. This does not "
        "clear the data.",
    ),
    "further_than_chance": (
        "Further than chance",
        "Sampling noise does not explain the gap from Benford's Law. Real data often "
        "show this; look at which digits cause it. This alone is not evidence of fraud.",
    ),
}


@dataclass(frozen=True)
class ChanceFitResult:
    """MAD compared with random Benford samples of the same size.

    ``p_closer`` is the share of simulated samples whose MAD is as small as
    ``mad`` or smaller, and ``p_further`` the share as large or larger. Both
    count the data as one of the samples, so neither is ever 0. ``verdict``
    is ``"closer_than_chance"`` when ``p_closer < alpha``,
    ``"further_than_chance"`` when ``p_further < alpha`` and
    ``"within_chance"`` otherwise.
    """

    test_name: str
    n: int
    mad: float
    mad_null_mean: float
    p_closer: float
    p_further: float
    verdict: str
    alpha: float
    n_simulations: int

    def __str__(self) -> str:
        w = _WIDTH
        border = "=" * w
        sep = "-" * w
        title = _TEST_NAME_MAP[self.test_name].removesuffix(" Test")
        label, note = _CHANCE_FIT_MAP[self.verdict]
        lines: list[str] = [border, f"  Chance Fit, {title}  (n={self.n:,})", border]
        lines.append(f" MAD:                 {self.mad:.5f}")
        lines.append(f" Expected by chance:  {self.mad_null_mean:.5f}")
        lines.append(f" Samples this close:  {self.p_closer:.2%}")
        lines.append(f" Samples this far:    {self.p_further:.2%}")
        lines.append(sep)
        lines.append(f" {label}  (alpha={self.alpha} per side)")
        lines.extend(textwrap.wrap(note, width=w, initial_indent=" ", subsequent_indent=" "))
        lines.append(border)
        return "\n".join(lines)


_MAGNITUDE_NOTE = (
    "Kossovsky (2014): OMV > 3 (p. 34); about 2.2 in simulations (p. 274). Information only."
)


@dataclass(frozen=True)
class MagnitudeResult:
    """Order-of-magnitude report (Kossovsky 2014). Information only, no verdict.

    ``oom`` is ``log10(maximum) - log10(minimum)`` (p. 33); ``omv``, the
    order of magnitude of variability, is ``log10(p90) - log10(p10)``
    (pp. 34, 187). Percentiles use NumPy's default linear interpolation.
    """

    oom: float
    omv: float
    minimum: float
    maximum: float
    p10: float
    p90: float
    n: int

    def __str__(self) -> str:
        w = _WIDTH
        border = "=" * w
        sep = "-" * w
        lines: list[str] = [border, f"  Order of Magnitude  (n={self.n:,})", border]
        lines.append(f" Minimum:  {self.minimum:<17,.10g}Maximum:  {self.maximum:,.10g}")
        lines.append(f" P10:      {self.p10:<17,.10g}P90:      {self.p90:,.10g}")
        lines.append(sep)
        lines.append(f" OOM = log10(Max) - log10(Min):   {self.oom:.2f}")
        lines.append(f" OMV = log10(P90) - log10(P10):   {self.omv:.2f}")
        lines.append(sep)
        lines.extend(
            textwrap.wrap(_MAGNITUDE_NOTE, width=w, initial_indent=" ", subsequent_indent=" ")
        )
        lines.append(border)
        return "\n".join(lines)


_DDP_LABELS: dict[int, tuple[str, str, str, str, str]] = {
    # order: (digit name, ES name, SPD name, endpoints test, spread test)
    1: ("first digit", "ES12", "SPD", "Test I", "Test II"),
    2: ("second digit", "ES04", "SPD2", "Test III", "Test IV"),
}


def _interval_label(low: float) -> str:
    k = int(np.rint(np.log10(low)))
    return f"[10^{k}, 10^{k + 1})"


@dataclass(frozen=True)
class DevelopmentResult:
    """Kossovsky's Digital Development Pattern (Kossovsky 2014, Ch. 43).

    The data are split at integral powers of ten; ``interval_lows`` holds
    ``10**k`` for every interval ``[10**k, 10**(k+1))`` that has data, with
    its record ``counts``. ``included`` is False for edge intervals dropped
    by the 0.1% rule. ``es`` (ES12 or ES04, in percent) and ``spd`` (SPD or
    SPD2) have one entry per included interval. ``es_left``/``es_right``
    and ``spd_left``/``spd_right`` are the regression-line values at the
    first and last interval; ``es_abs_sum`` and ``spd_abs_sum`` are the sums
    of absolute values. The four ``*_pass_*`` flags apply the author's
    empirical thresholds in :data:`~pybenford.constants.DDP_CUTOFFS`
    (Tests I and II for ``order == 1``, Tests III and IV for ``order == 2``);
    a pass means the data show the development pattern.
    """

    order: int
    interval_lows: NDArray[np.float64]
    counts: NDArray[np.int64]
    included: NDArray[np.bool_]
    es: NDArray[np.float64]
    spd: NDArray[np.float64]
    es_left: float
    es_right: float
    spd_left: float
    spd_right: float
    es_abs_sum: float
    spd_abs_sum: float
    endpoints_pass_es: bool
    endpoints_pass_spd: bool
    spread_pass_es: bool
    spread_pass_spd: bool

    def __str__(self) -> str:
        w = _WIDTH
        border = "=" * w
        sep = "-" * w
        digit_name, es_name, spd_name, test_end, test_spread = _DDP_LABELS[self.order]
        ks = np.rint(np.log10(self.interval_lows[self.included])).astype(np.int64)
        n_slots = int(ks[-1] - ks[0] + 1)
        total = int(np.sum(self.counts))

        lines: list[str] = [
            border,
            f"  Digital Development Pattern  ({digit_name}, L={n_slots})",
            border,
            f" {'Interval':<15}{'Count':>13}{'Share':>8}{es_name:>9}{spd_name:>9}",
        ]
        j = 0
        for low, count, inc in zip(self.interval_lows, self.counts, self.included, strict=True):
            row = f" {_interval_label(float(low)):<15}{int(count):>13,}{count / total:>8.2%}"
            if inc:
                row += f"{self.es[j]:>9.2f}{self.spd[j]:>9.2f}"
                j += 1
            else:
                row += f"{'dropped':>9}"
            lines.append(row)
        lines.append(sep)
        lines.append(f" {'':<15}{'Left':>9}{'Right':>9}{'Sum |x|':>10}")
        lines.append(
            f" {es_name:<15}{self.es_left:>+9.2f}{self.es_right:>+9.2f}{self.es_abs_sum:>10.2f}"
        )
        lines.append(
            f" {spd_name:<15}{self.spd_left:>+9.2f}{self.spd_right:>+9.2f}{self.spd_abs_sum:>10.2f}"
        )
        lines.append(sep)

        def verdict(flag: bool) -> str:
            return "Pass" if flag else "Fail"

        lines.append(
            f" {test_end + ' (endpoints):':<22}{es_name} {verdict(self.endpoints_pass_es):<7}"
            f"{spd_name} {verdict(self.endpoints_pass_spd)}"
        )
        lines.append(
            f" {test_spread + ' (spread):':<22}{es_name} {verdict(self.spread_pass_es):<7}"
            f"{spd_name} {verdict(self.spread_pass_spd)}"
        )
        page = DDP_CUTOFFS[self.order]["es_left"][1]
        lines.extend(
            textwrap.wrap(
                f"Author's empirical thresholds (Kossovsky 2014, p. {page})",
                width=w,
                initial_indent=" ",
                subsequent_indent=" ",
            )
        )
        lines.append(border)
        return "\n".join(lines)


def _regression_endpoints(
    index: NDArray[np.float64], values: NDArray[np.float64], length: int
) -> tuple[float, float]:
    """Least-squares line ``values = b * index + a``; return ``(b + a, b * length + a)``.

    Kossovsky (2014) pp. 151-153: the skew of each interval is regressed on
    its index 1..L, and the line is read at the first and last index.
    """
    t_mean = float(np.mean(index))
    y_mean = float(np.mean(values))
    dt = index - t_mean
    b = float(np.sum(dt * (values - y_mean)) / np.sum(dt * dt))
    a = y_mean - b * t_mean
    return b + a, b * length + a


# Extractor and valid bin range for each drill-down test.
_DRILL_SPECS: dict[str, tuple[Callable[[ArrayLike], NDArray[np.float64]], int, int]] = {
    "first_digit": (extract_first_digit, 1, 9),
    "second_digit": (extract_second_digit, 0, 9),
    "third_digit": (extract_third_digit, 0, 9),
    "first_two_digits": (extract_first_two_digits, 10, 99),
    "first_three_digits": (extract_first_three_digits, 100, 999),
    "last_two_digits": (extract_last_two_digits, 0, 99),
    "summation": (extract_first_two_digits, 10, 99),
}

_CHANCE_FIT_EXPECTED: dict[str, Callable[[], NDArray[np.float64]]] = {
    "first_digit": first_digit_distribution,
    "second_digit": second_digit_distribution,
    "third_digit": third_digit_distribution,
    "first_two_digits": first_two_digits_distribution,
    "first_three_digits": first_three_digits_distribution,
}


# ---------------------------------------------------------------------------
# Main analysis class
# ---------------------------------------------------------------------------


class BenfordAnalysis:
    """One-stop Benford's Law analysis on a numeric dataset.

    Parameters
    ----------
    data
        Raw numeric input (list, tuple, ndarray, pandas/polars Series).
    sign_filter
        ``"all"`` keeps everything (absolute value),
        ``"positive"`` keeps only positive values,
        ``"negative"`` keeps only negative values (then abs).
    min_abs_value
        Drop values whose absolute value is below this threshold.
    drop_zero
        If True (default), remove exact zeros before analysis.

    Raises
    ------
    ValueError
        If no data remains after cleaning.
    """

    def __init__(
        self,
        data: object,
        *,
        sign_filter: Literal["all", "positive", "negative"] = "all",
        min_abs_value: float | None = None,
        drop_zero: bool = True,
    ) -> None:
        raw = to_numeric_array(data)
        self.profile: DataProfile = data_profile(raw)

        cleaned, report, positions = _clean_with_positions(
            raw,
            sign_filter=sign_filter,
            min_abs_value=min_abs_value,
            drop_zero=drop_zero,
        )
        if len(cleaned) == 0:
            raise ValueError("no data remains after cleaning")

        self._raw: NDArray[np.float64] = raw
        self._positions: NDArray[np.int64] = positions

        self.clean_data: NDArray[np.float64] = cleaned
        self.n: int = len(cleaned)
        self.cleaning_report: CleaningReport = report

        if self.n < MIN_SAMPLE_SIZE_RECOMMENDED:
            warnings.warn(
                f"sample size {self.n} is below the recommended minimum of "
                f"{MIN_SAMPLE_SIZE_RECOMMENDED} for a reliable Benford analysis",
                SmallSampleWarning,
                stacklevel=2,
            )

    # ── private helper ─────────────────────────────────────────────────

    def _run_digit_test(
        self,
        *,
        test_name: str,
        data: NDArray[np.float64],
        extractor: Callable[[ArrayLike], NDArray[np.float64]],
        digit_range: NDArray[np.int64],
        expected: NDArray[np.float64],
        digit_test: DigitTest | None,
        ssd_key: SSDKey | None,
        alpha: float,
        warn_min_n: int | None = None,
    ) -> TestResult:
        """Shared implementation for every digit-level test.

        *ssd_key* selects the Kossovsky (2014) p. 132 SSD cutoffs; ``None``
        computes the SSD value with band ``"not_applicable"``. It is passed
        explicitly by each caller, never derived from *digit_test*: the
        second-order test uses ``DigitTest.FIRST_TWO`` for MAD but has no
        SSD cutoffs.
        """
        freq = digit_counts(data, extractor, digit_range)
        if warn_min_n is not None and freq.total < warn_min_n:
            warnings.warn(
                f"{test_name} test runs on an effective sample of {freq.total}, "
                f"below the minimum of {warn_min_n}",
                SmallSampleWarning,
                stacklevel=3,
            )
        n = freq.total
        obs = freq.proportions

        expected_counts = expected * n
        low = expected_counts < MIN_EXPECTED_CELL_COUNT
        if np.any(low):
            warnings.warn(
                f"{test_name} test: {int(np.sum(low))} of {len(expected)} expected "
                f"chi-square cell counts are below {MIN_EXPECTED_CELL_COUNT} "
                f"(smallest {float(np.min(expected_counts)):.2f}); the chi-square "
                "result is unreliable",
                LowExpectedCountWarning,
                stacklevel=3,
            )

        z = z_statistic(obs, expected, n)
        sig = z_significant(z, alpha=alpha)

        chi = chi_square_test(freq.counts, expected, n, alpha=alpha)
        ks = ks_test(obs, expected, n, alpha=alpha)

        mad_expected = mad_null_mean(expected, n)
        if digit_test is not None:
            mad_res = mad_test(obs, expected, digit_test)
            mad_val = mad_res.mad
            mad_conf = mad_res.conformity.value
            acceptable = mad_res.thresholds["acceptable"]
            if mad_expected > acceptable:
                advice = (
                    "compare mad with mad_null_mean"
                    if test_name == "second_order"
                    else f'use chance_fit("{test_name}")'
                )
                warnings.warn(
                    f"{test_name} test: with {n} records, sampling noise alone gives an "
                    f"average MAD of {mad_expected:.5f}, above the acceptable bound of "
                    f"{acceptable}; {advice} instead of relying on the conformity label",
                    MADSampleSizeWarning,
                    stacklevel=3,
                )
        else:
            k = len(expected)
            mad_val = float(np.sum(np.abs(obs - expected)) / k)
            mad_conf = "not_applicable"

        if ssd_key is not None:
            ssd_res = ssd_test(obs, expected, ssd_key)
            ssd_val = ssd_res.ssd
            ssd_band = ssd_res.band.value
        else:
            ssd_val = float(SSD_SCALE * np.sum((obs - expected) ** 2))
            ssd_band = "not_applicable"
        ssd_null_mean = float(SSD_SCALE * (1.0 - np.sum(expected**2)) / n)

        return TestResult(
            test_name=test_name,
            digits=freq.digits,
            counts=freq.counts,
            observed=obs,
            expected=expected,
            z_scores=np.asarray(z, dtype=np.float64),
            significant_flags=np.asarray(sig, dtype=np.bool_),
            chi_square=chi.statistic,
            chi_square_critical=chi.critical_value,
            chi_square_significant=bool(chi.significant),
            ks_statistic=ks.statistic,
            ks_critical=ks.critical_value,
            ks_significant=bool(ks.significant),
            mad=mad_val,
            mad_conformity=mad_conf,
            n=n,
            alpha=alpha,
            ssd=ssd_val,
            ssd_band=ssd_band,
            ssd_null_mean=ssd_null_mean,
            mad_null_mean=mad_expected,
        )

    # ── public digit tests ─────────────────────────────────────────────

    def first_digit(self, *, alpha: float = 0.05) -> TestResult:
        """First-digit test (K=9, Nigrini Eq. 1.1)."""
        return self._run_digit_test(
            test_name="first_digit",
            data=self.clean_data,
            extractor=extract_first_digit,
            digit_range=np.arange(1, 10, dtype=np.int64),
            expected=first_digit_distribution(),
            digit_test=DigitTest.FIRST,
            ssd_key="first",
            alpha=alpha,
        )

    def second_digit(self, *, alpha: float = 0.05) -> TestResult:
        """Second-digit test (K=10, Nigrini Eq. 1.2)."""
        return self._run_digit_test(
            test_name="second_digit",
            data=self.clean_data,
            extractor=extract_second_digit,
            digit_range=np.arange(0, 10, dtype=np.int64),
            expected=second_digit_distribution(),
            digit_test=DigitTest.SECOND,
            ssd_key="second",
            alpha=alpha,
        )

    def third_digit(self, *, alpha: float = 0.05) -> TestResult:
        """Third-digit test (K=10, Nigrini Table 1.2)."""
        return self._run_digit_test(
            test_name="third_digit",
            data=self.clean_data,
            extractor=extract_third_digit,
            digit_range=np.arange(0, 10, dtype=np.int64),
            expected=third_digit_distribution(),
            digit_test=None,
            ssd_key=None,
            alpha=alpha,
        )

    def first_two_digits(self, *, alpha: float = 0.05) -> TestResult:
        """First-two-digits test (K=90, Nigrini Eq. 1.3)."""
        return self._run_digit_test(
            test_name="first_two_digits",
            data=self.clean_data,
            extractor=extract_first_two_digits,
            digit_range=np.arange(10, 100, dtype=np.int64),
            expected=first_two_digits_distribution(),
            digit_test=DigitTest.FIRST_TWO,
            ssd_key="first_two",
            alpha=alpha,
            warn_min_n=MIN_SAMPLE_SIZE_FIRST_TWO,
        )

    def first_three_digits(self, *, alpha: float = 0.05) -> TestResult:
        """First-three-digits test (K=900)."""
        return self._run_digit_test(
            test_name="first_three_digits",
            data=self.clean_data,
            extractor=extract_first_three_digits,
            digit_range=np.arange(100, 1000, dtype=np.int64),
            expected=first_three_digits_distribution(),
            digit_test=DigitTest.FIRST_THREE,
            ssd_key=None,
            alpha=alpha,
            warn_min_n=MIN_SAMPLE_SIZE_FIRST_TWO,
        )

    def last_two_digits(self, *, alpha: float = 0.05) -> TestResult:
        """Last-two-digits test (K=100, uniform expectation).

        Values are rounded to whole units first, so cents are not tested.
        For currency, build the analysis on amounts multiplied by 100. A
        ``UserWarning`` is raised when any value has a fractional part.
        """
        if np.any(self.clean_data != np.rint(self.clean_data)):
            warnings.warn(
                "last_two_digits rounds values to whole units, so digits after the "
                "decimal point are not tested; for currency, multiply amounts by 100 first",
                UserWarning,
                stacklevel=2,
            )
        return self._run_digit_test(
            test_name="last_two_digits",
            data=self.clean_data,
            extractor=extract_last_two_digits,
            digit_range=np.arange(0, 100, dtype=np.int64),
            expected=np.full(100, LAST_TWO_DIGITS_EXPECTED, dtype=np.float64),
            digit_test=None,
            ssd_key="last_two",
            alpha=alpha,
        )

    def second_order(
        self,
        *,
        alpha: float = 0.05,
        digits: Literal["first_two", "first_three"] = "first_two",
    ) -> TestResult:
        """Second-order test on successive differences."""
        diffs = second_order_differences(self.clean_data)

        if digits == "first_two":
            return self._run_digit_test(
                test_name="second_order",
                data=diffs,
                extractor=extract_first_two_digits,
                digit_range=np.arange(10, 100, dtype=np.int64),
                expected=first_two_digits_distribution(),
                digit_test=DigitTest.FIRST_TWO,
                ssd_key=None,
                alpha=alpha,
                warn_min_n=MIN_SAMPLE_SIZE_FIRST_TWO,
            )
        return self._run_digit_test(
            test_name="second_order",
            data=diffs,
            extractor=extract_first_three_digits,
            digit_range=np.arange(100, 1000, dtype=np.int64),
            expected=first_three_digits_distribution(),
            digit_test=DigitTest.FIRST_THREE,
            ssd_key=None,
            alpha=alpha,
            warn_min_n=MIN_SAMPLE_SIZE_FIRST_TWO,
        )

    # ── summation test ─────────────────────────────────────────────────

    def summation(self, *, alpha: float = 0.05) -> SummationResult:
        """Summation test — sums grouped by first-two digits (Nigrini Ch. 5).

        The per-digit z-scores and the chi-square statistic here are
        heuristic only: their variance models assume count proportions, not
        proportions of value sums, and Nigrini provides no critical values
        for sum shares. In simulations of exact Benford samples they flag
        about a third of the bins, so the printed report leaves them out. Equal sums are the
        theory; "experience with real-world data usually shows higher sums
        for the lower digits" (Nigrini 2012, p. 115). Read the summation
        plot for spikes against that trend.
        """
        sf: SummationFrequencies = summation_by_digits(self.clean_data)

        if sf.n_valid < MIN_SAMPLE_SIZE_FIRST_TWO:
            warnings.warn(
                f"summation test runs on an effective sample of {sf.n_valid}, "
                f"below the minimum of {MIN_SAMPLE_SIZE_FIRST_TWO}",
                SmallSampleWarning,
                stacklevel=2,
            )

        z = z_statistic(sf.proportions, sf.expected_proportions, self.n)
        sig = z_significant(z, alpha=alpha)

        # Chi-square from proportions (not integer counts) because the
        # summation test works with value sums, not observation counts —
        # a heuristic screen, since the multinomial variance model has no
        # sampling justification for sum shares.
        chi_sq = float(
            self.n
            * np.sum((sf.proportions - sf.expected_proportions) ** 2 / sf.expected_proportions)
        )
        dof = len(sf.proportions) - 1
        chi_crit = float(_chi2_dist.ppf(1.0 - alpha, dof))

        return SummationResult(
            test_name="summation",
            digits=sf.digits,
            sums=sf.sums,
            observed=sf.proportions,
            expected=sf.expected_proportions,
            z_scores=np.asarray(z, dtype=np.float64),
            significant_flags=np.asarray(sig, dtype=np.bool_),
            chi_square=chi_sq,
            chi_square_critical=chi_crit,
            chi_square_significant=bool(chi_sq > chi_crit),
            grand_sum=sf.grand_sum,
            n=self.n,
            alpha=alpha,
        )

    # ── pass-through tests ─────────────────────────────────────────────

    def distortion_factor(self, *, alpha: float = 0.05) -> DistortionResult:
        """Distortion Factor Model (Nigrini Eq. 6.1-6.10)."""
        return distortion_factor_test(self.clean_data, alpha=alpha)

    def mantissa_arc(self) -> MantissaArcResult:
        """Mantissa Arc Test (Alexander 2009, as presented in Nigrini 2012 Ch. 7)."""
        return mantissa_arc_test(self.clean_data)

    def number_duplication(self, *, top_n: int = 10) -> DuplicationResult:
        """Number Duplication Test (Nigrini Ch. 6)."""
        return number_duplication(self.clean_data, top_n=top_n)

    # ── fit against chance ─────────────────────────────────────────────

    def chance_fit(
        self,
        test: ChanceFitTest = "first_two_digits",
        *,
        alpha: float = 0.01,
        n_simulations: int = 10_000,
        seed: int = 0,
    ) -> ChanceFitResult:
        """Compare the MAD with random Benford samples of the same size.

        Unlike the MAD conformity levels, the comparison accounts for sample
        size, so it can be read on samples too small for those levels. It
        looks at both sides: a fit can be worse than sampling noise explains,
        or better, which is what numbers made to match Benford's Law can show.

        On large samples nearly all real data are further than chance; use
        the MAD conformity levels there.

        Parameters
        ----------
        test
            ``"first_digit"``, ``"second_digit"``, ``"third_digit"``,
            ``"first_two_digits"`` or ``"first_three_digits"``.
        alpha
            Threshold for each side, so data drawn at random from Benford's
            Law get one of the two flags with probability of about
            ``2 * alpha``.
        n_simulations
            Number of random samples.
        seed
            Seed of the simulation; the same seed gives the same result.

        Raises
        ------
        ValueError
            For an unknown test, *alpha* outside ``(0, 0.5)``, or too few
            simulations for a p-value below *alpha*.
        """
        if test not in _CHANCE_FIT_EXPECTED:
            raise ValueError(f"unknown test {test!r}; valid tests: {sorted(_CHANCE_FIT_EXPECTED)}")
        if not 0.0 < alpha < 0.5:
            raise ValueError(f"alpha must be between 0 and 0.5, got {alpha}")
        if (n_simulations + 1) * alpha <= 1.0:
            raise ValueError(f"{n_simulations} simulations are too few for alpha={alpha}")

        extractor, lo, hi = _DRILL_SPECS[test]
        expected = _CHANCE_FIT_EXPECTED[test]()
        freq = digit_counts(self.clean_data, extractor, np.arange(lo, hi + 1, dtype=np.int64))
        n = freq.total

        # The data go in as row 0 so ties with the simulated samples are exact.
        simulated = np.random.default_rng(seed).multinomial(n, expected, size=n_simulations)
        counts = np.vstack((freq.counts, simulated))
        mads = np.mean(np.abs(counts / n - expected), axis=1)
        p_closer = float(np.mean(mads <= mads[0]))
        p_further = float(np.mean(mads >= mads[0]))

        if p_closer < alpha:
            verdict = "closer_than_chance"
        elif p_further < alpha:
            verdict = "further_than_chance"
        else:
            verdict = "within_chance"

        return ChanceFitResult(
            test_name=test,
            n=n,
            mad=float(mads[0]),
            mad_null_mean=mad_null_mean(expected, n),
            p_closer=p_closer,
            p_further=p_further,
            verdict=verdict,
            alpha=alpha,
            n_simulations=n_simulations,
        )

    # ── drill-down and magnitude ───────────────────────────────────────

    def drill_down(self, test: DrillTest, digits: int | Sequence[int]) -> DrillDownResult:
        """Records behind one or more digits or digit combinations of a test.

        Nigrini (2012) Ch. 6, p. 117 describes number duplication as "a
        drill-down test that identifies the specific numbers that were
        causing the spikes on the first-order and summation graphs"; his
        Fig. 6.13 (pp. 127-128) queries the amounts with a given first-two
        digits, "the largest amounts first". This returns those records for
        any digit test.

        Parameters
        ----------
        test
            ``"first_digit"``, ``"second_digit"``, ``"third_digit"``,
            ``"first_two_digits"``, ``"first_three_digits"``,
            ``"last_two_digits"`` or ``"summation"`` (which uses the
            first-two digits).
        digits
            One bin or a sequence of bins, e.g. ``26`` or ``[35, 66]``.

        Returns
        -------
        DrillDownResult
            ``positions`` are 0-based positions in the input after
            :func:`~pybenford.utils.to_numeric_array` flattens it; for a
            pandas Series use ``series.iloc[result.positions]``. ``values``
            are the original signed values (with ``sign_filter="negative"``
            they are the negative numbers as passed). Rows are sorted by
            absolute value, largest first; ties keep input order. For each
            bin, the number of records equals that bin's count in the
            matching :class:`TestResult`.

        Raises
        ------
        ValueError
            For ``"second_order"`` (its records are differences between
            sorted neighbours, not input rows), an unknown test, or a digit
            outside the test's range.
        """
        name: str = test
        if name == "second_order":
            raise ValueError(
                "drill_down does not support 'second_order': its records are "
                "differences between sorted neighbours, not input rows"
            )
        if name not in _DRILL_SPECS:
            raise ValueError(f"unknown test {name!r}; valid tests: {sorted(_DRILL_SPECS)}")
        extractor, lo, hi = _DRILL_SPECS[name]

        wanted = np.atleast_1d(np.asarray(digits, dtype=np.int64))
        bad = wanted[(wanted < lo) | (wanted > hi)]
        if bad.size:
            raise ValueError(f"digit(s) {bad.tolist()} outside the {test} range {lo} to {hi}")

        bins = extractor(self.clean_data)
        in_range = np.isin(bins, np.arange(lo, hi + 1))
        mask = np.isin(bins, wanted)

        positions = self._positions[mask]
        values = self._raw[positions]
        record_bins = bins[mask].astype(np.int64)
        order = np.argsort(-np.abs(values), kind="stable")

        return DrillDownResult(
            test_name=test,
            digits=wanted,
            positions=positions[order],
            values=values[order],
            bins=record_bins[order],
            n_tested=int(np.sum(in_range)),
        )

    def digital_development(self, *, order: Literal[1, 2] = 1) -> DevelopmentResult:
        """Kossovsky's Digital Development Pattern (Kossovsky 2014, Ch. 43).

        Real-life data typically develop from "an approximate digital
        equality or even predominance of high digits" in their lowest orders
        of magnitude to "severe inequality" favouring low digits in their
        highest (p. 108). The test (pp. 149-153):

        1. Split the data at integral powers of ten into intervals
           ``[10**k, 10**(k+1))``, so 100 belongs to ``[100, 1000)`` (p. 149).
        2. Take the digit distribution of each interval as its own data set
           (p. 149).
        3. Drop edge intervals holding "less than 0.1% of overall data",
           repeating inward while the next edge interval is also below it
           (p. 150).
        4. Count the remaining intervals equally, unweighted (pp. 150,
           153-154).
        5. Measure each interval's skew. Order 1: ES12 = observed % of first
           digits 1 and 2 minus their Benford %, and SPD = sum of
           ``(O - B) / B`` over digits 1-2 plus ``(B - O) / B`` over 3-9
           (pp. 150, 155). Order 2 (pp. 160-161): ES04 = observed % of second
           digits 0-4 minus their Benford %, and SPD2 with 0-4 low and 5-9
           high. Expected proportions are pybenford's exact Benford values,
           not the book's rounded 47.7 and 54.7.
        6. Regress the skew on the interval index 1..L and read the line at
           both ends: ``left = b + a``, ``right = b * L + a`` (pp. 151-153).

        Tests I/III (endpoints) and II/IV (spread) use the thresholds in
        :data:`~pybenford.constants.DDP_CUTOFFS`. These are the author's
        empirical thresholds, set from observing many real-life data sets
        (p. 152). The Test II/IV sums grow with L;
        the source makes no adjustment for it.

        Interval membership uses the same significand as the digit
        extractors, so exact powers of ten land in the interval they start.
        An empty interval between included ones is skipped but keeps its
        index slot in the regression, with a warning. Kossovsky's p. 162
        example drops a 0.14% edge interval that his stated 0.1% rule would
        keep; pybenford follows the stated rule.

        Parameters
        ----------
        order
            1 for the first digit (Tests I and II), 2 for the second digit
            (Tests III and IV). Kossovsky says the second-order version
            "should not be performed on small data sets" (p. 160), without
            giving a size.

        Raises
        ------
        ValueError
            If *order* is not 1 or 2, or fewer than 2 intervals remain after
            the edge rule. Exactly 2 are allowed, but a small L gives
            "relatively large" slopes (p. 158).
        """
        if order not in (1, 2):
            raise ValueError(f"order must be 1 or 2, got {order!r}")

        x = self.clean_data
        sig = _significand(x)
        valid = ~np.isnan(sig)
        x = x[valid]
        k = np.rint(np.log10(x / sig[valid])).astype(np.int64)
        ks, counts = np.unique(k, return_counts=True)
        shares = counts / counts.sum()

        included = np.ones(len(ks), dtype=np.bool_)
        lo, hi = 0, len(ks) - 1
        while lo <= hi and shares[lo] < DDP_EDGE_SHARE:
            included[lo] = False
            lo += 1
        while hi >= lo and shares[hi] < DDP_EDGE_SHARE:
            included[hi] = False
            hi -= 1
        if int(np.sum(included)) < 2:
            raise ValueError(
                "digital_development needs at least 2 intervals after the 0.1% edge "
                f"rule, got {int(np.sum(included))}"
            )

        inc_ks = ks[included]
        slots = np.arange(inc_ks[0], inc_ks[-1] + 1)
        empty = slots[~np.isin(slots, inc_ks)]
        if empty.size:
            labels = ", ".join(_interval_label(10.0 ** int(e)) for e in empty)
            warnings.warn(
                f"digital_development: empty interior interval(s) {labels} skipped; "
                "each keeps its index slot in the regression",
                UserWarning,
                stacklevel=2,
            )

        if order == 1:
            digit = extract_first_digit(x).astype(np.int64)
            expected = first_digit_distribution()
            bins = np.arange(1, 10)
            low_mask = bins <= 2
        else:
            digit = extract_second_digit(x).astype(np.int64)
            expected = second_digit_distribution()
            bins = np.arange(0, 10)
            low_mask = bins <= 4

        row = np.searchsorted(ks, k)
        all_counts = np.zeros((len(ks), 10), dtype=np.float64)
        np.add.at(all_counts, (row, digit), 1.0)
        table = all_counts[included][:, bins]
        observed = table / table.sum(axis=1, keepdims=True)

        es = 100.0 * (observed[:, low_mask].sum(axis=1) - expected[low_mask].sum())
        rel = (observed - expected) / expected
        spd = rel[:, low_mask].sum(axis=1) - rel[:, ~low_mask].sum(axis=1)

        index = (inc_ks - inc_ks[0] + 1).astype(np.float64)
        n_slots = int(inc_ks[-1] - inc_ks[0] + 1)
        es_left, es_right = _regression_endpoints(index, es, n_slots)
        spd_left, spd_right = _regression_endpoints(index, spd, n_slots)
        es_abs_sum = float(np.sum(np.abs(es)))
        spd_abs_sum = float(np.sum(np.abs(spd)))

        cut = {name: value for name, (value, _page) in DDP_CUTOFFS[order].items()}
        return DevelopmentResult(
            order=order,
            interval_lows=(10.0**ks).astype(np.float64),
            counts=counts.astype(np.int64),
            included=included,
            es=es,
            spd=spd,
            es_left=es_left,
            es_right=es_right,
            spd_left=spd_left,
            spd_right=spd_right,
            es_abs_sum=es_abs_sum,
            spd_abs_sum=spd_abs_sum,
            endpoints_pass_es=bool(es_left < cut["es_left"] and es_right > cut["es_right"]),
            endpoints_pass_spd=bool(spd_left < cut["spd_left"] and spd_right > cut["spd_right"]),
            spread_pass_es=bool(es_abs_sum > cut["es_abs_sum"]),
            spread_pass_spd=bool(spd_abs_sum > cut["spd_abs_sum"]),
        )

    def magnitude(self) -> MagnitudeResult:
        """Order-of-magnitude report on the cleaned data (Kossovsky 2014).

        Information only: no pass/fail. Kossovsky gives "Order Of
        Magnitude (OOM) = Log(Max) – Log(Min) > 3" as "a very liberal
        definition" (p. 33), "too liberal, unless the definitions of
        maximum and minimum values exclude outliers", and prefers the
        order of magnitude of variability, "OMV = LOG(90th percentile) −
        LOG(10th percentile) > 3" (pp. 34, 187), which "should always
        constitute the criteria for compliance, not OOM" (p. 91). In his
        simulations "approximately only 2.2 OMV is required" (p. 274).
        pybenford gives no verdict because its own reference data, the
        3,144 US county populations, have OMV below both 3 and 2.2 yet
        close conformity on the first-digit MAD.

        Percentiles use :func:`numpy.percentile` with its default linear
        interpolation. One record, or constant data, gives 0 for both
        measures.
        """
        x = self.clean_data
        minimum = float(np.min(x))
        maximum = float(np.max(x))
        p10, p90 = (float(v) for v in np.percentile(x, [10, 90]))
        return MagnitudeResult(
            oom=float(np.log10(maximum) - np.log10(minimum)),
            omv=float(np.log10(p90) - np.log10(p10)),
            minimum=minimum,
            maximum=maximum,
            p10=p10,
            p90=p90,
            n=self.n,
        )
