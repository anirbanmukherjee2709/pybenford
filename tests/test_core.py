"""Tests for pybenford.core — the BenfordAnalysis public API."""

from __future__ import annotations

import warnings
from typing import Any

import numpy as np
import pytest

from pybenford.core import (
    BenfordAnalysis,
    LowExpectedCountWarning,
    MADSampleSizeWarning,
    SmallSampleWarning,
    SummationResult,
    TestResult,
)
from pybenford.distributions import first_digit_distribution, first_two_digits_distribution
from pybenford.statistics import DistortionResult, MantissaArcResult, mad_null_mean
from pybenford.utils import DuplicationResult

# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------


def _benford_data(n: int = 5000, seed: int = 42) -> np.ndarray:  # type: ignore[type-arg]
    """Generate data whose first digits follow Benford's law."""
    rng = np.random.default_rng(seed)
    mantissas = rng.uniform(0, 1, n)
    return 10.0 ** (mantissas + rng.integers(1, 5, n))


# ═══════════════════════════════════════════════════════════════════════════
# Constructor
# ═══════════════════════════════════════════════════════════════════════════


class TestConstructor:
    def test_from_list(self) -> None:
        ba = BenfordAnalysis([10, 20, 30, 40, 50, 60, 70, 80, 90])
        assert ba.n == 9

    def test_from_numpy(self) -> None:
        ba = BenfordAnalysis(np.arange(10, 110, dtype=np.float64))
        assert ba.n == 100

    def test_sign_filter_positive(self) -> None:
        ba = BenfordAnalysis([-10, -20, 30, 40], sign_filter="positive")
        assert ba.n == 2
        np.testing.assert_array_equal(ba.clean_data, [30.0, 40.0])

    def test_sign_filter_negative(self) -> None:
        ba = BenfordAnalysis([-10, -20, 30, 40], sign_filter="negative")
        assert ba.n == 2
        np.testing.assert_array_equal(ba.clean_data, [10.0, 20.0])

    def test_min_abs_value(self) -> None:
        ba = BenfordAnalysis([1, 5, 10, 100], min_abs_value=10.0)
        assert ba.n == 2

    def test_drop_zero(self) -> None:
        ba = BenfordAnalysis([0, 10, 20], drop_zero=True)
        assert ba.n == 2

    def test_profile_on_raw_data(self) -> None:
        ba = BenfordAnalysis([100, 5, 0, -3, -50])
        assert ba.profile.total_count == 5
        assert ba.n == 4  # zero dropped by default

    def test_cleaning_report(self) -> None:
        ba = BenfordAnalysis([np.nan, 0, 10, 20, np.inf], drop_zero=True)
        assert ba.cleaning_report.nan_inf_removed == 2
        assert ba.cleaning_report.zeros_removed == 1
        assert ba.cleaning_report.clean_count == 2

    def test_empty_after_cleaning_raises(self) -> None:
        with pytest.raises(ValueError, match="no data remains"):
            BenfordAnalysis([0, 0, 0], drop_zero=True)

    def test_all_nan_raises(self) -> None:
        with pytest.raises(ValueError, match="no data remains"):
            BenfordAnalysis([np.nan, np.nan])


# ═══════════════════════════════════════════════════════════════════════════
# first_digit
# ═══════════════════════════════════════════════════════════════════════════


class TestFirstDigit:
    def test_result_type_and_shape(self) -> None:
        ba = BenfordAnalysis(_benford_data())
        r = ba.first_digit()
        assert isinstance(r, TestResult)
        assert r.test_name == "first_digit"
        assert len(r.digits) == 9
        assert len(r.counts) == 9
        assert len(r.observed) == 9
        assert len(r.expected) == 9
        assert len(r.z_scores) == 9
        assert len(r.significant_flags) == 9

    def test_observed_sums_to_one(self) -> None:
        r = BenfordAnalysis(_benford_data()).first_digit()
        assert r.observed.sum() == pytest.approx(1.0)

    def test_expected_matches_distribution(self) -> None:
        r = BenfordAnalysis(_benford_data()).first_digit()
        np.testing.assert_allclose(r.expected, first_digit_distribution())

    def test_benford_data_shows_conformity(self) -> None:
        r = BenfordAnalysis(_benford_data(10_000)).first_digit()
        assert r.mad_conformity in ("close_conformity", "acceptable_conformity")
        assert not r.chi_square_significant

    def test_uniform_data_shows_nonconformity(self) -> None:
        rng = np.random.default_rng(0)
        data = rng.integers(10, 100, 5000).astype(np.float64)
        r = BenfordAnalysis(data).first_digit()
        assert r.mad_conformity == "nonconformity"

    def test_alpha_parameter(self) -> None:
        ba = BenfordAnalysis(_benford_data())
        r = ba.first_digit(alpha=0.01)
        assert r.alpha == 0.01


