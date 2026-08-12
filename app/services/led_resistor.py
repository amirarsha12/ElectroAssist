from dataclasses import dataclass

from app.core.exceptions import ValidationError


@dataclass(frozen=True)
class LEDResistorResult:
    """Store the result of an LED resistor calculation."""

    resistance: float
    power: float
    voltage_drop: float


def calculate_led_resistor(
    supply_voltage: float,
    led_voltage: float,
    led_current_ma: float,
) -> LEDResistorResult:
    """Calculate the required resistor for an LED."""

    if supply_voltage <= 0:
        raise ValidationError(
            "Supply voltage must be greater than zero."
        )

    if led_voltage <= 0:
        raise ValidationError(
            "LED forward voltage must be greater than zero."
        )

    if led_current_ma <= 0:
        raise ValidationError(
            "LED current must be greater than zero."
        )

    if supply_voltage <= led_voltage:
        raise ValidationError(
            "Supply voltage must be higher than "
            "LED forward voltage."
        )

    current_a = led_current_ma / 1000

    voltage_drop = supply_voltage - led_voltage

    resistance = voltage_drop / current_a

    power = voltage_drop * current_a

    return LEDResistorResult(
        resistance=resistance,
        power=power,
        voltage_drop=voltage_drop,
    )


def format_resistance(value: float) -> str:
    """Format resistance using Ω, kΩ, or MΩ."""

    if value >= 1_000_000:
        return f"{value / 1_000_000:.4g} MΩ"

    if value >= 1_000:
        return f"{value / 1_000:.4g} kΩ"

    return f"{value:.4g} Ω"


def format_power(value: float) -> str:
    """Format power using W or mW."""

    if value < 1:
        return f"{value * 1000:.4g} mW"

    return f"{value:.4g} W"