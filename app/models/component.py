from dataclasses import dataclass


@dataclass(frozen=True)
class Component:
    """Represent an electronic component."""

    name: str
    category: str
    value: str
    description: str