# ═══════════════════════════════════════════════════════════════════════════
# second_digit
# ═══════════════════════════════════════════════════════════════════════════


class TestSecondDigit:
    def test_result_shape(self) -> None:
        r = BenfordAnalysis(_benford_data()).second_digit()
        assert r.test_name == "second_digit"
        assert len(r.digits) == 10

    def test_benford_data_conforms(self) -> None:
        r = BenfordAnalysis(_benford_data(10_000)).second_digit()
        assert r.mad_conformity in ("close_conformity", "acceptable_conformity")


# ═══════════════════════════════════════════════════════════════════════════
# third_digit
# ═══════════════════════════════════════════════════════════════════════════


class TestThirdDigit:
    def test_result_shape(self) -> None:
        r = BenfordAnalysis(_benford_data()).third_digit()
        assert r.test_name == "third_digit"
        assert len(r.digits) == 10

    def test_mad_not_applicable(self) -> None:
        r = BenfordAnalysis(_benford_data()).third_digit()
        assert r.mad_conformity == "not_applicable"


# ═══════════════════════════════════════════════════════════════════════════
# first_two_digits
# ═══════════════════════════════════════════════════════════════════════════


class TestFirstTwoDigits:
    def test_result_shape(self) -> None:
        r = BenfordAnalysis(_benford_data()).first_two_digits()
        assert r.test_name == "first_two_digits"
        assert len(r.digits) == 90

    def test_expected_matches(self) -> None:
        r = BenfordAnalysis(_benford_data()).first_two_digits()
        np.testing.assert_allclose(r.expected, first_two_digits_distribution())

    def test_benford_data_conforms(self) -> None:
        r = BenfordAnalysis(_benford_data(10_000)).first_two_digits()
        assert r.mad_conformity in (
            "close_conformity",
            "acceptable_conformity",
            "marginally_acceptable_conformity",
        )


# ═══════════════════════════════════════════════════════════════════════════
# first_three_digits
# ═══════════════════════════════════════════════════════════════════════════


class TestFirstThreeDigits:
    def test_result_shape(self) -> None:
        r = BenfordAnalysis(_benford_data()).first_three_digits()
        assert r.test_name == "first_three_digits"
        assert len(r.digits) == 900


# ═══════════════════════════════════════════════════════════════════════════
# last_two_digits
# ═══════════════════════════════════════════════════════════════════════════


class TestLastTwoDigits:
    def test_result_shape(self) -> None:
        r = BenfordAnalysis(_benford_data()).last_two_digits()
        assert r.test_name == "last_two_digits"
        assert len(r.digits) == 100

    def test_uniform_expected(self) -> None:
        r = BenfordAnalysis(_benford_data()).last_two_digits()
        np.testing.assert_allclose(r.expected, 0.01)

    def test_mad_not_applicable(self) -> None:
        r = BenfordAnalysis(_benford_data()).last_two_digits()
        assert r.mad_conformity == "not_applicable"


# ═══════════════════════════════════════════════════════════════════════════
# second_order
# ═══════════════════════════════════════════════════════════════════════════


class TestSecondOrder:
    def test_result_type(self) -> None:
        r = BenfordAnalysis(_benford_data()).second_order()
        assert isinstance(r, TestResult)
        assert r.test_name == "second_order"
        assert len(r.digits) == 90

    def test_first_three_variant(self) -> None:
        r = BenfordAnalysis(_benford_data()).second_order(digits="first_three")
        assert len(r.digits) == 900


# ═══════════════════════════════════════════════════════════════════════════
# summation
# ═══════════════════════════════════════════════════════════════════════════


class TestSummation:
    def test_result_type(self) -> None:
        r = BenfordAnalysis(_benford_data()).summation()
        assert isinstance(r, SummationResult)
        assert r.test_name == "summation"
        assert len(r.digits) == 90
        assert len(r.sums) == 90

    def test_expected_uniform(self) -> None:
        r = BenfordAnalysis(_benford_data()).summation()
        np.testing.assert_allclose(r.expected, 1.0 / 90.0)

    def test_grand_sum_positive(self) -> None:
        r = BenfordAnalysis(_benford_data()).summation()
        assert r.grand_sum > 0


# ═══════════════════════════════════════════════════════════════════════════
# distortion_factor
# ═══════════════════════════════════════════════════════════════════════════


class TestDistortionFactor:
    def test_returns_distortion_result(self) -> None:
        r = BenfordAnalysis(_benford_data()).distortion_factor()
        assert isinstance(r, DistortionResult)

    def test_expected_mean_value(self) -> None:
        r = BenfordAnalysis(_benford_data()).distortion_factor()
        assert r.expected_mean == pytest.approx(39.0865)


# ═══════════════════════════════════════════════════════════════════════════
# mantissa_arc
# ═══════════════════════════════════════════════════════════════════════════


