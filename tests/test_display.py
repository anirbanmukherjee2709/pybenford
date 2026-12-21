"""Tests for __str__ methods on all result dataclasses."""

from __future__ import annotations

import numpy as np

from pybenford.core import SummationResult, TestResult
from pybenford.statistics import DistortionResult, MantissaArcResult
from pybenford.utils import DuplicationResult

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


def _make_test_result(
    *,
    test_name: str = "first_digit",
    n_digits: int = 9,
    flagged: list[int] | None = None,
    chi_significant: bool = False,
    ks_significant: bool = False,
    mad_conformity: str = "close_conformity",
    ssd: float = 1.5,
    ssd_band: str = "ideal",
    ssd_null_mean: float = 9.27,
    mad_null_mean: float = 0.0042,
) -> TestResult:
    digits = np.arange(1, 1 + n_digits, dtype=np.int64)
    counts = np.full(n_digits, 100, dtype=np.int64)
    obs = np.full(n_digits, 1.0 / n_digits, dtype=np.float64)
    exp = np.full(n_digits, 1.0 / n_digits, dtype=np.float64)
    z = np.full(n_digits, 0.5, dtype=np.float64)
    sig = np.zeros(n_digits, dtype=np.bool_)
    if flagged:
        for idx in flagged:
            sig[idx] = True
    return TestResult(
        test_name=test_name,
        digits=digits,
        counts=counts,
        observed=obs,
        expected=exp,
        z_scores=z,
        significant_flags=sig,
        chi_square=5.5,
        chi_square_critical=15.5,
        chi_square_significant=chi_significant,
        ks_statistic=0.01,
        ks_critical=0.02,
        ks_significant=ks_significant,
        mad=0.004,
        mad_conformity=mad_conformity,
        n=n_digits * 100,
        alpha=0.05,
        ssd=ssd,
        ssd_band=ssd_band,
        ssd_null_mean=ssd_null_mean,
        mad_null_mean=mad_null_mean,
    )


# ---------------------------------------------------------------------------
# TestResult.__str__
# ---------------------------------------------------------------------------


