"""Python reference implementation for the Lab 06 FET bias analyzer."""

from .presets import PARAM_META, PRESETS
from .solver import solve_circuit

__all__ = ["PRESETS", "PARAM_META", "solve_circuit"]