class TestMantissaArc:
    def test_returns_mantissa_result(self) -> None:
        r = BenfordAnalysis(_benford_data()).mantissa_arc()
        assert isinstance(r, MantissaArcResult)
        assert 0.0 <= r.L2 <= 1.0


# ═══════════════════════════════════════════════════════════════════════════
# number_duplication
# ═══════════════════════════════════════════════════════════════════════════


class TestNumberDuplication:
    def test_returns_duplication_result(self) -> None:
        data = [100.0] * 5 + [200.0] * 3 + [300.0]
        r = BenfordAnalysis(data).number_duplication()
        assert isinstance(r, DuplicationResult)
        assert r.values[0] == 100.0
        assert r.counts[0] == 5

    def test_top_n(self) -> None:
        data = [10, 20, 30, 40, 50, 60, 70, 80, 90]
        r = BenfordAnalysis(data).number_duplication(top_n=3)
        assert len(r.values) == 3


# ═══════════════════════════════════════════════════════════════════════════
# Edge cases
# ═══════════════════════════════════════════════════════════════════════════


class TestEdgeCases:
    def test_small_dataset(self) -> None:
        ba = BenfordAnalysis([10, 20, 30, 40, 50])
        r = ba.first_digit()
        assert r.n == 5

    def test_all_same_value(self) -> None:
        ba = BenfordAnalysis([42.0] * 100)
        r = ba.first_digit()
        assert r.counts[3] == 100  # digit 4
        assert r.mad_conformity == "nonconformity"

    def test_single_value_first_digit(self) -> None:
        ba = BenfordAnalysis([999.0])
        r = ba.first_digit()
        assert r.n == 1

    def test_mixed_magnitudes(self) -> None:
        data = [10, 100, 1000, 10_000, 100_000]
        ba = BenfordAnalysis(data)
        r = ba.first_digit()
        assert r.counts[0] == 5  # all start with 1


# ═══════════════════════════════════════════════════════════════════════════
# Small-sample warnings (effective sample, Nigrini 2012, p. 20)
# ═══════════════════════════════════════════════════════════════════════════


def _make_analysis(n: int) -> BenfordAnalysis:
    """Build a BenfordAnalysis from log-uniform data of exact length n.

    The constructor's own small-sample warning (n < 1000) is suppressed
    so per-test warning assertions see only the effective-sample check.
    """
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SmallSampleWarning)
        return BenfordAnalysis(_benford_data(n))


class TestSmallSampleWarnings:
    # For second_order the effective sample is len(data) - 1, so the
    # 299/300 boundary needs one extra input value.
    @pytest.mark.parametrize(
        ("method", "warn_n", "silent_n"),
        [
            ("first_two_digits", 299, 300),
            ("first_three_digits", 299, 300),
            ("second_order", 300, 301),
            ("summation", 299, 300),
        ],
    )
    def test_effective_sample_boundary(self, method: str, warn_n: int, silent_n: int) -> None:
        ba = _make_analysis(warn_n)
        with pytest.warns(SmallSampleWarning):
            getattr(ba, method)()

        ba = _make_analysis(silent_n)
        with warnings.catch_warnings():
            warnings.simplefilter("error", SmallSampleWarning)
            getattr(ba, method)()

    def test_constructor_warns_at_999(self) -> None:
        with pytest.warns(SmallSampleWarning):
            BenfordAnalysis(_benford_data(999))

    def test_constructor_silent_at_1000(self) -> None:
        with warnings.catch_warnings():
            warnings.simplefilter("error", SmallSampleWarning)
            BenfordAnalysis(_benford_data(1000))

    def test_second_order_warns_on_effective_sample_not_input(self) -> None:
        # 1000 inputs pass the constructor check, but 999 ties collapse
        # the second-order test to an effective sample of 1.
        data = np.concatenate([np.full(999, 5000.0), np.array([1234.5])])
        with warnings.catch_warnings():
            warnings.simplefilter("error", SmallSampleWarning)
            ba = BenfordAnalysis(data)
        with pytest.warns(SmallSampleWarning):
            ba.second_order()


# ═══════════════════════════════════════════════════════════════════════════
# Low expected chi-square cell counts (Nigrini Ch. 1, p. 21)
# ═══════════════════════════════════════════════════════════════════════════


class TestLowExpectedCountWarning:
    def test_first_two_at_1000_warns(self) -> None:
        # Nigrini's own example: at N = 1,000 the expected count for 99 is 4.36.
        ba = _make_analysis(1000)
        n_low = int(np.sum(first_two_digits_distribution() * 1000 < 5))
        with pytest.warns(LowExpectedCountWarning) as record:
            ba.first_two_digits()
        low = [w for w in record if issubclass(w.category, LowExpectedCountWarning)]
        assert len(low) == 1
        message = str(low[0].message)
        assert f"{n_low} of 90" in message
        assert "smallest 4.36" in message

    def test_first_digit_at_1000_silent(self) -> None:
        ba = _make_analysis(1000)
        with warnings.catch_warnings():
            warnings.simplefilter("error", LowExpectedCountWarning)
            ba.first_digit()

    def test_not_a_small_sample_warning(self) -> None:
        # Filters on SmallSampleWarning must not swallow (or escalate) it.
        assert not issubclass(LowExpectedCountWarning, SmallSampleWarning)