class TestTestResultStr:
    def test_full_table_header(self):
        r = _make_test_result()
        s = str(r)
        assert "First Digit Test" in s
        assert "n=900" in s
        assert "alpha=0.05" in s

    def test_full_table_columns(self):
        r = _make_test_result()
        s = str(r)
        assert "Digit" in s
        assert "Count" in s
        assert "Observed" in s
        assert "Expected" in s
        assert "Z-Score" in s

    def test_full_table_mad_conformity(self):
        r = _make_test_result(mad_conformity="close_conformity")
        assert "Close Conformity" in str(r)

        r2 = _make_test_result(mad_conformity="nonconformity")
        assert "Nonconformity" in str(r2)

        r3 = _make_test_result(mad_conformity="not_applicable")
        assert "N/A (no threshold defined)" in str(r3)

    def test_full_table_chi_pass(self):
        r = _make_test_result(chi_significant=False)
        s = str(r)
        assert "Chi-Square:" in s
        assert "Pass" in s

    def test_full_table_chi_fail(self):
        r = _make_test_result(chi_significant=True)
        assert "FAIL" in str(r)

    def test_full_table_ks_pass(self):
        r = _make_test_result(ks_significant=False)
        lines = str(r).split("\n")
        ks_line = next(line for line in lines if "KS:" in line)
        assert "Pass" in ks_line

    def test_full_table_ks_fail(self):
        r = _make_test_result(ks_significant=True)
        lines = str(r).split("\n")
        ks_line = next(line for line in lines if "KS:" in line)
        assert "FAIL" in ks_line

    def test_flagged_digit_star(self):
        r = _make_test_result(flagged=[0, 2])
        s = str(r)
        lines = s.split("\n")
        starred = [line for line in lines if "*" in line]
        assert len(starred) == 2

    def test_many_digits_flagged_only(self):
        r = _make_test_result(test_name="first_two_digits", n_digits=90, flagged=[0, 5, 10])
        s = str(r)
        assert "Flagged Digits (3 of 90):" in s
        assert "First Two Digits Test" in s

    def test_many_digits_no_flags(self):
        r = _make_test_result(test_name="first_two_digits", n_digits=90)
        s = str(r)
        assert "No individual digits flagged at alpha=0.05." in s

    def test_border_width(self):
        r = _make_test_result()
        s = str(r)
        lines = s.split("\n")
        assert lines[0] == "=" * 55
        assert lines[-1] == "=" * 55

    def test_ssd_line_present(self):
        r = _make_test_result(ssd=1.98, ssd_band="ideal", ssd_null_mean=2.65)
        assert " SSD:        1.98 — Ideal" in str(r).split("\n")
        assert "floor" not in str(r)

    def test_expected_by_chance_line(self):
        r = _make_test_result(ssd=1.98, ssd_null_mean=2.65, mad_null_mean=0.004189)
        lines = str(r).split("\n")
        ssd_idx = next(i for i, ln in enumerate(lines) if ln.startswith(" SSD:"))
        assert lines[ssd_idx + 1] == " Expected by chance: MAD 0.0042, SSD 2.65"

    def test_ssd_line_follows_mad_line(self):
        lines = str(_make_test_result()).split("\n")
        mad_idx = next(i for i, ln in enumerate(lines) if ln.startswith(" MAD:"))
        assert lines[mad_idx + 1].startswith(" SSD:")

    def test_ssd_band_labels(self):
        for band, label in [
            ("ideal", "Ideal"),
            ("acceptable", "Acceptable"),
            ("marginal", "Marginal"),
            ("non_benford", "Non-Benford"),
            ("not_applicable", "N/A (no cutoff)"),
        ]:
            assert f" SSD:        1.50 — {label}" in str(_make_test_result(ssd_band=band)).split(
                "\n"
            )

    def test_ssd_line_fits_width(self):
        # Widest label and widest expected values (n = 1 gives an SSD
        # expectation below 10,000 and a MAD expectation below 1).
        for band in ("non_benford", "not_applicable"):
            r = _make_test_result(
                ssd=99999.99, ssd_band=band, ssd_null_mean=9999.99, mad_null_mean=0.9999
            )
            for line in str(r).split("\n"):
                assert len(line) <= 55, line

    def test_ssd_na_label_for_third_digit(self):
        from pybenford.core import BenfordAnalysis

        rng = np.random.default_rng(1)
        r = BenfordAnalysis(10 ** rng.uniform(1, 5, 2000)).third_digit()
        assert "— N/A (no cutoff)" in str(r)
        assert "Expected by chance: MAD" in str(r)


# ---------------------------------------------------------------------------
# SummationResult.__str__
# ---------------------------------------------------------------------------


class TestSummationResultStr:
    def _make(
        self,
        *,
        flagged: list[int] | None = None,
        chi_significant: bool = True,
    ) -> SummationResult:
        n_digits = 90
        digits = np.arange(10, 100, dtype=np.int64)
        sums = np.full(n_digits, 1000.0, dtype=np.float64)
        obs = np.full(n_digits, 1.0 / n_digits, dtype=np.float64)
        exp = np.full(n_digits, 1.0 / n_digits, dtype=np.float64)
        z = np.full(n_digits, 0.5, dtype=np.float64)
        sig = np.zeros(n_digits, dtype=np.bool_)
        if flagged:
            for idx in flagged:
                sig[idx] = True
        return SummationResult(
            test_name="summation",
            digits=digits,
            sums=sums,
            observed=obs,
            expected=exp,
            z_scores=z,
            significant_flags=sig,
            chi_square=200.0 if chi_significant else 90.0,
            chi_square_critical=112.0,
            chi_square_significant=chi_significant,
            grand_sum=90000.0,
            n=3000,
            alpha=0.05,
        )

    def test_header(self):
        r = self._make(flagged=[0])
        s = str(r)
        assert "Summation Test" in s
        assert "n=3,000" in s

    def test_grand_sum(self):
        r = self._make(flagged=[0])
        assert " Grand Sum:      90,000" in str(r).split("\n")

    def test_no_flags_or_chi_square_printed(self):
        for r in (self._make(flagged=[0, 5, 10]), self._make(chi_significant=False)):
            s = str(r)
            assert "Flagged" not in s
            assert "Chi-Square" not in s
            assert "*" not in s

    def test_expected_and_largest_share(self):
        r = self._make()
        obs = r.observed.copy()
        obs[3] = 0.05
        r = SummationResult(**{**r.__dict__, "observed": obs})
        s = str(r)
        assert " Expected share: 1.11% per bin" in s.split("\n")
        assert " Largest share:  5.00% (digits 13)" in s.split("\n")

    def test_largest_share_tie_takes_lowest_bin(self):
        assert " Largest share:  1.11% (digits 10)" in str(self._make()).split("\n")

    def test_trend_note_and_width(self):
        s = str(self._make())
        assert "higher sums for low digits" in s
        assert "plot_summation" in s
        for line in s.split("\n"):
            assert len(line) <= 55, line

    def test_no_ks_or_mad(self):
        r = self._make(flagged=[0])
        s = str(r)
        assert "KS:" not in s
        assert "MAD:" not in s


