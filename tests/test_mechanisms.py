import unittest
import numpy as np
from landscape import plants
from landscape.mechanisms import experiment


class RootTests(unittest.TestCase):
    def test_isolate_moisture_gate(self):
        p = plants.establish((1, 1))
        p[0] = 0
        args = (p, np.zeros((1, 1)), np.full((1, 1), 6.), 0., plants.cover(p))
        result = plants.advance(*args)[0]
        np.testing.assert_allclose(result[0, :, 0, 0], [0, .6])
        equal = np.full_like(plants.ROOTS, .60)
        result = plants.advance(*args, regrowth_roots=equal)[0]
        np.testing.assert_allclose(result[0, :, 0, 0], [.6, .6])

    def test_isolate_uptake(self):
        p = plants.establish((1, 1))
        args = (p, np.zeros((1, 1)), np.full((1, 1), 6.), 3., plants.cover(p))
        default = plants.advance(*args)[0]
        self.assertGreater(default[0, 1].item(), default[0, 0].item())
        equal = np.full_like(plants.ROOTS, .60)
        result = plants.advance(*args, uptake_roots=equal)[0]
        np.testing.assert_array_equal(result[:, 0], result[:, 1])

    def test_soil_accounting(self):
        rows = experiment((0, 'baseline'), years=1)
        self.assertEqual(len(rows), 6)
        self.assertEqual(sum(r['cells'] for r in rows), 288)
        for r in rows:
            self.assertAlmostEqual(r['reserves'], 35 + r['banked'] -
                                   r['regrowth'] - r['maintenance'])
            self.assertLessEqual(r['exhausted'], r['cells'])
            if r['exhausted']:
                self.assertTrue(1 <= r['median_day'] <= 365)
