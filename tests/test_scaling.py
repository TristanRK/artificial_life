from dataclasses import replace
import unittest
import numpy as np
from landscape.competition import FAST
from landscape.hybrid_cycle import Patches
from landscape.rarity import run


class ScalingTests(unittest.TestCase):
    def test_invalid_support(self):
        for x in (0, -1, np.inf, np.nan):
            with self.assertRaises(ValueError):
                replace(FAST, support_density=x)

    def test_target_scales_with_canopy_and_size(self):
        cfg = replace(FAST, support_density=150.)
        for density, canopy in [(15, 75), (15, 300), (150, 300)]:
            support = density/max(150, canopy)
            p = Patches(1, 0, cfg, area=1, shoot=density,
                        reserve=50*support-.001, bud_mass=5*support-.001)
            flux = tuple(np.array([v]) for v in (1.,1.,0.,False,canopy))
            p.step(8.,8.,community=flux)
            self.assertAlmostEqual(p.reserve[0], 50*support)
            self.assertAlmostEqual((p.developing+p.buds*cfg.unit)[0], 5*support)

    def test_zero_shoot_retains_viable_buds(self):
        cfg = replace(FAST, support_density=150., hazard=0, recruit=1)
        p = Patches(1, 0, cfg, shoot=0, reserve=.1, bud_mass=.01)
        p.step(0.,0.)
        self.assertEqual(p.buds[0], 1)
        p.step(8.,8.)
        self.assertGreater(p.shoot[0], 0)

    def test_scaled_budget(self):
        rows = run(('mosaic', 0), cycles=1, count=2, burn=1, support_density=150.)
        self.assertLess(rows[-1]['mass_error'], 1e-8)
        self.assertLess(rows[-1]['water_error'], 1e-10)
