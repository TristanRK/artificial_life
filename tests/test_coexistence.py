import unittest
from unittest.mock import patch
import numpy as np
from landscape.coexistence import census, run
from landscape.hydrology import Catchment
from landscape import plants


class CoexistenceTests(unittest.TestCase):
    def test_dormancy_counts_and_litter_does_not(self):
        w = Catchment(n=4)
        w.plants = plants.establish(w.soil.shape)
        w.plants[:2] = 0
        w.plants[3] = 10
        w.plants[2, 0, 0] = 0
        row = census(w, 'test', [0, 0])
        self.assertEqual(row['shared_cells'], 12)
        self.assertEqual(row['deep_cells'], 16)
        self.assertEqual(row['shallow_mass'], 3.75)

    def test_root_symmetry(self):
        def simulate(roots):
            w = Catchment(n=4)
            w.configure(dict(weather='seasonal'))
            w.plants = plants.establish(w.soil.shape)
            with patch.object(plants, 'ROOTS', roots):
                run(w, 'test', 1)
            return w.plants

        default = simulate(plants.ROOTS)
        swapped = simulate(plants.ROOTS[::-1])
        equal = simulate(np.full_like(plants.ROOTS, .6))
        np.testing.assert_array_equal(default, swapped[:, ::-1])
        np.testing.assert_array_equal(equal[:, 0], equal[:, 1])
