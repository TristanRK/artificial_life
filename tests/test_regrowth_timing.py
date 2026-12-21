import unittest
from unittest.mock import patch
import numpy as np
from landscape import regrowth_timing as timing
from landscape.plants import Strategy, advance, cover, establish


class TimingTests(unittest.TestCase):
    def setUp(self):
        self.p = establish((2,2))
        self.p[0] = 5
        self.mask = np.zeros((2,2,2),bool)
        self.mask[0] = True

    def step(self, water, **options):
        layer = np.full((2,2),float(water))
        return advance(self.p,layer,layer,0.,cover(self.p),
                       strategy=Strategy(self.mask,**options))[0]

    def test_gate_changes_only_shallow_transfer(self):
        closed = self.step(10,wet_override=np.zeros_like(self.mask))
        opened = self.step(0,wet_override=np.ones_like(self.mask))
        self.assertGreater(opened[0,0,0,0],closed[0,0,0,0])
        np.testing.assert_array_equal(closed[:,1],self.step(10)[:,1])
        np.testing.assert_array_equal(opened[:,1],self.step(0)[:,1])
        np.testing.assert_allclose(closed[:,0].sum(axis=0),opened[:,0].sum(axis=0))

    def test_cutoff_requires_exhausted_buds(self):
        self.p[0] = .02
        self.p[2,:,0,0] = 0
        result = self.step(0,extinction=.1)
        self.assertEqual(result[:3,0,0,0].sum(),0)
        self.assertGreater(result[:3,1,0,0].sum(),0)
        self.assertGreater(result[:3,0,1,1].sum(),0)

    def test_validation(self):
        with self.assertRaises(ValueError):
            Strategy(self.mask,extinction=-1)
        with self.assertRaises(ValueError):
            Strategy(self.mask,wet_override=self.mask[0])

    def test_swap_uses_opposite_schedule(self):
        with patch.object(timing,'DAYS',5):
            driver = np.full((5,12,12),25.)
            gates = np.zeros((2,5,12,12),bool)
            gates[1] = True
            for roots in (0,1):
                _,trace = timing.simulate(('flat',0),{},roots,'swap',driver,gates)
                self.assertEqual(trace[0]['wet'],1-roots)
