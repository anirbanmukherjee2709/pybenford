"""Top-level re-exports of the 0.3.0 result types (0.3.1)."""

from __future__ import annotations

import pytest

import pybenford
from pybenford import core

RESULT_NAMES = ("DrillDownResult", "MagnitudeResult", "DevelopmentResult")


@pytest.mark.parametrize("name", RESULT_NAMES)
def test_result_type_is_reexported(name: str) -> None:
    assert getattr(pybenford, name) is getattr(core, name)
    assert name in pybenford.__all__


def test_star_import_binds_result_types() -> None:
    namespace: dict[str, object] = {}
    exec("from pybenford import *", namespace)
    for name in RESULT_NAMES:
        assert namespace[name] is getattr(core, name)


def test_methods_return_top_level_types() -> None:
    ba = pybenford.BenfordAnalysis([float(v) for v in range(10, 100_000, 3)])
    assert isinstance(ba.drill_down("first_digit", 1), pybenford.DrillDownResult)
    assert isinstance(ba.magnitude(), pybenford.MagnitudeResult)
    assert isinstance(ba.digital_development(order=1), pybenford.DevelopmentResult)
