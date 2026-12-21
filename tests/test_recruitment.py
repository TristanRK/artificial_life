import unittest
import numpy as np
from landscape.plants import establish
from landscape.recruitment import gap_mask
from landscape.dispersal import clear, pulse


class RecruitmentTests(unittest.TestCase):
    def test_clearance_is_in_place(self):
        for side in (2,4,6):
            p = establish((12,12))
            mask = gap_mask(side)
            before = p.copy()
            clear(p,(mask,))
            self.assertEqual(mask.sum(),side**2)
            self.assertFalse(p[:3,:,mask].any())
            np.testing.assert_array_equal(p[:,:,~mask],before[:,:,~mask])
            np.testing.assert_array_equal(p.sum(axis=0),before.sum(axis=0))

    def test_isolation_blocks_only_inbound_seeds(self):
        mask = gap_mask(4)
        p = establish((12,12))
        clear(p,(mask,))
        p[0,0,4,4] = 55
        water = np.full((12,12),10.)
        control = p.copy()
        pulse(control,water,True)
        before = p.sum(axis=(0,2,3))
        _, accepted = pulse(p,water,True,isolated=mask)
        np.testing.assert_array_equal(p[:,:,~mask],control[:,:,~mask])
        np.testing.assert_allclose(p.sum(axis=(0,2,3)),before)
        self.assertEqual(accepted[0,4,5],.5)
        self.assertEqual(accepted[0,5,4],.5)
        self.assertEqual(accepted[:,mask].sum(),1)
        self.assertGreater(p[3,1,4,4],65)
