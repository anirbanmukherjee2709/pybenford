"""Tests for pybenford.visualization module."""

from __future__ import annotations

import matplotlib as mpl

mpl.use("Agg")

from pathlib import Path
from unittest.mock import patch

import matplotlib.pyplot as plt
import numpy as np
import pytest
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from pybenford.core import BenfordAnalysis
from pybenford.visualization import (
    COLORS,
    plot_digit_test,
    plot_distortion_factor,
    plot_mantissa_arc,
    plot_ordered_mantissas,
    plot_summation,
    plot_z_scores,
)

# ---------------------------------------------------------------------------
# helpers / fixtures
# ---------------------------------------------------------------------------


def _benford_data(n: int = 5000, seed: int = 42) -> np.ndarray:  # type: ignore[type-arg]
    rng = np.random.default_rng(seed)
    mantissas = rng.uniform(0, 1, n)
    return 10.0 ** (mantissas + rng.integers(1, 5, n))


@pytest.fixture()
def ba() -> BenfordAnalysis:
    return BenfordAnalysis(_benford_data())


@pytest.fixture(autouse=True)
def _close_figures() -> None:  # type: ignore[misc]
    yield  # type: ignore[misc]
    plt.close("all")


# ═══════════════════════════════════════════════════════════════════════════
# plot_digit_test
# ═══════════════════════════════════════════════════════════════════════════


class TestPlotDigitTest:
    def test_returns_fig_ax(self, ba: BenfordAnalysis) -> None:
        fig, ax = plot_digit_test(ba.first_digit())
        assert isinstance(fig, Figure)
        assert isinstance(ax, Axes)

    def test_first_two_digits(self, ba: BenfordAnalysis) -> None:
        fig, _ax = plot_digit_test(ba.first_two_digits())
        assert isinstance(fig, Figure)

    def test_custom_title(self, ba: BenfordAnalysis) -> None:
        _fig, ax = plot_digit_test(ba.first_digit(), title="Custom Title")
        assert ax.get_title() == "Custom Title"

    def test_existing_ax(self, ba: BenfordAnalysis) -> None:
        _, host_ax = plt.subplots()
        _fig, ax = plot_digit_test(ba.first_digit(), ax=host_ax)
        assert ax is host_ax

    def test_bounds_label_names_z(self, ba: BenfordAnalysis) -> None:
        _fig, ax = plot_digit_test(ba.first_digit())
        labels = ax.get_legend_handles_labels()[1]
        assert "Z bounds (z=1.96)" in labels
        assert not any("CI" in label for label in labels)
        _fig, ax = plot_digit_test(ba.first_digit(), confidence_z=2.576)
        assert "Z bounds (z=2.576)" in ax.get_legend_handles_labels()[1]

    def test_no_confidence(self, ba: BenfordAnalysis) -> None:
        fig, _ax = plot_digit_test(ba.first_digit(), show_confidence=False)
        assert isinstance(fig, Figure)

    def test_save_to_file(self, ba: BenfordAnalysis, tmp_path: Path) -> None:
        fig, _ = plot_digit_test(ba.first_digit())
        path = tmp_path / "digit.png"
        fig.savefig(path)
        assert path.stat().st_size > 0


# ═══════════════════════════════════════════════════════════════════════════
# plot_summation
# ═══════════════════════════════════════════════════════════════════════════


