import unittest
from dataclasses import replace
from landscape.competition import FAST
from landscape.hybrid_cycle import Patches
from landscape.bud_resolution import SIZES
from landscape.rarity import run


class BudResolutionTests(unittest.TestCase):
    def patch(self, mass, reserve, maintain=True, size=.01):
        cfg = replace(FAST, unit=size, activation=size, hazard=0, recruit=0,
                      maintain_developing=maintain)
        return Patches(1, 17, cfg, shoot=0, reserve=reserve, bud_mass=mass)

    def test_upkeep_independent_of_partition(self):
        for size in SIZES:
            p = self.patch(.037, 1, size=size)
            f = p.step(0., 0.)
            self.assertAlmostEqual(f['respiration'][0], .037*FAST.rules.maintenance)

    def test_default_excludes_incomplete_tissue(self):
        p = self.patch(.015, 1, False)
        f = p.step(0., 0.)
        self.assertAlmostEqual(f['respiration'][0], .01*FAST.rules.maintenance)
        self.assertFalse(FAST.maintain_developing)

    def test_budget_shortfall(self):
        available = .012*FAST.rules.maintenance
        p = self.patch(.015, available)
        f = p.step(0., 0.)
        self.assertAlmostEqual(p.developing[0], .002)
        self.assertEqual(p.buds[0], 1)
        self.assertAlmostEqual(p.litter[0], .003)
        self.assertAlmostEqual(f['respiration'][0], available)
        self.assertAlmostEqual(p.reserve[0], 0)

    def test_incomplete_tissue_cannot_recruit(self):
        p = self.patch(.009, 1)
        p.step(8., 8.)
        self.assertEqual(p.area[0], 0)
        self.assertAlmostEqual(p.litter[0], 1.009)

    def test_extreme_sizes_close_budgets(self):
        for size in (min(SIZES), max(SIZES)):
            result = run(('mosaic',1), cycles=1, burn=1, count=1, unit=size,
                         activation=size, support_density=150, maintain_developing=True)
            self.assertLess(result[-1]['mass_error'], 1e-8)
            self.assertLess(result[-1]['water_error'], 1e-10)
