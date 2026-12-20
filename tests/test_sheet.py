import unittest
from dataclasses import replace
import numpy as np
from landscape.hydrology import Sheet, route, Catchment
from landscape.spatial_check import valley, pulse


class SheetTests(unittest.TestCase):
    def test_exact_plane_interior(self):
        for dx in (1., 4., 8.):
            for depth in (.01, .04):
                for slope in (.005, .02):
                    z = np.tile(np.arange(5., 0, -1)[:, None], (1,5))*dx*slope
                    cfg = Sheet(cell_m=dx, seconds=.01, roughness=.15)
                    _, flow, _ = route(z, np.full_like(z, depth*1000), sheet=cfg)
                    expected = depth**(5/3)*np.sqrt(slope)/.15*.01/dx*1000
                    self.assertAlmostEqual(flow[2, 2], expected, places=12)

    def test_lake_at_rest(self):
        z = np.arange(16).reshape(4,4)*.01
        water = np.maximum(0, .1-z)*1000
        result, flow, exported = route(z, water, 'south', stage=.2, sheet=Sheet())
        np.testing.assert_allclose(result, water)
        self.assertEqual(exported, 0)
        self.assertEqual(flow.sum(), 0)

    def test_outlet_and_roughness(self):
        cfg = Sheet(seconds=60)
        _, slow = pulse(24, replace(cfg, roughness=.2))
        _, fast = pulse(24, replace(cfg, roughness=.05))
        self.assertGreater(fast, slow)
        w = valley(24)
        depth, _, loss = route(w.z, np.full_like(w.z, 25), 'south', stage=9, sheet=cfg)
        self.assertEqual(loss, 0)
        self.assertAlmostEqual(depth.mean(), 25)

    def test_closed_reflection_and_dry_front(self):
        z = np.zeros((15,15))
        water = z.copy()
        water[7,7] = 100
        result, _, loss = route(z, water, sheet=Sheet(seconds=100))
        self.assertEqual(loss, 0)
        self.assertGreaterEqual(result.min(), 0)
        self.assertAlmostEqual(result.sum(), 100)
        self.assertEqual(water[7,7], 100)
        np.testing.assert_allclose(result, result.T, atol=1e-12)
        np.testing.assert_allclose(result, result[::-1], atol=1e-12)

    def test_timestep_and_resolution(self):
        cfg = Sheet(cell_m=4, seconds=60, relaxation=0)
        depth, _ = pulse(24, cfg)
        fine, _ = pulse(24, replace(cfg, max_dt=.05))
        half, _ = pulse(24, replace(cfg, max_dt=.1))
        self.assertLess(np.abs(half-fine).mean(), np.abs(depth-fine).mean())
        ref, _ = pulse(48, replace(cfg, cell_m=2))
        coarse, _ = pulse(12, replace(cfg, cell_m=8))
        err = lambda p: np.abs(p-ref.reshape(len(p),48//len(p),len(p),48//len(p)).mean(axis=(1,3))).mean()
        self.assertLess(err(depth), err(coarse))

    def test_daily_budget(self):
        w = valley(12)
        for _ in range(3):
            w.step(40, sheet=Sheet(cell_m=8))
            self.assertAlmostEqual(w.residual(), 0)
        with self.assertRaises(ValueError):
            w.step(sheet=Sheet(), routes=2)
        for key in ('cell_m', 'seconds', 'roughness', 'max_dt', 'safety'):
            with self.assertRaises(ValueError):
                Sheet(**{key:0})
