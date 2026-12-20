import unittest
import numpy as np
from landscape.plants import Rules, establish, advance, cover
from landscape.robustness import Scenario, clustering, simulate


class RobustnessTests(unittest.TestCase):
    def test_substitution(self):
        p = establish((2, 2))
        u = np.zeros((2, 2))
        v = np.full_like(u, 5)
        for fraction in (0., .5, 1.):
            _, evap, top, bottom, _ = advance(
                p, u, v, 3., cover(p), rules=Rules(compensation=fraction))
            np.testing.assert_allclose(bottom, .8*3*cover(p)*(.4 + .6*fraction))
            self.assertEqual((evap+top).sum(), 0)

    def test_scarcity_and_priority(self):
        p = establish((2, 2))
        u = np.full((2, 2), .2)
        for first in (True, False):
            _, e, t, b, _ = advance(p, u, 0*u, 3., cover(p),
                                    rules=Rules(plants_first=first, compensation=1.))
            np.testing.assert_allclose(e+t, u)
            np.testing.assert_allclose(t, u if first else 0)
            np.testing.assert_allclose(b, 0)

    def test_refinement(self):
        a = Scenario('coarse', 0).world()
        b = Scenario('fine', 0, refinement=2).world()
        self.assertAlmostEqual(a.storage(), b.storage())
        np.testing.assert_array_equal(a.z, b.z[::2, ::2])
        for w in (a, b):
            w.step(80, rules=Rules(compensation=.5, plants_first=True),
                   plant_steps=4, routes=2)
            self.assertAlmostEqual(w.residual(), 0)
            self.assertAlmostEqual(w.plants.sum()/w.soil.size,
                                   130+w.history[-1]['growth']-w.history[-1]['respiration'])

    def test_uniform(self):
        row, = simulate(Scenario('flat', 0, flat=True, years=1))
        self.assertLess(row['wet_sd'], 1e-10)
        self.assertEqual(row['moran'], 0)
        self.assertEqual(clustering(np.indices((6, 6)).sum(axis=0)%2), -1)
