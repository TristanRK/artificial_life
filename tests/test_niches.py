import unittest
import numpy as np
from landscape.niches import introduce, simulate, DOSE
from landscape.variability import scenario


class NicheTests(unittest.TestCase):
    def setUp(self):
        self.w,self.settings = scenario('flat',0,0,{})
        self.w.plants[:,0] = 0

    def test_introduction_and_removal(self):
        original = self.w.plants.copy()
        resident = introduce(self.w,0,False)
        cleared = introduce(self.w,0,True)
        np.testing.assert_array_equal(self.w.plants,original)
        np.testing.assert_array_equal(resident.plants[:,0],cleared.plants[:,0])
        np.testing.assert_allclose(resident.plants[:3,0].sum(axis=0),DOSE)
        np.testing.assert_array_equal(cleared.plants[:3,1],0)
        np.testing.assert_array_equal(cleared.plants[3,1],65)
        np.testing.assert_array_equal(resident.upper,cleared.upper)
        self.assertEqual(resident.settings,cleared.settings)

    def test_eligible_counts_and_exclusion(self):
        initial = self.w.soil==1
        v = introduce(self.w,0,True)
        rows = simulate(v,self.settings,1,{},'shallow_removed',initial,0)
        self.assertEqual([r['resident'] for r in rows],[0,48,0])
        for r in rows:
            self.assertEqual(r['retained'],0)
            self.assertEqual(r['deep'],0)
            self.assertLessEqual(r['gained'],r['resident'])
            if not r['resident']:
                self.assertEqual(r['invader_mass'],0)
