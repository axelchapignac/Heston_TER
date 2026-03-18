"""Diagnostics helpers for numerical routines."""


def check_positive(name: str, value: float) -> None:
    """Raise a ValueError when a numeric value is not strictly positive."""
    if value <= 0.0:
        raise ValueError(f"{name} must be strictly positive, got {value}.")
