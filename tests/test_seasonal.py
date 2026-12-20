import unittest

import numpy as np
from docs.landscape.seasonal.column import SOILS, experiment, forcing, step
from landscape import Config, World
from landscape.drought import restore
from landscape.drought_report import recovery


class ExperimentTests(unittest.TestCase):
    def test_recovery_window(self):
        self.assertEqual(recovery(np.full(30,.1)), (0,1))
        self.assertEqual(recovery(np.r_[np.ones(3),np.zeros(30),1]), (3,0))
        self.assertEqual(recovery(np.r_[np.zeros(29),1]), (None,0))

    def test_pulse_ledger(self):
        w = World(Config(n=50))
        before = w.fields[0].mean()
        restore(w)
        self.assertAlmostEqual(w.fields[0].mean()-before,w.external[0])
        self.assertGreater(w.external[0],0)
        self.assertAlmostEqual(w.run(1).history[-1]['water_error'],0)

    def test_schedule(self):
        for count in (25,50):
            self.assertEqual(sum(forcing(10,count,True)),500)
            self.assertEqual(sum(forcing(11,count,True)),0)
            self.assertEqual(sum(forcing(12,count,True)),0)
            self.assertEqual(sum(forcing(13,count,True)),500)
            self.assertEqual(sum(forcing(11,count,False)[180:]),0)

    def test_column_edges(self):
        for soil in SOILS:
            cap = soil.storage(.2),soil.storage(.8)
            after,flux = step(soil,cap,100,0)
            np.testing.assert_allclose(after,cap)
            self.assertAlmostEqual(flux['runoff']+flux['drainage'],100)
            self.assertEqual(step(soil,(0,0),0,10)[0],(0,0))
            with self.assertRaises(ValueError):
                step(soil,(-1,0),1,1)

    def test_annual_pairs(self):
        rows = list(experiment())
        self.assertEqual(len(rows),408)
        for k in range(0,len(rows),34):
            for a,b in zip(rows[k:k+10],rows[k+17:k+27]):
                self.assertEqual(a['upper'],b['upper'])
                self.assertEqual(a['lower'],b['lower'])
                self.assertEqual(a['shallow_use'],b['shallow_use'])