class TestPlotSummation:
    def test_returns_fig_ax(self, ba: BenfordAnalysis) -> None:
        fig, ax = plot_summation(ba.summation())
        assert isinstance(fig, Figure)
        assert isinstance(ax, Axes)

    def test_custom_title(self, ba: BenfordAnalysis) -> None:
        _fig, ax = plot_summation(ba.summation(), title="My Summation")
        assert ax.get_title() == "My Summation"

    def test_existing_ax(self, ba: BenfordAnalysis) -> None:
        _, host_ax = plt.subplots()
        _fig, ax = plot_summation(ba.summation(), ax=host_ax)
        assert ax is host_ax

    def test_save_to_file(self, ba: BenfordAnalysis, tmp_path: Path) -> None:
        fig, _ = plot_summation(ba.summation())
        path = tmp_path / "summation.png"
        fig.savefig(path)
        assert path.stat().st_size > 0

    @staticmethod
    def _bar_colors(ax: Axes) -> list[str]:
        return [mpl.colors.to_hex(p.get_facecolor()) for p in ax.patches]

    def test_flags_not_highlighted_by_default(self, ba: BenfordAnalysis) -> None:
        result = ba.summation()
        assert result.significant_flags.any()
        _fig, ax = plot_summation(result)
        assert COLORS["significant"].lower() not in self._bar_colors(ax)

    def test_flags_highlighted_on_request(self, ba: BenfordAnalysis) -> None:
        result = ba.summation()
        _fig, ax = plot_summation(result, highlight_significant=True)
        is_red = [c == COLORS["significant"].lower() for c in self._bar_colors(ax)]
        assert is_red == result.significant_flags.tolist()

    def test_info_box_has_no_chi_square(self, ba: BenfordAnalysis) -> None:
        _fig, ax = plot_summation(ba.summation())
        info = ax.texts[0].get_text()
        assert "Grand sum=" in info
        assert "n=" in info
        assert "χ²" not in info

    @pytest.mark.parametrize("figsize", [(14, 6), (6.4, 4.8), (8, 3), (5, 2.5)])
    def test_info_box_clear_of_legend(
        self, ba: BenfordAnalysis, figsize: tuple[float, float]
    ) -> None:
        fig, ax = plot_summation(ba.summation(), figsize=figsize)
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()  # type: ignore[attr-defined]
        legend = ax.get_legend()
        patch = ax.texts[0].get_bbox_patch()
        assert legend is not None and patch is not None
        legend_box = legend.get_window_extent(renderer)
        info_box = patch.get_window_extent(renderer)
        assert not legend_box.overlaps(info_box)


# ═══════════════════════════════════════════════════════════════════════════
# plot_mantissa_arc
# ═══════════════════════════════════════════════════════════════════════════


class TestPlotMantissaArc:
    def test_returns_fig_ax(self, ba: BenfordAnalysis) -> None:
        fig, ax = plot_mantissa_arc(ba.mantissa_arc())
        assert isinstance(fig, Figure)
        assert isinstance(ax, Axes)

    def test_custom_title(self, ba: BenfordAnalysis) -> None:
        _fig, ax = plot_mantissa_arc(ba.mantissa_arc(), title="Arc")
        assert ax.get_title() == "Arc"

    def test_existing_ax(self, ba: BenfordAnalysis) -> None:
        _, host_ax = plt.subplots()
        _fig, ax = plot_mantissa_arc(ba.mantissa_arc(), ax=host_ax)
        assert ax is host_ax

    def test_save_to_file(self, ba: BenfordAnalysis, tmp_path: Path) -> None:
        fig, _ = plot_mantissa_arc(ba.mantissa_arc())
        path = tmp_path / "arc.png"
        fig.savefig(path)
        assert path.stat().st_size > 0

    def test_annotation_names_length_l(self, ba: BenfordAnalysis) -> None:
        _fig, ax = plot_mantissa_arc(ba.mantissa_arc())
        texts = [t.get_text() for t in ax.texts]
        assert any(t.startswith("L=") for t in texts)
        assert not any("L²" in t for t in texts)

    def test_data_keyword_removed(self, ba: BenfordAnalysis) -> None:
        with pytest.raises(TypeError):
            plot_mantissa_arc(ba.mantissa_arc(), data=ba.clean_data)  # type: ignore[call-arg]

    def test_positional_data_removed(self, ba: BenfordAnalysis) -> None:
        with pytest.raises(TypeError):
            plot_mantissa_arc(ba.mantissa_arc(), ba.clean_data)  # type: ignore[misc]


# ═══════════════════════════════════════════════════════════════════════════
# plot_ordered_mantissas
# ═══════════════════════════════════════════════════════════════════════════


