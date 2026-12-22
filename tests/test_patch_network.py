import unittest
import numpy as np
from landscape.patch_network import AREA, Roots, neighbours, spread, habitat
from landscape.hybrid_cycle import Patches, Config


class PatchNetworkTests(unittest.TestCase):
    def test_shared_supply(self):
        roots = Roots((1,3),1.)
        uptake,remaining,lateral = roots.share(np.array([0.,1.,0.]),np.array([3.,0.,1.]))
        np.testing.assert_allclose(uptake,[.75,0,.25])
        np.testing.assert_allclose(remaining,0)
        self.assertAlmostEqual(lateral,1.)

    def test_local_equivalence(self):
        a = Patches(4,2,Config(speed=0))
        b = Patches(4,2,Config(speed=0))
        water = np.array([0.,1.,3.,8.])
        for _ in range(30):
            a.step(water,water)
            b.step(water,water,root_allocator=Roots((2,2),0))
        for key in ('shoot','buds','reserve','litter'):
            np.testing.assert_allclose(getattr(a,key),getattr(b,key))

    def test_single_winner_and_transfer_cost(self):
        p = Patches(3,1,area=AREA)
        p.shoot[1] = p.reserve[1] = p.buds[1] = p.area[1] = 0
        before = p.mass().sum()
        rng = np.random.default_rng(30)
        self.assertEqual(len(spread(p,neighbours((1,3)),np.zeros(3),rng)),0)
        np.testing.assert_array_equal(spread(p,neighbours((1,3)),np.ones(3),rng),[1])
        self.assertAlmostEqual(p.mass().sum(),before)
        self.assertEqual(p.buds[1],1)
        self.assertEqual(p.reserve[1],.04)

    def test_resolution_preserves_supply(self):
        for dry in (False,True):
            fine,_ = habitat(dry)
            for block in (2,4):
                coarse,_ = habitat(dry,block)
                self.assertAlmostEqual(fine.sum(),coarse.sum())

    def test_no_wrap(self):
        a,b = neighbours((3,4))
        self.assertEqual(set(b[a==0]),{1,4})

    def test_preserved_refuge(self):
        from landscape.patch_network import restore_support
        for dry in (False,True):
            fine,_ = habitat(dry)
            for block in (2,4):
                coarse,_ = habitat(dry,block)
                restored = restore_support(coarse,fine>0,block)
                np.testing.assert_array_equal(restored,fine)
                self.assertEqual(restored.sum(),coarse.sum())
