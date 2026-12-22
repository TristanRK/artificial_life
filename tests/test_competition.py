import unittest
import numpy as np
from landscape.competition import allocate, initial, run, N, SHAPE, Roots, STARTS, AREA, FAST, Patches


class CompetitionTests(unittest.TestCase):
    def test_shared_water_and_label_symmetry(self):
        shoot = np.array([np.linspace(0, 200, N), np.linspace(100, 0, N)])
        supply = np.linspace(0, 8, N)
        demand = np.array([3.2, 2.4])
        first, error = allocate(shoot, demand, supply, Roots(SHAPE, .4))
        reverse, _ = allocate(shoot[::-1], demand[::-1], supply, Roots(SHAPE, .4))
        self.assertLess(error, 1e-12)
        for a, b in zip(first, reverse[::-1]):
            np.testing.assert_allclose(a, b)
            self.assertTrue(np.all(a[1] <= a[0]+1e-12))
        self.assertTrue(np.all(sum(x[1]+x[2] for x in first) <= 4+1e-12))

    def test_single_population_matches_original(self):
        p, q = [Patches(N, 42, FAST, area=AREA) for _ in range(2)]
        supply = np.linspace(0, 8, N)
        for _ in range(20):
            fluxes, _ = allocate(np.stack([p.shoot, np.zeros(N)])/AREA,
                                 np.array([3.2, 2.4]), supply, Roots(SHAPE, .4))
            p.step(supply, supply, community=fluxes[0])
            q.step(supply, supply, root_allocator=Roots(SHAPE, .4))
            np.testing.assert_allclose(p.shoot, q.shoot)
            np.testing.assert_allclose(p.mass(), q.mass())

    def test_initial_mass(self):
        for start in STARTS:
            share = initial(start, np.random.default_rng(0))
            np.testing.assert_allclose(share.sum(axis=0), 1)
            if start.startswith('mixed'):
                self.assertAlmostEqual(share.mean(axis=1).min(), .05)

    def test_absence_and_replay(self):
        job = ('mosaic', 'fast_only', 1)
        rows = run(job, 1)
        self.assertEqual(rows, run(job, 1))
        self.assertTrue(all(row['saver_living'] == 0 for row in rows))
        self.assertLess(rows[-1]['mass_error'], 1e-8)
