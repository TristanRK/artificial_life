import unittest
import numpy as np
from landscape.plants import Rules, establish, cover, advance
from landscape.robustness import Scenario


class ExtractionTests(unittest.TestCase):
    def flux(self, water, roots, rate=12., dt=1.):
        p = establish((1, 1))
        observed = []
        advance(p, np.zeros((1, 1)), np.full((1, 1), water), 4.*dt, cover(p),
                rules=Rules(compensation=1, extraction=rate), dt=dt,
                uptake_roots=np.array(roots)[:, None, None], stores=(20., 100.),
                observe=lambda *args: observed.extend(args))
        return observed[1][:, 0, 0]

    def test_capacity_strictly_limits_second_pass(self):
        scale = (1-np.exp(-.5))/2
        # The shallow group can draw at most 12*0.15, the deep group
        # can satisfy its entire 0.8*4 demand.
        np.testing.assert_allclose(self.flux(50, [.85, .35]), scale*np.array([1.8, 3.2]))
        np.testing.assert_allclose(self.flux(5, [.85, .35]), scale*np.array([.18, .78]))
        np.testing.assert_allclose(self.flux(50, [1., 0.]), scale*np.array([0, 3.2]))
        np.testing.assert_allclose(self.flux(50, [.85, .35], rate=0), 0)

    def test_symmetry_and_step_scaling(self):
        expected = self.flux(15, [.35, .85])
        np.testing.assert_allclose(self.flux(15, [.85, .35])[::-1], expected)
        np.testing.assert_allclose(self.flux(15, [.35, .85], dt=.5)*2, expected)

    def test_budget_under_both_priorities(self):
        for first in (True, False):
            w = Scenario('budget', 0).world()
            for _ in range(60):
                w.step(rules=Rules(compensation=1, plants_first=first, extraction=12),
                       plant_steps=2)
                self.assertAlmostEqual(w.residual(), 0)
                self.assertGreaterEqual(w.history[-1]['unmet'], -1e-10)
            self.assertAlmostEqual(w.plants.sum()/w.soil.size, 130+
                                   sum(r['growth']-r['respiration'] for r in w.history))

    def test_bad_rate(self):
        for rate in (-1, float('inf'), float('nan')):
            with self.assertRaises(ValueError):
                Rules(extraction=rate)