class TestPlotOrderedMantissas:
    def test_returns_fig_ax(self, ba: BenfordAnalysis) -> None:
        fig, ax = plot_ordered_mantissas(ba.mantissa_arc())
        assert isinstance(fig, Figure)
        assert isinstance(ax, Axes)

    def test_custom_title(self, ba: BenfordAnalysis) -> None:
        _fig, ax = plot_ordered_mantissas(ba.mantissa_arc(), title="Mantissas")
        assert ax.get_title() == "Mantissas"

    def test_existing_ax(self, ba: BenfordAnalysis) -> None:
        _, host_ax = plt.subplots()
        _fig, ax = plot_ordered_mantissas(ba.mantissa_arc(), ax=host_ax)
        assert ax is host_ax

    def test_save_to_file(self, ba: BenfordAnalysis, tmp_path: Path) -> None:
        fig, _ = plot_ordered_mantissas(ba.mantissa_arc())
        path = tmp_path / "mantissas.png"
        fig.savefig(path)
        assert path.stat().st_size > 0

    def test_raw_array_raises(self, ba: BenfordAnalysis) -> None:
        with pytest.raises(TypeError, match=r"raw arrays were removed in pybenford 0\.3\.0"):
            plot_ordered_mantissas(ba.clean_data)  # type: ignore[arg-type]

    def test_plain_list_raises(self) -> None:
        with pytest.raises(TypeError, match=r"Use BenfordAnalysis\(data\)\.mantissa_arc\(\)"):
            plot_ordered_mantissas([1, 2, 3])  # type: ignore[arg-type]

    def test_old_keyword_removed(self, ba: BenfordAnalysis) -> None:
        with pytest.raises(TypeError):
            plot_ordered_mantissas(result_or_data=ba.mantissa_arc())  # type: ignore[call-arg]

    def test_result_keyword(self, ba: BenfordAnalysis) -> None:
        fig, _ = plot_ordered_mantissas(result=ba.mantissa_arc())
        assert isinstance(fig, Figure)


# ═══════════════════════════════════════════════════════════════════════════
# plot_z_scores
# ═══════════════════════════════════════════════════════════════════════════


class TestPlotZScores:
    def test_returns_fig_ax(self, ba: BenfordAnalysis) -> None:
        fig, ax = plot_z_scores(ba.first_digit())
        assert isinstance(fig, Figure)
        assert isinstance(ax, Axes)

    def test_custom_title(self, ba: BenfordAnalysis) -> None:
        _fig, ax = plot_z_scores(ba.first_digit(), title="Z")
        assert ax.get_title() == "Z"

    def test_existing_ax(self, ba: BenfordAnalysis) -> None:
        _, host_ax = plt.subplots()
        _fig, ax = plot_z_scores(ba.first_digit(), ax=host_ax)
        assert ax is host_ax

    def test_save_to_file(self, ba: BenfordAnalysis, tmp_path: Path) -> None:
        fig, _ = plot_z_scores(ba.first_digit())
        path = tmp_path / "zscores.png"
        fig.savefig(path)
        assert path.stat().st_size > 0


# ═══════════════════════════════════════════════════════════════════════════
# plot_distortion_factor
# ═══════════════════════════════════════════════════════════════════════════


class TestPlotDistortionFactor:
    def test_returns_fig_ax(self, ba: BenfordAnalysis) -> None:
        fig, ax = plot_distortion_factor(ba.distortion_factor())
        assert isinstance(fig, Figure)
        assert isinstance(ax, Axes)

    def test_custom_title(self, ba: BenfordAnalysis) -> None:
        _fig, ax = plot_distortion_factor(ba.distortion_factor(), title="DF")
        assert ax.get_title() == "DF"

    def test_existing_ax(self, ba: BenfordAnalysis) -> None:
        _, host_ax = plt.subplots()
        _fig, ax = plot_distortion_factor(ba.distortion_factor(), ax=host_ax)
        assert ax is host_ax

    def test_save_to_file(self, ba: BenfordAnalysis, tmp_path: Path) -> None:
        fig, _ = plot_distortion_factor(ba.distortion_factor())
        path = tmp_path / "df.png"
        fig.savefig(path)
        assert path.stat().st_size > 0


# ═══════════════════════════════════════════════════════════════════════════
# No plt.show() is called
# ═══════════════════════════════════════════════════════════════════════════


class TestNoShow:
    def test_no_show_called(self, ba: BenfordAnalysis) -> None:
        with patch.object(plt, "show") as mock_show:
            plot_digit_test(ba.first_digit())
            plot_summation(ba.summation())
            plot_mantissa_arc(ba.mantissa_arc())
            plot_ordered_mantissas(ba.mantissa_arc())
            plot_z_scores(ba.first_digit())
            plot_distortion_factor(ba.distortion_factor())
            mock_show.assert_not_called()
