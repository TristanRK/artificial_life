import unittest
import numpy as np
from landscape.corridor_trials import Adaptive, Trial, connected, intervention, masks, N
from landscape.corridor_grid import average


class CorridorTests(unittest.TestCase):
    def test_shift_and_budget(self):
        for width in (1,2,4):
            for offset in (-2,-1,0,1):
                pools,strip = masks(width,offset)
                self.assertEqual(strip.sum(),12*width)
                self.assertFalse(connected(pools))
                self.assertTrue(connected(pools+strip))
                for block in (1,2,4):
                    self.assertEqual(average(pools+strip,block).sum(),128+12*width)

    def test_equal_interventions(self):
        pools,strip = masks(3)
        for name in ('line','stones','edges'):
            restored = intervention(pools,strip,name)
            self.assertEqual(restored.sum()-pools.sum(),12)
            self.assertEqual(connected(restored),name=='line')

    def test_adaptive_competition(self):
        roots = Adaptive()
        water = np.zeros(N)
        water[1] = 1
        ask = np.zeros(N)
        ask[0],ask[2] = 1,3
        received,unused,_ = roots.share(water,ask)
        np.testing.assert_allclose(received[[0,2]],[.25,.75])
        self.assertAlmostEqual(unused.sum(),0)
        self.assertEqual(roots.share(water*0,ask)[0].sum(),0)
        np.testing.assert_allclose(roots.share(water,ask)[0],received)

    def test_dormancy_and_retreat(self):
        for mode in ('forced','viable'):
            trial = Trial(1,0,mode)
            for _ in range(180):
                trial.step(trial.pools,False)
            self.assertEqual(trial.status()['active'],0)
            self.assertEqual(trial.status()['living'],mode=='viable')
            result = trial.recover(180,False)
            self.assertEqual(result['end'],mode=='viable')
            self.assertEqual(result['transfers'],0)
            self.assertLess(result['water_error'],1e-8)
            self.assertLess(result['mass_error'],1e-7)
