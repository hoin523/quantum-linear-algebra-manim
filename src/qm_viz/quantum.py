"""Small linear algebra helpers used by the quantum visualization scenes."""

from __future__ import annotations

import math
from typing import Sequence, Tuple


State = Tuple[complex, ...]
Matrix = Sequence[Sequence[complex]]

_INV_SQRT_2 = 1 / math.sqrt(2)

H_GATE: Matrix = (
    (_INV_SQRT_2, _INV_SQRT_2),
    (_INV_SQRT_2, -_INV_SQRT_2),
)
X_GATE: Matrix = (
    (0, 1),
    (1, 0),
)
Z_GATE: Matrix = (
    (1, 0),
    (0, -1),
)


def normalize(amplitudes: Sequence[complex]) -> State:
    """Return a unit-length quantum state from raw amplitudes."""
    state = tuple(complex(amplitude) for amplitude in amplitudes)
    norm_squared = sum(abs(amplitude) ** 2 for amplitude in state)
    if norm_squared == 0:
        raise ValueError("Cannot normalize the zero vector.")

    norm = math.sqrt(norm_squared)
    return tuple(amplitude / norm for amplitude in state)


def measurement_probabilities(amplitudes: Sequence[complex]) -> Tuple[float, ...]:
    """Return computational-basis measurement probabilities."""
    state = normalize(amplitudes)
    return tuple(abs(amplitude) ** 2 for amplitude in state)


def apply_gate(gate: Matrix, amplitudes: Sequence[complex]) -> State:
    """Apply a linear gate matrix to a state vector."""
    state = tuple(complex(amplitude) for amplitude in amplitudes)
    if not gate:
        raise ValueError("Gate must contain at least one row.")

    width = len(gate[0])
    if width != len(state):
        raise ValueError("Gate width must match state dimension.")
    if any(len(row) != width for row in gate):
        raise ValueError("Gate rows must all have the same width.")

    return tuple(
        sum(complex(value) * state[column] for column, value in enumerate(row))
        for row in gate
    )


def probability_label(probability: float) -> str:
    """Format a probability as a compact percentage label."""
    return f"{probability * 100:.0f}%"
