import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
import numpy as np
from landscape.integrated import Integrated
from landscape.dispersal import clear, GAP
from landscape.recolonisation import pulse, transport, NEAR, FAR


class RecolonisationTests(unittest.TestCase):
    def test_no_wrap_or_self(self):
        mass = np.zeros((2,6,6))
        mass[:,0,0] = 12.
        for offsets, count in [(NEAR,2),(FAR,5)]:
            incoming,failed = transport(mass,offsets)
            self.assertEqual(incoming[:,0,0].sum(),0.)
            self.assertFalse(incoming[:,-1,:].any())
            self.assertFalse(incoming[:,:,-1].any())
            self.assertEqual(np.count_nonzero(incoming[0]),count)
            np.testing.assert_allclose((incoming+failed).sum(axis=(1,2)),12.)

    def test_paid_range_and_no_cascade(self):
        for mode, distance in [('seeds',2),('runners',1),('both',2)]:
            state = np.zeros((4,1,7,7))
            state[0,0,3,3] = 105
            cost, accepted, failed = pulse(state,np.full((7,7),10.),mode)
            self.assertEqual(cost.sum(),5.)
            self.assertGreater(accepted[0,3,3+distance],0)
            self.assertFalse(accepted[0,3,4+distance])
            self.assertAlmostEqual(accepted.sum()+failed.sum(),5.)
            self.assertAlmostEqual(state.sum(),105.)

    def test_dry_or_blocked(self):
        for dry in (True,False):
            state = np.zeros((4,1,5,5))
            state[0,0,2,2] = 105
            upper = np.full((5,5),0. if dry else 10.)
            mask = np.full((5,5),not dry)
            cost, accepted, failed = pulse(state,upper,'both',mask)
            self.assertFalse(accepted.any())
            self.assertAlmostEqual(failed.sum(),cost.sum())
            self.assertAlmostEqual(state[3].sum(),cost.sum())

    def test_shared_limit_and_order(self):
        state = np.zeros((4,2,5,5))
        state[0] = np.array([205.,105.])[:,None,None]
        state[:,:,2,2] = 0.
        reversed_state = state[:,::-1].copy()
        water = np.full((5,5),10.)
        _,accepted,_ = pulse(state,water,'runners')
        pulse(reversed_state,water,'runners')
        np.testing.assert_allclose(accepted[:,2,2],[4/3,2/3])
        np.testing.assert_array_equal(state,reversed_state[:,::-1])

    def test_replay_and_exclusion(self):
        w = Integrated(n=12,strategies=('fast','saver'),movement='both')
        w.configure({'rain':8.})
        w.run(29)
        clear(w.plants)
        blocked = w.branch()
        blocked.set_movement('both',(4,8,4,8))
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/'barrier.npz'
            blocked.save(path)
            restored = Integrated.load(path).run(91)
        blocked.run(91)
        self.assertEqual(restored.history,blocked.history)
        np.testing.assert_array_equal(restored.plants,blocked.plants)
        self.assertFalse(blocked.plants[:3,...,*GAP].any())
        w.step()
        self.assertTrue(w.plants[0,...,*GAP].any())
        self.assertAlmostEqual(w.history[-1]['shoots'],w.plants[0].sum(axis=0).mean())
        for name in w.strategies:
            self.assertAlmostEqual(w.history[-1][name+'_invested'],
                                   w.history[-1][name+'_failed']+w.history[-1][name+'_established'])

    def test_invalid_options(self):
        w = Integrated(n=6)
        with self.assertRaises(ValueError):
            w.set_movement('both',(1,7,2,4))
        with self.assertRaises(ValueError):
            w.set_movement('jump')