# ═══════════════════════════════════════════════════════════════════════════
# MAD label below its usable sample size
# ═══════════════════════════════════════════════════════════════════════════


class TestMADSampleSizeWarning:
    @pytest.mark.parametrize(
        ("method", "warn_n", "silent_n"),
        [
            ("first_digit", 300, 400),
            ("second_digit", 500, 1000),
            ("first_two_digits", 1800, 2000),
            ("first_three_digits", 3000, 4000),
            ("second_order", 1800, 2001),
        ],
    )
    def test_boundary(self, method: str, warn_n: int, silent_n: int) -> None:
        ba = _make_analysis(warn_n)
        with pytest.warns(MADSampleSizeWarning, match=f"^{method} test: with "):
            getattr(ba, method)()

        ba = _make_analysis(silent_n)
        with warnings.catch_warnings():
            warnings.simplefilter("error", MADSampleSizeWarning)
            getattr(ba, method)()

    @pytest.mark.parametrize("method", ["third_digit", "last_two_digits"])
    def test_silent_without_a_label(self, method: str) -> None:
        ba = _make_analysis(100)
        with warnings.catch_warnings():
            warnings.simplefilter("error", MADSampleSizeWarning)
            getattr(ba, method)()

    def test_not_a_small_sample_warning(self) -> None:
        assert not issubclass(MADSampleSizeWarning, SmallSampleWarning)

    def test_message_names_a_test_chance_fit_accepts(self) -> None:
        ba = _make_analysis(300)
        with pytest.warns(MADSampleSizeWarning, match=r'use chance_fit\("first_digit"\)'):
            ba.first_digit()
        with pytest.warns(MADSampleSizeWarning, match="compare mad with mad_null_mean"):
            ba.second_order()


# ═══════════════════════════════════════════════════════════════════════════
# Fit against chance
# ═══════════════════════════════════════════════════════════════════════════


class TestChanceFit:
    @pytest.mark.parametrize(
        "test",
        ["first_digit", "second_digit", "third_digit", "first_two_digits", "first_three_digits"],
    )
    def test_mad_matches_the_digit_test(self, test: Any) -> None:
        ba = _make_analysis(1500)
        result = ba.chance_fit(test, n_simulations=200)
        digit_test = getattr(ba, test)()
        assert result.mad == pytest.approx(digit_test.mad, abs=1e-15)
        assert result.mad_null_mean == digit_test.mad_null_mean
        assert (result.test_name, result.n) == (test, digit_test.n)

    def test_exact_shares_are_closer_than_chance(self) -> None:
        counts = np.rint(first_two_digits_distribution() * 1000).astype(int)
        result = BenfordAnalysis(np.repeat(np.arange(10, 100), counts)).chance_fit()
        assert result.verdict == "closer_than_chance"
        assert result.p_closer == pytest.approx(1 / 10_001)
        assert result.p_further == 1.0

    def test_uniform_digits_are_further_than_chance(self) -> None:
        result = BenfordAnalysis(np.tile(np.arange(10, 100), 12)).chance_fit()
        assert result.verdict == "further_than_chance"
        assert result.p_further == pytest.approx(1 / 10_001)

    def test_random_benford_flag_rates(self) -> None:
        rng = np.random.default_rng(7)
        samples = 10 ** rng.uniform(2, 6, size=(1000, 400))
        verdicts = [
            BenfordAnalysis(row).chance_fit("first_digit", alpha=0.05, n_simulations=1000).verdict
            for row in samples
        ]
        # Binomial(1000, 0.05) has a standard deviation of 0.007.
        assert np.mean([v == "closer_than_chance" for v in verdicts]) == pytest.approx(
            0.05, abs=0.025
        )
        assert np.mean([v == "further_than_chance" for v in verdicts]) == pytest.approx(
            0.05, abs=0.025
        )

    def test_simulated_mean_matches_the_closed_form(self) -> None:
        # The simulation and mad_null_mean are independent routes to the null.
        p = first_two_digits_distribution()
        counts = np.random.default_rng(0).multinomial(500, p, size=20_000)
        simulated = np.abs(counts / 500 - p).mean()
        assert simulated == pytest.approx(mad_null_mean(p, 500), rel=0.002)

    def test_single_record(self) -> None:
        result = BenfordAnalysis([1.0]).chance_fit("first_digit")
        assert result.verdict == "within_chance"
        assert result.p_closer == pytest.approx(np.log10(2), abs=0.02)
        assert result.p_further == 1.0

    def test_same_seed_same_result(self) -> None:
        ba = _make_analysis(500)
        assert ba.chance_fit() == ba.chance_fit()

    @pytest.mark.parametrize(
        ("kwargs", "match"),
        [
            ({"test": "second_order"}, "unknown test"),
            ({"alpha": 0.0}, "alpha must be"),
            ({"alpha": 0.5}, "alpha must be"),
            ({"n_simulations": 99}, "too few"),
        ],
    )
    def test_invalid_arguments(self, kwargs: dict[str, Any], match: str) -> None:
        with pytest.raises(ValueError, match=match):
            _make_analysis(500).chance_fit(**kwargs)

    def test_report(self) -> None:
        text = str(BenfordAnalysis(np.tile(np.arange(10, 100), 12)).chance_fit())
        assert "Chance Fit, First Two Digits  (n=1,080)" in text
        assert "Further than chance  (alpha=0.01 per side)" in text
        assert "not evidence of fraud" in " ".join(text.split())
        assert max(map(len, text.splitlines())) <= 55


