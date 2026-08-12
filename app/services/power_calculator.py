from dataclasses import dataclass

from app.core.exceptions import ValidationError


@dataclass(frozen=True)
class PowerResult:
    """Store the calculated electrical power."""

    power: float
    voltage: float | None = None
    current: float | None = None
    resistance: float | None = None


def _validate_positive(value: float, name: str) -> None:
    """Validate that a value is a positive number."""

    if value <= 0:
        raise ValidationError(
            f"{name} must be greater than zero."
        )


def calculate_power_from_voltage_current(
    voltage: float,
    current: float,
) -> PowerResult:
    """Calculate power using P = V × I."""

    _validate_positive(voltage, "Voltage")
    _validate_positive(current, "Current")

    power = voltage * current

    return PowerResult(
        power=power,
        voltage=voltage,
        current=current,
    )


def calculate_power_from_voltage_resistance(
    voltage: float,
    resistance: float,
) -> PowerResult:
    """Calculate power using P = V² / R."""

    _validate_positive(voltage, "Voltage")
    _validate_positive(resistance, "Resistance")

    power = (voltage ** 2) / resistance

    return PowerResult(
        power=power,
        voltage=voltage,
        resistance=resistance,
    )


def calculate_power_from_current_resistance(
    current: float,
    resistance: float,
) -> PowerResult:
    """Calculate power using P = I² × R."""

    _validate_positive(current, "Current")
    _validate_positive(resistance, "Resistance")

    power = (current ** 2) * resistance

    return PowerResult(
        power=power,
        current=current,
        resistance=resistance,
    )


def format_power(value: float) -> str:
    """Format power using W, kW, or mW."""

    if value >= 1000:
        return f"{value / 1000:.4g} kW"

    if value < 1:
        return f"{value * 1000:.4g} mW"

    return f"{value:.4g} W"