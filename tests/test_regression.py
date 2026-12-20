"""Census regression suite: locked outputs on real county-population data.

Expectations were computed at commit ``111b927`` and lock the end-to-end
behavior of ``BenfordAnalysis`` on the bundled Census county estimates
(``examples/data/co-est2025-alldata.csv``). Never adjust an expectation
to make a test pass — a mismatch is a behavior change to investigate.
"""

from __future__ import annotations

import csv
import warnings
from pathlib import Path

import pytest

from pybenford import BenfordAnalysis, SmallSampleWarning

CSV_PATH = Path(__file__).parent.parent / "examples" / "data" / "co-est2025-alldata.csv"

pytestmark = pytest.mark.skipif(
    not CSV_PATH.exists(),
    reason="census example data not present (e.g. sdist without examples)",
)


def _load_county_populations() -> list[float]:
    """County-level (SUMLEV 050) 2025 population estimates.

    The file also contains 51 state aggregates, which the SUMLEV filter
    excludes.
    """
    with open(CSV_PATH, encoding="latin-1", newline="") as f:
        return [
            float(row["POPESTIMATE2025"])
            for row in csv.DictReader(f)
            if row["SUMLEV"].strip() == "050"
        ]


class TestCensusRegression:
    def test_record_count_after_filter(self) -> None:
        assert len(_load_county_populations()) == 3144

    def test_locked_analysis_outputs_warning_free(self) -> None:
        data = _load_county_populations()
        # n=3144 >= 1000: no SmallSampleWarning may fire on any call
        with warnings.catch_warnings():
            warnings.simplefilter("error", SmallSampleWarning)
            ba = BenfordAnalysis(data)
            fd = ba.first_digit()
            ft = ba.first_two_digits()
            so = ba.second_order()
            df = ba.distortion_factor()

        assert ba.n == 3144

        assert fd.mad == pytest.approx(0.003586242795, rel=1e-9)
        assert fd.mad_conformity == "close_conformity"
        assert fd.chi_square == pytest.approx(5.6231120182, rel=1e-9)

        assert ft.mad == pytest.approx(0.001613208349, rel=1e-9)
        assert ft.mad_conformity == "acceptable_conformity"

        assert so.mad == pytest.approx(0.005399086450, rel=1e-9)
        assert so.n == 3091

        assert df.distortion_factor == pytest.approx(-0.001881979793, rel=1e-9)
        assert df.z_statistic == pytest.approx(-0.1653344519, rel=1e-9)

    def test_locked_ssd_bands(self) -> None:
        """Kossovsky SSD (percent scale) and p. 132 bands; recorded for 0.3.0."""
        ba = BenfordAnalysis(_load_county_populations())
        expected = {
            "first_digit": (1.978563417229, "ideal", 2.654410416321),
            "second_digit": (4.046169171398, "acceptable", 2.858764409916),
            "first_two_digits": (3.528366732982, "acceptable", 3.126686280795),
            "last_two_digits": (3.254148618638, "ideal", 3.148854961832),
        }
        for method, (ssd, band, floor) in expected.items():
            r = getattr(ba, method)()
            assert r.ssd == pytest.approx(ssd, rel=1e-9), method
            assert r.ssd_band == band, method
            assert r.ssd_null_mean == pytest.approx(floor, rel=1e-9), method

    def test_locked_mad_null_mean(self) -> None:
        """Exact expected MAD by chance at n = 3,144; recorded for 0.3.2."""
        ba = BenfordAnalysis(_load_county_populations())
        assert ba.first_digit().mad_null_mean == pytest.approx(0.004188543632, rel=1e-9)
        assert ba.first_two_digits().mad_null_mean == pytest.approx(0.001415183702, rel=1e-9)
        assert ba.first_three_digits().mad_null_mean == pytest.approx(0.000451436450, rel=1e-9)

    def test_locked_magnitude(self) -> None:
        """Kossovsky OOM and OMV on the census data; recorded for 0.3.0."""
        m = BenfordAnalysis(_load_county_populations()).magnitude()
        assert m.n == 3144
        assert m.minimum == 52.0
        assert m.maximum == 9_694_934.0
        assert m.p10 == pytest.approx(4810.8, rel=1e-9)
        assert m.p90 == pytest.approx(227_641.8, rel=1e-9)
        assert m.oom == pytest.approx(5.270541513253, rel=1e-9)
        assert m.omv == pytest.approx(1.675034708687, rel=1e-9)

    def test_locked_digital_development(self) -> None:
        """Kossovsky Digital Development Pattern; recorded for 0.3.0."""
        ba = BenfordAnalysis(_load_county_populations())

        d1 = ba.digital_development(order=1)
        assert d1.counts.tolist() == [2, 34, 701, 1786, 571, 50]
        assert d1.included.tolist() == [False, True, True, True, True, True]
        assert d1.es_left == pytest.approx(-44.180877152238, rel=1e-9)
        assert d1.es_right == pytest.approx(41.519621465831, rel=1e-9)
        assert d1.spd_left == pytest.approx(-9.578556206203, rel=1e-9)
        assert d1.spd_right == pytest.approx(7.837824362181, rel=1e-9)
        assert d1.es_abs_sum == pytest.approx(135.231697319829, rel=1e-9)
        assert d1.spd_abs_sum == pytest.approx(27.905829149336, rel=1e-9)
        assert d1.endpoints_pass_es and d1.endpoints_pass_spd
        assert d1.spread_pass_es and d1.spread_pass_spd

        d2 = ba.digital_development(order=2)
        assert d2.included.tolist() == [False, True, True, True, True, True]
        assert d2.es_left == pytest.approx(-9.778273346506, rel=1e-9)
        assert d2.es_right == pytest.approx(9.249342737714, rel=1e-9)
        assert d2.spd_left == pytest.approx(-1.944234668818, rel=1e-9)
        assert d2.spd_right == pytest.approx(1.859428212915, rel=1e-9)
        assert d2.es_abs_sum == pytest.approx(29.747300439076, rel=1e-9)
        assert d2.spd_abs_sum == pytest.approx(5.921763980216, rel=1e-9)
        assert d2.endpoints_pass_es and d2.endpoints_pass_spd
        assert d2.spread_pass_es and d2.spread_pass_spd