class TestLastTwoDigitsFractionWarning:
    def test_cents_warn_and_values_are_still_rounded(self) -> None:
        ba = BenfordAnalysis(np.full(1000, 1234.56))
        with pytest.warns(UserWarning, match="multiply amounts by 100"):
            result = ba.last_two_digits()
        assert result.counts[35] == 1000

    def test_whole_numbers_silent(self) -> None:
        ba = BenfordAnalysis(np.arange(1000, 2000))
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            ba.last_two_digits()


# ═══════════════════════════════════════════════════════════════════════════
# SSD distance bands (Kossovsky 2014)
# ═══════════════════════════════════════════════════════════════════════════


class TestSSDFields:
    _BANDED = ("first_digit", "second_digit", "first_two_digits", "last_two_digits")

    @staticmethod
    def _all_results(ba: BenfordAnalysis) -> list[TestResult]:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return [
                ba.first_digit(),
                ba.second_digit(),
                ba.third_digit(),
                ba.first_two_digits(),
                ba.first_three_digits(),
                ba.last_two_digits(),
                ba.second_order(digits="first_two"),
                ba.second_order(digits="first_three"),
            ]

    def test_all_methods_set_ssd_fields(self) -> None:
        ba = BenfordAnalysis(_benford_data())
        valid = {"ideal", "acceptable", "marginal", "non_benford"}
        for r in self._all_results(ba):
            assert isinstance(r.ssd, float)
            assert isinstance(r.ssd_band, str)
            assert isinstance(r.ssd_null_mean, float)
            assert r.ssd >= 0.0
            assert r.ssd_null_mean > 0.0
            assert isinstance(r.mad_null_mean, float)
            assert r.mad_null_mean > 0.0
            if r.test_name in self._BANDED:
                assert r.ssd_band in valid
            else:
                assert r.ssd_band == "not_applicable"

    def test_unbanded_tests_not_applicable(self) -> None:
        ba = BenfordAnalysis(_benford_data())
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            assert ba.third_digit().ssd_band == "not_applicable"
            assert ba.first_three_digits().ssd_band == "not_applicable"
            assert ba.second_order(digits="first_two").ssd_band == "not_applicable"
            assert ba.second_order(digits="first_three").ssd_band == "not_applicable"

    def test_ssd_formula_on_own_arrays(self) -> None:
        ba = BenfordAnalysis(_benford_data())
        for r in self._all_results(ba):
            assert r.ssd == pytest.approx(10_000 * np.sum((r.observed - r.expected) ** 2))

    def test_null_mean_formula(self) -> None:
        ba = BenfordAnalysis(_benford_data())
        for r in self._all_results(ba):
            assert r.ssd_null_mean == pytest.approx(10_000 * (1.0 - np.sum(r.expected**2)) / r.n)

    def test_null_mean_matches_multinomial_simulation(self) -> None:
        rng = np.random.default_rng(0)
        pe = first_digit_distribution()
        n = 1000
        counts = rng.multinomial(n, pe, size=20_000)
        sim = 10_000 * np.sum((counts / n - pe) ** 2, axis=1)
        floor = 10_000 * (1.0 - np.sum(pe**2)) / n
        assert float(np.mean(sim)) == pytest.approx(floor, rel=0.02)

    def test_first_digit_band_matches_value(self) -> None:
        # Concentrated data: all ones -> far from Benford.
        ba = BenfordAnalysis([1.0, 10.0, 100.0, 1000.0] * 300)
        r = ba.first_digit()
        assert r.ssd > 100.0
        assert r.ssd_band == "non_benford"


# ═══════════════════════════════════════════════════════════════════════════
# Drill-down (Nigrini 2012, Ch. 6)
# ═══════════════════════════════════════════════════════════════════════════


