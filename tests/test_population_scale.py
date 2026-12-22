import unittest
import numpy as np
from landscape.population_scale import MODES, aggregate, events, establish_patch, grow
from landscape.field_weather import read


class PopulationScaleTests(unittest.TestCase):
    def test_founder_conservation(self):
        count = np.array([[0,1,3],[7,20,100]])
        for mode in MODES:
            active,buds,lost = events(mode,count,np.random.default_rng(42))
            np.testing.assert_allclose(active+buds+lost,count)
            for p in (0.,1.):
                active,buds,lost = events(mode,count,np.random.default_rng(8),(p,),0.)
                np.testing.assert_array_equal(active,np.zeros_like(count))
                np.testing.assert_array_equal(buds,p*count)
        with self.assertRaises(ValueError):
            events('hybrid',np.array([.5]),np.random.default_rng(1))

    def test_regrid(self):
        cells = np.arange(2*64).reshape(2,8,8)
        for side in (1,2,4,8):
            np.testing.assert_array_equal(aggregate(cells,side).sum(axis=1),cells.sum(axis=(1,2)))

    def test_rare_founder_probabilities(self):
        count = np.full((20000,1),16)
        for mode in ('hybrid','individual'):
            shoots,buds,_ = events(mode,count,np.random.default_rng(751))
            self.assertLess(abs(np.mean(shoots+buds==0)-.875**16),.015)
            self.assertLess(abs(np.mean(shoots==0)-.9375**16),.015)

    def test_empty_stays_empty(self):
        r = establish_patch('hybrid',np.zeros((3,1),int),.25,np.random.default_rng(1))
        self.assertEqual(r['no_survivor'],1.)
        self.assertEqual(r['mean_shoot_g'],0.)

    def test_fixed_area_invariant(self):
        rows = read('population_growth.csv')
        for mass in (.001,.01,.1):
            a = [r['final_g'] for r in rows if r['support']=='fixed_patch'
                 and float(r['initial_g'])==mass]
            self.assertEqual(len(a),5)
            self.assertEqual(len(set(a)),1)
