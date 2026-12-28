"""Tiny synthetic fixture module for the public acceptance lab.

This package exists only to give the lab something deterministic to test.
It contains no project material, no secrets, and no external dependencies.
"""

from .stats import mean, median

__all__ = ["mean", "median"]
