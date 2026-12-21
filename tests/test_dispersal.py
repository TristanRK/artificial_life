import unittest
import numpy as np
from landscape.dispersal import clear, spread, pulse, occupied
from landscape.plants import establish
from lab.valley import ValleyLab


class DispersalTests(unittest.TestCase):
    def test_edge(self):
        a = np.zeros((2,4,4))
        a[0,0,0] = 4
        b = spread(a)
        self.assertEqual(b[0,0,0],2)
        self.assertEqual(b[0,1,0],1)
        self.assertEqual(b[0,0,1],1)
        self.assertEqual(b.sum(),4)

    def test_mass_competition_and_dry_failure(self):
        p = establish((12,12))
        p[0] = 100
        before = p.sum(axis=(0,2,3))
        clear(p)
        self.assertEqual(occupied(p),0)
        dry = p.copy()
        _,failed = pulse(dry,np.zeros((12,12)),True)
        self.assertEqual(failed.sum(),0)
        _,accepted = pulse(p,np.full((12,12),10.),True)
        np.testing.assert_allclose(accepted[0],accepted[1])
        self.assertLessEqual(accepted.sum(axis=0).max(),2)
        self.assertEqual(occupied(p),12)
        for a in (p,dry):
            np.testing.assert_allclose(a.sum(axis=(0,2,3)),before)

    def test_paired_gap(self):
        lab = ValleyLab(recovery=True)
        for plot in lab.plots:
            plot.advance(366)
            self.assertEqual(plot.metrics()['gap'],0)
            plot.advance(118)
            self.assertEqual(plot.metrics()['gap'],0)
            plot.advance(1)
        self.assertGreater(lab.plots[0].metrics()['gap'],0)
        self.assertEqual(lab.plots[1].metrics()['gap'],0)