# ---------------------------------------------------------------------------
# DistortionResult.__str__
# ---------------------------------------------------------------------------


class TestDistortionResultStr:
    def test_understated(self):
        r = DistortionResult(
            distortion_factor=-0.002,
            actual_mean=39.0,
            expected_mean=39.1,
            z_statistic=-0.5,
            p_value=0.6,
            significant=False,
            direction="understated",
            percentage=-0.2,
        )
        s = str(r)
        assert "Distortion Factor Test" in s
        assert "(Understated)" in s
        assert "Significant:         No" in s
        assert "-0.0020" in s

    def test_overstated(self):
        r = DistortionResult(
            distortion_factor=0.01,
            actual_mean=40.0,
            expected_mean=39.0,
            z_statistic=2.5,
            p_value=0.01,
            significant=True,
            direction="overstated",
            percentage=1.0,
        )
        s = str(r)
        assert "(Overstated)" in s
        assert "Significant:         Yes" in s

    def test_no_direction(self):
        r = DistortionResult(
            distortion_factor=0.0,
            actual_mean=39.0,
            expected_mean=39.0,
            z_statistic=0.0,
            p_value=1.0,
            significant=False,
            direction="none",
            percentage=0.0,
        )
        s = str(r)
        assert "(Understated)" not in s
        assert "(Overstated)" not in s


# ---------------------------------------------------------------------------
# MantissaArcResult.__str__
# ---------------------------------------------------------------------------


class TestMantissaArcResultStr:
    def test_output_fields(self):
        import math

        r = MantissaArcResult(
            mean_angle=math.pi,
            mean_x=-0.01,
            mean_y=0.02,
            L2=0.025,
            p_value=0.15,
        )
        s = str(r)
        assert "Mantissa Arc Test" in s
        assert "Gravity Center:" in s
        assert "-0.0100" in s
        assert "0.0200" in s
        assert "L Statistic:" in s
        assert "L2 Statistic" not in s
        assert "0.0250" in s
        assert "rad" in s
        assert "deg" in s
        assert "P-Value:" in s
        assert "0.1500" in s

    def test_angle_conversion(self):
        import math

        r = MantissaArcResult(
            mean_angle=math.pi / 2,
            mean_x=0.0,
            mean_y=0.0,
            L2=0.0,
            p_value=0.5,
        )
        s = str(r)
        assert "90.00 deg" in s


# ---------------------------------------------------------------------------
# DuplicationResult.__str__
# ---------------------------------------------------------------------------


class TestDuplicationResultStr:
    def test_with_duplicates(self):
        r = DuplicationResult(
            values=np.array([1234.0, 567.0], dtype=np.float64),
            counts=np.array([5, 3], dtype=np.int64),
            first_two_digits=np.array([12.0, 56.0], dtype=np.float64),
            total_unique=950,
            total_records=1000,
        )
        s = str(r)
        assert "Number Duplication Test" in s
        assert "Total Records: 1,000" in s
        assert "Unique Values: 950" in s
        assert "Top Duplicated Values:" in s
        assert "1,234" in s
        assert "12" in s

    def test_no_duplicates(self):
        r = DuplicationResult(
            values=np.array([100.0, 200.0], dtype=np.float64),
            counts=np.array([1, 1], dtype=np.int64),
            first_two_digits=np.array([10.0, 20.0], dtype=np.float64),
            total_unique=100,
            total_records=100,
        )
        s = str(r)
        assert "No duplicated values found." in s

    def test_border_width(self):
        r = DuplicationResult(
            values=np.array([100.0], dtype=np.float64),
            counts=np.array([2], dtype=np.int64),
            first_two_digits=np.array([10.0], dtype=np.float64),
            total_unique=99,
            total_records=100,
        )
        lines = str(r).split("\n")
        assert lines[0] == "=" * 55
        assert lines[-1] == "=" * 55


