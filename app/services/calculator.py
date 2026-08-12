from app.core.exceptions import ValidationError


def _positive(number: float, name: str) -> float:
    """Validate that a number is positive."""

    if number <= 0:
        raise ValidationError(
            f"{name} must be greater than zero."
        )

    return number


def calculate_voltage(
    current: float,
    resistance: float,
) -> float:
    """Calculate voltage using Ohm's law."""

    current = _positive(current, "Current")
    resistance = _positive(resistance, "Resistance")

    return current * resistance


def calculate_current(
    voltage: float,
    resistance: float,
) -> float:
    """Calculate current using Ohm's law."""

    voltage = _positive(voltage, "Voltage")
    resistance = _positive(resistance, "Resistance")

    return voltage / resistance


def calculate_resistance(
    voltage: float,
    current: float,
) -> float:
    """Calculate resistance using Ohm's law."""

    voltage = _positive(voltage, "Voltage")
    current = _positive(current, "Current")

    return voltage / current