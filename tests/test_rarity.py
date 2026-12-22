import unittest
import numpy as np
from landscape.rarity import network, water, run, N, Roots, SHAPE
from landscape.subdivision import run as split
from landscape.hybrid_cycle import Config


class RarityTests(unittest.TestCase):
    def test_disconnected_replicates(self):
        roots, (a,b) = network(3)
        np.testing.assert_array_equal(a//N, b//N)
        supply, request = np.random.default_rng(1).random((2,3,N))
        uptake = roots.share(supply.ravel(), request.ravel())[0]
        expected = [Roots(SHAPE,.4).share(s,r)[0] for s,r in zip(supply,request)]
        np.testing.assert_allclose(uptake.reshape(3,N), expected)

    def test_matching_supply(self):
        for dry in (True, False):
            self.assertEqual(water('uniform', dry).sum(), water('mosaic', dry).sum())

    def test_reciprocal_arrival(self):
        for i, tag in enumerate(('fast', 'saver')):
            rows = run(('seasonal', i), cycles=1, count=1, burn=1)
            self.assertEqual(rows[0][tag], 7.5)
            self.assertGreater(rows[0][('saver','fast')[i]], 150)
            self.assertLess(rows[-1]['mass_error'], 1e-8)

    def test_proportional_growth(self):
        rows = split('shoot_only', cycles=1, repeats=1)
        for row in rows:
            self.assertAlmostEqual(row['start'], row['share'])
        self.assertAlmostEqual(rows[-1]['shoots'], rows[-4]['shoots'])

    def test_invalid_budget(self):
        with self.assertRaises(ValueError):
            Config(storage=.95, bud_fraction=.1)
