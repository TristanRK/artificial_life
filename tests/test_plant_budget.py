import unittest
import numpy as np
from landscape.plants import advance, cover, establish, Strategy


class PlantBudgetTests(unittest.TestCase):
    def setUp(self):
        self.p = establish((2,2))
        self.p[0] = 10
        self.mask = np.zeros((2,2,2),bool)
        self.mask[0,0,0] = True

    def step(self, water=10., **kwargs):
        layer = np.full((2,2),water)
        return advance(self.p,layer,layer,3.,cover(self.p),**kwargs)[0]

    def test_default_equivalence_and_locality(self):
        original = self.step()
        np.testing.assert_array_equal(original,self.step(strategy=Strategy(self.mask)))
        changed = self.step(strategy=Strategy(self.mask,storage=.4))
        np.testing.assert_array_equal(original[:,~self.mask],changed[:,~self.mask])
        self.assertGreater(changed[1,0,0,0],original[1,0,0,0])
        np.testing.assert_allclose(original.sum(axis=0),changed.sum(axis=0))

    def test_dry_budget(self):
        values = []
        p = self.step(0.,strategy=Strategy(self.mask,upkeep=.006),
                      budget=lambda *flux:values.extend(flux))
        growth,stored,regrowth,maintenance,discarded,loss = values
        self.assertEqual((growth+stored+regrowth+discarded).sum(),0)
        self.assertAlmostEqual(maintenance[0,0,0],.03)
        self.assertAlmostEqual(maintenance[1,0,0],.06)
        np.testing.assert_allclose(self.p[1]-p[1],maintenance)
        np.testing.assert_allclose(p[3],loss)

    def test_regrowth_gate(self):
        values = []
        self.step(strategy=Strategy(self.mask,moisture=15),
                  budget=lambda *flux:values.extend(flux))
        self.assertEqual(values[2][0,0,0],0)
        self.assertGreater(values[2][1,0,0],0)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            Strategy(self.mask,storage=.97)
        with self.assertRaises(ValueError):
            self.step(strategy=Strategy(self.mask[0]))
