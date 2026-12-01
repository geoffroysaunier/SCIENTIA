from dataclasses import dataclass

from scientia.core.permissions import Permissions, check_permission

LENGTH_FACTORS = {
    "mm": 0.001,
    "cm": 0.01,
    "m": 1.0,
    "km": 1000.0,
}


@dataclass(frozen=True)
class ConversionResult:
    value: float
    unit: str
    input_value: float
    input_unit: str


def convert_length(
    value: float,
    input_unit: str,
    output_unit: str,
    permissions: Permissions | None = None,
) -> ConversionResult:
    check_permission(permissions or Permissions(), "compute:execute")

    if input_unit not in LENGTH_FACTORS:
        raise ValueError(f"Unité d'entrée non prise en charge : {input_unit}")

    if output_unit not in LENGTH_FACTORS:
        raise ValueError(f"Unité de sortie non prise en charge : {output_unit}")

    meters = value * LENGTH_FACTORS[input_unit]
    result = meters / LENGTH_FACTORS[output_unit]

    return ConversionResult(
        value=result,
        unit=output_unit,
        input_value=value,
        input_unit=input_unit,
    )
