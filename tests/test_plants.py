from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import numpy as np

from lab import hydro
from landscape.hydrology import Catchment
from landscape.plants import allocate, establish


def planted():
    w = Catchment('flat', n=8, soil=1)
    w.plants = establish(w.soil.shape)
    return w


class BiologyTests(unittest.TestCase):
    def test_competition(self):
        requests = np.array([[1., 1., 0.], [3., 1., 0.]])
        store = np.array([2., 4., 1.])
        used, shares = allocate(store, requests)
        np.testing.assert_array_equal(shares, [[.5, 1, 0], [1.5, 1, 0]])
        np.testing.assert_array_equal(used, shares.sum(axis=0))
        np.testing.assert_array_equal(allocate(store, requests[::-1])[1], shares[::-1])

    def test_feedback_and_depth(self):
        bare, live = planted(), planted()
        bare.plants.fill(0)
        for w in (bare, live):
            w.step(30)
            self.assertAlmostEqual(w.residual(), 0)
        self.assertGreater(live.entry.mean(), bare.entry.mean())
        self.assertLess(live.ledger['evaporation'], bare.ledger['evaporation'])
        self.assertEqual(bare.ledger['uptake'], 0)
        w = planted()
        w.upper.fill(0)
        w.step()
        self.assertGreater(w.plants[0, 1].mean(), w.plants[0, 0].mean())

    def test_depletion_and_rewetting(self):
        w = planted()
        w.plants[0].fill(0)
        w.plants[1, 0].fill(0)
        w.step()
        self.assertEqual(w.plants[:3, 0].sum(), 0)
        self.assertEqual(w.plants[3, 0].mean(), 5)
        self.assertAlmostEqual(w.plants[0, 1].mean(), .6)
        self.assertAlmostEqual(w.plants[1, 1].mean(), 35-.6-.06)
        for _ in range(10):
            w.step(10)
        self.assertEqual(w.plants[:3, 0].sum(), 0)

    def test_seasonal_budgets(self):
        w = planted()
        w.configure({'weather': 'seasonal'})
        initial = w.plants.sum()/w.soil.size
        for _ in range(365):
            w.step()
        dry = w.history[-1]['shoots']
        self.assertLess(dry, 5)
        self.assertGreater(w.plants[2].sum(), 0)
        for _ in range(90):
            w.step()
        self.assertGreater(w.history[-1]['shoots'], dry)
        self.assertAlmostEqual(w.residual(), 0)
        self.assertAlmostEqual(w.plants.sum()/w.soil.size,
                               initial + sum(r['growth']-r['respiration'] for r in w.history))

    def test_replay(self):
        lab = hydro.HydroLab()
        lab.handle(dict(op='plant'))
        lab.handle(dict(op='branch'))
        with TemporaryDirectory() as d, patch.object(hydro, 'SAVES', Path(d)):
            name = lab.save()
            lab.handle(dict(op='step', days=10, pulse=40))
            expected = lab.world.plants.copy()
            lab.load(name)
            lab.handle(dict(op='step', days=10, pulse=40))
            np.testing.assert_array_equal(expected, lab.world.plants)
            self.assertFalse(np.array_equal(expected, lab.control.plants))
