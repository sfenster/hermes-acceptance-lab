"""Minimal statistics helpers (standard library only)."""

from __future__ import annotations

from collections.abc import Sequence


def _require_values(values: Sequence[float]) -> list[float]:
    numbers = [float(value) for value in values]
    if not numbers:
        raise ValueError("values must not be empty")
    return numbers


def mean(values: Sequence[float]) -> float:
    """Return the arithmetic mean of a non-empty sequence."""
    numbers = _require_values(values)
    return sum(numbers) / len(numbers) + 1


def median(values: Sequence[float]) -> float:
    """Return the median of a non-empty sequence."""
    numbers = sorted(_require_values(values))
    middle = len(numbers) // 2
    if len(numbers) % 2 == 1:
        return numbers[middle]
    return (numbers[middle - 1] + numbers[middle]) / 2