_DRILL_TO_RESULT = {
    "first_digit": "first_digit",
    "second_digit": "second_digit",
    "third_digit": "third_digit",
    "first_two_digits": "first_two_digits",
    "first_three_digits": "first_three_digits",
    "last_two_digits": "last_two_digits",
    "summation": "first_two_digits",
}


class TestDrillDown:
    @staticmethod
    def _signed_data() -> np.ndarray:  # type: ignore[type-arg]
        rng = np.random.default_rng(7)
        data = np.round(_benford_data(5000, seed=3), 2)
        signs = np.where(rng.uniform(size=data.size) < 0.3, -1.0, 1.0)
        return data * signs

    @pytest.mark.parametrize("test", list(_DRILL_TO_RESULT))
    def test_counts_match_test_result(self, test: str) -> None:
        ba = BenfordAnalysis(self._signed_data())
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            ref = getattr(ba, _DRILL_TO_RESULT[test])()
        for digit, count in zip(ref.digits, ref.counts, strict=True):
            dd = ba.drill_down(test, int(digit))  # type: ignore[arg-type]
            assert len(dd.positions) == count
            assert np.all(dd.bins == digit)
        assert ba.drill_down(test, ref.digits.tolist()).n_tested == ref.n  # type: ignore[arg-type]

    def test_values_are_original_signed(self) -> None:
        data = self._signed_data()
        ba = BenfordAnalysis(data)
        dd = ba.drill_down("first_two_digits", list(range(10, 100)))
        assert len(dd.positions) == ba.n
        np.testing.assert_array_equal(dd.values, data[dd.positions])
        assert np.any(dd.values < 0)
        assert dd.positions.dtype == np.int64
        assert dd.values.dtype == np.float64
        assert dd.bins.dtype == np.int64

    def test_sorted_by_abs_desc_with_stable_ties(self) -> None:
        data = [26.0, -2600.0, 265.0, 2600.0, 26.5, -26.0, 1000.0]
        dd = BenfordAnalysis(data).drill_down("summation", 26)
        np.testing.assert_array_equal(dd.values, [-2600.0, 2600.0, 265.0, 26.5, 26.0, -26.0])
        np.testing.assert_array_equal(dd.positions, [1, 3, 2, 4, 0, 5])

    def test_digits_field_and_multiple_bins(self) -> None:
        dd = BenfordAnalysis([11.0, 22.0, 33.0, 2.5]).drill_down("first_digit", [2, 3])
        np.testing.assert_array_equal(dd.digits, [2, 3])
        np.testing.assert_array_equal(dd.values, [33.0, 22.0, 2.5])
        np.testing.assert_array_equal(dd.bins, [3, 2, 2])
        assert dd.test_name == "first_digit"
        assert dd.n_tested == 4

    def test_second_order_raises(self) -> None:
        ba = BenfordAnalysis(_benford_data())
        with pytest.raises(ValueError, match="second_order"):
            ba.drill_down("second_order", 26)  # type: ignore[arg-type]

    def test_unknown_test_raises(self) -> None:
        ba = BenfordAnalysis(_benford_data())
        with pytest.raises(ValueError, match="unknown test"):
            ba.drill_down("fourth_digit", 1)  # type: ignore[arg-type]

    @pytest.mark.parametrize(
        ("test", "digit", "rng_text"),
        [
            ("first_digit", 0, "1 to 9"),
            ("second_digit", 10, "0 to 9"),
            ("first_two_digits", 9, "10 to 99"),
            ("first_three_digits", 1000, "100 to 999"),
            ("last_two_digits", 100, "0 to 99"),
            ("summation", 100, "10 to 99"),
        ],
    )
    def test_out_of_range_digit_raises(self, test: str, digit: int, rng_text: str) -> None:
        ba = BenfordAnalysis(_benford_data())
        with pytest.raises(ValueError, match=rng_text):
            ba.drill_down(test, digit)  # type: ignore[arg-type]

    def test_empty_bin_returns_empty_arrays(self) -> None:
        dd = BenfordAnalysis([11.0, 12.0, 13.0]).drill_down("first_digit", 9)
        assert dd.positions.size == 0
        assert dd.values.size == 0
        assert dd.bins.size == 0
        assert dd.n_tested == 3

    def test_positions_survive_cleaning_drops(self) -> None:
        data = [np.nan, 15.0, 0.0, -17.0, 120.0, np.inf, -1.5, 0.0, 19.0, 3.0]
        ba = BenfordAnalysis(data)
        dd = ba.drill_down("first_digit", 1)
        np.testing.assert_array_equal(dd.positions, [4, 8, 3, 1, 6])
        np.testing.assert_array_equal(dd.values, [120.0, 19.0, -17.0, 15.0, -1.5])

        pos = BenfordAnalysis(data, sign_filter="positive").drill_down("first_digit", 1)
        np.testing.assert_array_equal(pos.positions, [4, 8, 1])

        neg = BenfordAnalysis(data, sign_filter="negative").drill_down("first_digit", 1)
        np.testing.assert_array_equal(neg.positions, [3, 6])
        np.testing.assert_array_equal(neg.values, [-17.0, -1.5])

        small = BenfordAnalysis(data, min_abs_value=10.0).drill_down("first_digit", [1, 3])
        np.testing.assert_array_equal(small.positions, [4, 8, 3, 1])

    def test_pandas_iloc(self) -> None:
        pd = pytest.importorskip("pandas")
        s = pd.Series([15.0, np.nan, 250.0, 1.2], index=["a", "b", "c", "d"])
        dd = BenfordAnalysis(s).drill_down("first_digit", 1)
        assert list(s.iloc[dd.positions].index) == ["a", "d"]


