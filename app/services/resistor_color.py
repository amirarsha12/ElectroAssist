from dataclasses import dataclass

from app.core.exceptions import ValidationError


@dataclass(frozen=True)
class ResistorResult:
    """Result of a resistor color-code calculation."""

    resistance: float
    tolerance: float

    @property
    def minimum(self) -> float:
        """Return the minimum possible resistance."""
        return self.resistance * (1 - self.tolerance / 100)

    @property
    def maximum(self) -> float:
        """Return the maximum possible resistance."""
        return self.resistance * (1 + self.tolerance / 100)


DIGIT_COLORS: dict[str, int] = {
    "Black": 0,
    "Brown": 1,
    "Red": 2,
    "Orange": 3,
    "Yellow": 4,
    "Green": 5,
    "Blue": 6,
    "Violet": 7,
    "Grey": 8,
    "White": 9,
}

MULTIPLIER_COLORS: dict[str, float] = {
    "Black": 1,
    "Brown": 10,
    "Red": 100,
    "Orange": 1_000,
    "Yellow": 10_000,
    "Green": 100_000,
    "Blue": 1_000_000,
    "Violet": 10_000_000,
    "Grey": 100_000_000,
    "White": 1_000_000_000,
    "Gold": 0.1,
    "Silver": 0.01,
}

TOLERANCE_COLORS: dict[str, float] = {
    "Brown": 1,
    "Red": 2,
    "Green": 0.5,
    "Blue": 0.25,
    "Violet": 0.1,
    "Grey": 0.05,
    "Gold": 5,
    "Silver": 10,
}


def calculate_resistor(
    band1: str,
    band2: str,
    multiplier: str,
    tolerance: str,
) -> ResistorResult:
    """Calculate resistance from a four-band resistor."""

    if band1 not in DIGIT_COLORS:
        raise ValidationError("Invalid first band.")

    if band2 not in DIGIT_COLORS:
        raise ValidationError("Invalid second band.")

    if multiplier not in MULTIPLIER_COLORS:
        raise ValidationError("Invalid multiplier band.")

    if tolerance not in TOLERANCE_COLORS:
        raise ValidationError("Invalid tolerance band.")

    first_digit = DIGIT_COLORS[band1]
    second_digit = DIGIT_COLORS[band2]
    multiplier_value = MULTIPLIER_COLORS[multiplier]
    tolerance_value = TOLERANCE_COLORS[tolerance]

    resistance = (
        (first_digit * 10 + second_digit)
        * multiplier_value
    )

    return ResistorResult(
        resistance=resistance,
        tolerance=tolerance_value,
    )


def format_resistance(value: float) -> str:
    """Format resistance using Ω, kΩ, or MΩ."""

    if value >= 1_000_000:
        return f"{value / 1_000_000:.4g} MΩ"

    if value >= 1_000:
        return f"{value / 1_000:.4g} kΩ"

    return f"{value:.4g} Ω"