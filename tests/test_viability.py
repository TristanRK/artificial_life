import unittest
import numpy as np
from landscape.viability import filter_pools, POLICIES, Screen
from landscape.plants import advance, cover
from landscape.field_weather import read


class ViabilityTests(unittest.TestCase):
    def test_removal_and_reintroduction(self):
        for mode in POLICIES:
            rng = np.random.default_rng(10)
            p = np.zeros((4,2,1,1))
            p[3] = 5
            water = np.full((1,1),8.)
            for day in range(80):
                if day==40:
                    p[1:3,0] = .5
                p,*_ = advance(p,water,water,4.,cover(p))
                filter_pools(p,np.array(mode),.01,rng)
                self.assertEqual(p[:3,1].sum(),0)
                if day<40:
                    self.assertEqual(p[:3].sum(),0)
            self.assertGreater(p[0,0].item(),1.)

    def test_litter_and_reserve_boundary(self):
        p = np.zeros((4,2,1,1))
        p[2] = .1
        p[1,:,0,0] = [.011,.012]
        total = p.sum(axis=0)
        filter_pools(p,np.array('buds'),.01,np.random.default_rng(5))
        np.testing.assert_allclose(p.sum(axis=0),total)
        self.assertEqual(p[:3,0].sum(),0)
        self.assertGreater(p[:3,1].sum(),0)

    def test_resident_check(self):
        audit = Screen(1)
        p = np.zeros((4,2,3,1))
        for i in range(-5,1):
            p[0,0,:,0] = (2,.9,10+i)
            audit.observe(i,p)
        self.assertEqual(audit.allowed.tolist(),[True,False,False])

    def test_failed_residents_excluded(self):
        rows = read('viability_competition.csv')
        self.assertEqual(len(rows),1800)
        for r in rows:
            if not int(r['eligible']):
                self.assertEqual(int(r['both']),0)
                self.assertTrue(not r['a60'] or not r['b60'])