# ═══════════════════════════════════════════════════════════════════════════
# Order-of-magnitude report (Kossovsky 2014)
# ═══════════════════════════════════════════════════════════════════════════


class TestMagnitude:
    def test_kossovsky_p175_omv(self) -> None:
        # p. 175, US county area: P90 = 1843.1, P10 = 286.0, OMV = 0.81.
        assert np.log10(1843.1) - np.log10(286.0) == pytest.approx(0.81, abs=0.005)
        # n = 11 puts the 10th and 90th percentiles exactly on the 2nd and 10th
        # sorted values under linear interpolation.
        data = [100.0, 286.0, 300.0, 400.0, 500.0, 600.0, 700.0, 800.0, 900.0, 1843.1, 5000.0]
        m = BenfordAnalysis(data).magnitude()
        assert m.p10 == pytest.approx(286.0)
        assert m.p90 == pytest.approx(1843.1)
        assert m.omv == pytest.approx(np.log10(1843.1) - np.log10(286.0))
        assert m.omv == pytest.approx(0.81, abs=0.005)
        assert m.oom == pytest.approx(np.log10(5000.0) - np.log10(100.0))
        assert m.minimum == 100.0
        assert m.maximum == 5000.0
        assert m.n == 11

    def test_single_record_gives_zero(self) -> None:
        m = BenfordAnalysis([123.0]).magnitude()
        assert m.oom == 0.0
        assert m.omv == 0.0

    def test_constant_data_gives_zero(self) -> None:
        m = BenfordAnalysis([42.0] * 50).magnitude()
        assert m.oom == 0.0
        assert m.omv == 0.0

    def test_respects_sign_filter(self) -> None:
        data = [-1000.0, -10.0, 5.0, 50_000.0]
        neg = BenfordAnalysis(data, sign_filter="negative").magnitude()
        assert neg.minimum == 10.0
        assert neg.maximum == 1000.0
        assert neg.oom == pytest.approx(2.0)
        allm = BenfordAnalysis(data).magnitude()
        assert allm.oom == pytest.approx(np.log10(50_000.0) - np.log10(5.0))


# ═══════════════════════════════════════════════════════════════════════════
# Digital Development Pattern (Kossovsky 2014, Ch. 43)
# ═══════════════════════════════════════════════════════════════════════════


def _spread(low: float, count: int, seed: int) -> np.ndarray:  # type: ignore[type-arg]
    """``count`` log-uniform values in ``[low, 10 * low)``."""
    rng = np.random.default_rng(seed)
    return low * 10.0 ** rng.uniform(0.0, 0.999, count)