# ---------------------------------------------------------------------------
# MagnitudeResult.__str__
# ---------------------------------------------------------------------------


class TestMagnitudeResultStr:
    @staticmethod
    def _make(**kw: float) -> object:
        from pybenford.core import MagnitudeResult

        base = {
            "oom": 5.27,
            "omv": 1.68,
            "minimum": 52.0,
            "maximum": 9_694_934.0,
            "p10": 4810.8,
            "p90": 227_641.8,
            "n": 3144,
        }
        base.update(kw)
        return MagnitudeResult(**base)  # type: ignore[arg-type]

    def test_fields_and_note(self):
        s = str(self._make())
        assert "OOM = log10(Max) - log10(Min):   5.27" in s
        assert "OMV = log10(P90) - log10(P10):   1.68" in s
        flat = " ".join(line.strip() for line in s.split("\n"))
        assert (
            "Kossovsky (2014): OMV > 3 (p. 34); about 2.2 in simulations (p. 274). "
            "Information only." in flat
        )

    def test_fits_width(self):
        for kw in (
            {},
            {"minimum": 1.234567891e-300, "maximum": 9.999999999e300, "oom": 600.0},
            {"p10": 123_456_789_012.0, "p90": 987_654_321_098.0, "n": 10**12},
        ):
            lines = str(self._make(**kw)).split("\n")
            assert lines[0] == "=" * 55
            assert lines[-1] == "=" * 55
            assert max(len(ln) for ln in lines) <= 55


# ---------------------------------------------------------------------------
# DevelopmentResult.__str__
# ---------------------------------------------------------------------------


class TestDevelopmentResultStr:
    @staticmethod
    def _make(order: int = 1, counts: list[int] | None = None, k0: int = 1) -> object:
        from pybenford.core import DevelopmentResult

        counts = counts or [2, 34, 701, 1786, 571, 50]
        n = len(counts)
        included = np.array([False] + [True] * (n - 1))
        return DevelopmentResult(
            order=order,
            interval_lows=10.0 ** np.arange(k0, k0 + n, dtype=np.float64),
            counts=np.array(counts, dtype=np.int64),
            included=included,
            es=np.full(n - 1, -100.0),
            spd=np.full(n - 1, -20.85),
            es_left=-144.18,
            es_right=141.52,
            spd_left=-19.58,
            spd_right=17.84,
            es_abs_sum=999.99,
            spd_abs_sum=99.99,
            endpoints_pass_es=True,
            endpoints_pass_spd=False,
            spread_pass_es=True,
            spread_pass_spd=False,
        )

    def test_first_order_labels(self):
        s = str(self._make(order=1))
        assert "Digital Development Pattern  (first digit, L=5)" in s
        assert "ES12" in s
        assert "Test I (endpoints):   ES12 Pass   SPD Fail" in s
        assert "Test II (spread):     ES12 Pass   SPD Fail" in s
        assert "dropped" in s
        assert "Author's empirical thresholds (Kossovsky 2014, p. 159)" in s

    def test_second_order_labels(self):
        s = str(self._make(order=2))
        assert "(second digit, L=5)" in s
        assert "Test III (endpoints): ES04 Pass   SPD2 Fail" in s
        assert "Test IV (spread):     ES04 Pass   SPD2 Fail" in s
        assert "p. 161)" in s

    def test_fits_width(self):
        for r in (
            self._make(order=1),
            self._make(order=2),
            self._make(counts=[5, 1_000_000_000, 999_999_999], k0=-10),
        ):
            lines = str(r).split("\n")
            assert lines[0] == "=" * 55
            assert lines[-1] == "=" * 55
            assert max(len(ln) for ln in lines) <= 55, max(lines, key=len)
