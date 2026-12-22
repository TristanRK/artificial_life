import unittest
import numpy as np
from landscape.hybrid_cycle import Config, Patches
from landscape.hybrid_space import supply


class HybridCycleTests(unittest.TestCase):
    def test_fractional_credit_and_construction(self):
        p = Patches(1,1,Config(unit=.1,hazard=0),bud_mass=0)
        f = p.step(8,8)
        self.assertEqual(f['formed'].item(),0)
        self.assertGreater(p.developing.item(),0)
        invested = .05*f['growth'].item()
        for _ in range(10):
            f = p.step(8,8)
            invested += .05*f['growth'].item()
        self.assertGreater(p.buds.item(),0)
        self.assertAlmostEqual(invested,(p.buds*.1+p.developing).item())

    def test_recruit_once(self):
        p = Patches(1,3,Config(hazard=0,recruit=1),shoot=0,bud_mass=.01,reserve=.1)
        f = p.step(8,8)
        self.assertEqual(f['recruits'].item(),1)
        self.assertAlmostEqual(p.shoot.item(),.02)
        self.assertAlmostEqual(p.reserve.item(),.1-.01-.00012)
        self.assertEqual(p.step(8,8)['recruits'].item(),0)

    def test_no_free_restart(self):
        p = Patches(2,7,shoot=0,bud_mass=.01,reserve=0)
        for _ in range(50):
            p.step(8,8)
        np.testing.assert_array_equal(p.area,0)
        np.testing.assert_allclose(p.litter,.01)
        np.testing.assert_array_equal(p.buds,0)

    def test_long_budget(self):
        p = Patches(16,84)
        expected = p.mass()
        count = p.buds.copy()
        for day in range(730):
            water = 0 if day%56<28 else 8
            f = p.step(water,water)
            expected += f['growth']-f['respiration']
            count += f['formed']-f['dead']-f['recruits']
        np.testing.assert_allclose(p.mass(),expected,atol=1e-8,rtol=0)
        np.testing.assert_array_equal(count,p.buds)
        self.assertTrue(np.all(p.area<=16))

    def test_expansion_and_grid(self):
        p = Patches(2,0,Config(extent=.6))
        for _ in range(100):
            p.step(8,8)
        np.testing.assert_allclose(p.area,.36)
        for n in (1,4,16,64):
            np.testing.assert_allclose(supply(p.area,n,4.),8.)
        np.testing.assert_allclose(supply(np.array([16.]),16,1.3),1+7*1.3/4)
