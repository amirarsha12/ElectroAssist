import pytest

from app.core.exceptions import ValidationError
from app.services.calculator import (
    calculate_current,
    calculate_resistance,
    calculate_voltage,
)


def test_calculate_voltage() -> None:
    assert calculate_voltage(2, 10) == 20


def test_calculate_current() -> None:
    assert calculate_current(20, 10) == 2


def test_calculate_resistance() -> None:
    assert calculate_resistance(20, 2) == 10


@pytest.mark.parametrize(
    ("function", "values"),
    [
        (
            calculate_voltage,
            (0, 10),
        ),
        (
            calculate_current,
            (20, 0),
        ),
        (
            calculate_resistance,
            (20, 0),
        ),
    ],
)
def test_rejects_invalid_values(
    function,
    values,
) -> None:

    with pytest.raises(
        ValidationError
    ):
        function(*values)