class TestDigitalDevelopment:
    def test_regression_helper_p152(self) -> None:
        from pybenford.core import _regression_endpoints

        es12 = np.array([-25.5, -34.4, -11.2, 9.3, 18.6, 32.8])
        left, right = _regression_endpoints(np.arange(1.0, 7.0), es12, 6)
        assert left == pytest.approx(-35.3, abs=0.5)
        assert right == pytest.approx(32.2, abs=0.5)

    def test_regression_helper_p162(self) -> None:
        from pybenford.core import _regression_endpoints

        es04 = np.array([-3.6, -2.7, 2.8, 5.1, 12.7])
        left, right = _regression_endpoints(np.arange(1.0, 6.0), es04, 5)
        assert left == pytest.approx(-5.3, abs=0.5)
        assert right == pytest.approx(10.7, abs=0.5)
        assert float(np.sum(np.abs(es04))) == pytest.approx(26.9, abs=0.05)

    def test_edge_rule_drops_009_keeps_011_percent(self) -> None:
        data = np.concatenate(
            [
                _spread(1.0, 9, 1),  # 0.09% at the left edge: dropped
                _spread(10.0, 3000, 2),
                _spread(100.0, 4000, 3),
                _spread(1000.0, 2980, 4),
                _spread(10_000.0, 11, 5),  # 0.11% at the right edge: kept
            ]
        )
        assert data.size == 10_000
        r = BenfordAnalysis(data).digital_development()
        np.testing.assert_array_equal(r.interval_lows, [1.0, 10.0, 100.0, 1000.0, 10_000.0])
        np.testing.assert_array_equal(r.counts, [9, 3000, 4000, 2980, 11])
        np.testing.assert_array_equal(r.included, [False, True, True, True, True])
        assert r.es.size == 4
        assert r.spd.size == 4

    def test_edge_rule_repeats_inward(self) -> None:
        data = np.concatenate(
            [
                _spread(1.0, 5, 1),
                _spread(10.0, 5, 2),  # also below 0.1%: dropped too
                _spread(100.0, 5000, 3),
                _spread(1000.0, 4990, 4),
            ]
        )
        r = BenfordAnalysis(data).digital_development()
        np.testing.assert_array_equal(r.included, [False, False, True, True])

    def test_edge_rule_drops_right_edge(self) -> None:
        data = np.concatenate(
            [
                _spread(10.0, 5000, 1),
                _spread(100.0, 4990, 2),
                _spread(1000.0, 4, 3),
                _spread(10_000.0, 6, 4),  # both right-edge intervals below 0.1%
            ]
        )
        r = BenfordAnalysis(data).digital_development()
        np.testing.assert_array_equal(r.included, [True, True, False, False])

    def test_power_of_ten_lands_in_interval_it_starts(self) -> None:
        data = np.concatenate([np.full(50, 1000.0), np.full(50, 999.0), np.full(50, 100.0)])
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SmallSampleWarning)
            r = BenfordAnalysis(data).digital_development()
        np.testing.assert_array_equal(r.interval_lows, [100.0, 1000.0])
        np.testing.assert_array_equal(r.counts, [100, 50])

    def test_fewer_than_two_intervals_raises(self) -> None:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SmallSampleWarning)
            ba = BenfordAnalysis(_spread(100.0, 500, 1))
        with pytest.raises(ValueError, match="at least 2 intervals"):
            ba.digital_development()

    def test_exactly_two_intervals_allowed(self) -> None:
        r = BenfordAnalysis(
            np.concatenate([_spread(10.0, 600, 1), _spread(100.0, 600, 2)])
        ).digital_development()
        assert r.es.size == 2
        # Two points: the line passes through both.
        assert r.es_left == pytest.approx(r.es[0])
        assert r.es_right == pytest.approx(r.es[1])

    def test_empty_interior_interval_warns_and_keeps_slot(self) -> None:
        data = np.concatenate([_spread(10.0, 600, 1), _spread(1000.0, 600, 2)])
        ba = BenfordAnalysis(data)
        with pytest.warns(UserWarning, match=r"empty interior interval.*\[10\^2, 10\^3\)"):
            r = ba.digital_development()
        np.testing.assert_array_equal(r.interval_lows, [10.0, 1000.0])
        assert r.es.size == 2
        # Indices 1 and 3 with L = 3: the line through both points, read at 1 and 3.
        assert r.es_left == pytest.approx(r.es[0])
        assert r.es_right == pytest.approx(r.es[1])
        assert "L=3" in str(r)

    def test_invalid_order_raises(self) -> None:
        ba = BenfordAnalysis(_benford_data())
        with pytest.raises(ValueError, match="order must be 1 or 2"):
            ba.digital_development(order=3)  # type: ignore[arg-type]

    def test_skew_definitions(self) -> None:
        r1 = BenfordAnalysis(_benford_data(20_000)).digital_development(order=1)
        r2 = BenfordAnalysis(_benford_data(20_000)).digital_development(order=2)
        assert r1.order == 1
        assert r2.order == 2
        # Hand computation for the first included interval, order 1.
        data = BenfordAnalysis(_benford_data(20_000)).clean_data
        first = data[(data >= 10.0) & (data < 100.0)]
        d1 = np.floor(first / 10.0).astype(int)
        obs = np.bincount(d1, minlength=10)[1:10] / first.size
        pe = first_digit_distribution()
        es = 100.0 * (obs[:2].sum() - pe[:2].sum())
        rel = (obs - pe) / pe
        spd = rel[:2].sum() - rel[2:].sum()
        assert r1.es[0] == pytest.approx(es)
        assert r1.spd[0] == pytest.approx(spd)

    def test_flags_follow_cutoffs(self) -> None:
        from pybenford.constants import DDP_CUTOFFS

        # Benford-like data: every interval conforms, no development pattern.
        r = BenfordAnalysis(_benford_data(20_000)).digital_development()
        cut = DDP_CUTOFFS[1]
        assert r.endpoints_pass_es == (
            r.es_left < cut["es_left"][0] and r.es_right > cut["es_right"][0]
        )
        assert r.spread_pass_es == (r.es_abs_sum > cut["es_abs_sum"][0])
        assert r.spread_pass_spd == (r.spd_abs_sum > cut["spd_abs_sum"][0])
        assert not r.endpoints_pass_es
        assert not r.spread_pass_es
