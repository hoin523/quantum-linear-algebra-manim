import math
import sys
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))


class QuantumMathTests(unittest.TestCase):
    def test_normalize_turns_amplitudes_into_unit_state(self):
        from qm_viz.quantum import normalize

        state = normalize([3, 4])

        self.assertAlmostEqual(abs(state[0]) ** 2 + abs(state[1]) ** 2, 1.0)
        self.assertAlmostEqual(state[0].real, 0.6)
        self.assertAlmostEqual(state[1].real, 0.8)

    def test_measurement_probabilities_are_squared_amplitudes(self):
        from qm_viz.quantum import measurement_probabilities

        probabilities = measurement_probabilities([1 / math.sqrt(2), 1j / math.sqrt(2)])

        self.assertEqual(len(probabilities), 2)
        self.assertAlmostEqual(probabilities[0], 0.5)
        self.assertAlmostEqual(probabilities[1], 0.5)

    def test_hadamard_maps_zero_to_equal_superposition(self):
        from qm_viz.quantum import H_GATE, apply_gate

        state = apply_gate(H_GATE, [1, 0])

        self.assertAlmostEqual(state[0].real, 1 / math.sqrt(2))
        self.assertAlmostEqual(state[1].real, 1 / math.sqrt(2))

    def test_zero_state_cannot_be_normalized(self):
        from qm_viz.quantum import normalize

        with self.assertRaises(ValueError):
            normalize([0, 0])


if __name__ == "__main__":
    unittest.main()
