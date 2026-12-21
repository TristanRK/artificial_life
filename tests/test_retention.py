import unittest
import numpy as np
from landscape.hydrology import Catchment
from landscape.retention import Trial, MODES, read
from landscape.soil import Columns, SoilPhysics


class RetentionTests(unittest.TestCase):
    def test_curve_and_entry(self):
        for soil in range(3):
            world = Catchment(n=1,kind='flat',soil=soil)
            c = Trial().columns(world)
            values = [c.hydraulic(x) for x in np.linspace(c.wp,c.sat,50)]
            self.assertTrue(np.all(np.diff(values,axis=0)[:,0]<0))
            self.assertTrue(np.all(np.diff(values,axis=0)[:,1]>0))
            self.assertEqual(values[-1],(0,c.k))
            np.testing.assert_equal(c.budget(.001),Columns(world,SoilPhysics()).budget(.001))

    def test_upward_flow_and_balance(self):
        world = Catchment(n=1,kind='flat',soil=1)
        world.upper.fill(20)
        world.lower.fill(200)
        for mode in MODES:
            c = Trial(mode=mode).columns(world)
            c.redistribute(1/96)
            self.assertEqual(c.recharge.item()<0,mode=='bidirectional')
            self.assertAlmostEqual((c.upper+c.lower+c.drain).item(),220)
            self.assertAlmostEqual(c.upper.item(),20-c.recharge.item())

    def test_control_and_resolution(self):
        data = read('retention.csv')
        self.assertEqual(len(data),60)
        baseline = {(r['year'],r['soil']):r for r in read('partition.csv')
                    if r['conductivity_sd']=='0'}
        for a,b in zip(data[::2],data[1::2]):
            for key in ('upper_mae_pp','lower_mae_pp'):
                if a['mode']=='control':
                    self.assertAlmostEqual(float(a[key]),float(baseline[a['year'],a['soil']][key]))
                self.assertLess(abs(float(a[key])-float(b[key])),.01)
