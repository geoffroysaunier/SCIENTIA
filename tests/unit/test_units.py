import pytest

from scientia.compute.units import convert_length
from scientia.core.permissions import PermissionDenied, create_permissions


def test_convert_length_converts_kilometers_to_meters():
    result = convert_length(
        2.5,
        "km",
        "m",
        permissions=create_permissions("compute:execute"),
    )

    assert result.value == 2500.0
    assert result.unit == "m"
    assert result.input_value == 2.5
    assert result.input_unit == "km"


def test_convert_length_converts_centimeters_to_millimeters():
    result = convert_length(
        3,
        "cm",
        "mm",
        permissions=create_permissions("compute:execute"),
    )

    assert result.value == pytest.approx(30.0)
    assert result.unit == "mm"


def test_convert_length_rejects_unknown_unit():
    with pytest.raises(ValueError):
        convert_length(
            1,
            "miles",
            "m",
            permissions=create_permissions("compute:execute"),
        )


def test_convert_length_requires_permission():
    with pytest.raises(PermissionDenied):
        convert_length(1, "m", "km")
