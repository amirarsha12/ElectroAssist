import pytest

from app.core.exceptions import ValidationError
from app.services.led_resistor import calculate_led_resistor


def test_led_resistor_calculation() -> None:
    """Test a basic 5V LED calculation."""

    result = calculate_led_resistor(
        supply_voltage=5,
        led_voltage=2,
        led_current_ma=20,
    )

    assert result.resistance == pytest.approx(150)
    assert result.voltage_drop == pytest.approx(3)
    assert result.power == pytest.approx(0.06)


def test_supply_voltage_must_be_higher() -> None:
    """Supply voltage must exceed LED forward voltage."""

    with pytest.raises(ValidationError):
        calculate_led_resistor(
            supply_voltage=2,
            led_voltage=2,
            led_current_ma=20,
        )


def test_negative_current_is_invalid() -> None:
    """Negative LED current should be rejected."""

    with pytest.raises(ValidationError):
        calculate_led_resistor(
            supply_voltage=5,
            led_voltage=2,
            led_current_ma=-20,
        )


def test_zero_voltage_is_invalid() -> None:
    """Zero supply voltage should be rejected."""

    with pytest.raises(ValidationError):
        calculate_led_resistor(
            supply_voltage=0,
            led_voltage=2,
            led_current_ma=20,
        )