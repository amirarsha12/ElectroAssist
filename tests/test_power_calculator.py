import pytest

from app.core.exceptions import ValidationError
from app.services.power_calculator import (
    calculate_power_from_current_resistance,
    calculate_power_from_voltage_current,
    calculate_power_from_voltage_resistance,
)


def test_power_from_voltage_current() -> None:
    """Test P = V × I."""

    result = calculate_power_from_voltage_current(
        voltage=12,
        current=0.2,
    )

    assert result.power == pytest.approx(2.4)


def test_power_from_voltage_resistance() -> None:
    """Test P = V² / R."""

    result = calculate_power_from_voltage_resistance(
        voltage=12,
        resistance=100,
    )

    assert result.power == pytest.approx(1.44)


def test_power_from_current_resistance() -> None:
    """Test P = I² × R."""

    result = calculate_power_from_current_resistance(
        current=0.2,
        resistance=100,
    )

    assert result.power == pytest.approx(4.0)


def test_zero_voltage_is_invalid() -> None:
    """Zero voltage should raise a validation error."""

    with pytest.raises(ValidationError):
        calculate_power_from_voltage_current(
            voltage=0,
            current=1,
        )
    

def test_negative_resistance_is_invalid() -> None:
    """Negative resistance should raise a validation error."""

    with pytest.raises(ValidationError):
        calculate_power_from_voltage_resistance(
            voltage=12,
            resistance=-10,
        )