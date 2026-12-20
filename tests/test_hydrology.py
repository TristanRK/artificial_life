from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np

from docs.landscape.seasonal.column import SOILS, step
from landscape.hydrology import Catchment, route
from lab.hydro import HydroLab, FIELDS


class HydrologyTests(unittest.TestCase):
    def test_isolated_columns(self):
        for i,soil in enumerate(SOILS):
            w = Catchment('flat',soil=i,n=10)
            w.configure({'boundary':'column'})
            stores = soil.storage(.2)/2,soil.storage(.8)/2
            for rain in [0,5,50,100]*7:
                stores,flux = step(soil,stores,rain,3)
                w.step(rain)
                np.testing.assert_allclose([w.upper.mean(),w.lower.mean()],stores)
                self.assertAlmostEqual(w.history[-1]['export'],flux['runoff'])
                self.assertAlmostEqual(w.recharge.mean(),flux['percolation'])
                self.assertAlmostEqual(w.drain.mean(),flux['drainage'])
                self.assertAlmostEqual(w.residual(),0)

    def test_flat_and_closed_depression(self):
        flat = np.ones((12,12))
        np.testing.assert_array_equal(route(flat,flat)[0],flat)
        z = flat.copy()
        z[6,6] = 0
        after,flow,out = route(z,flat)
        self.assertEqual(out,0)
        self.assertAlmostEqual(after.sum(),flat.sum())
        self.assertGreater(after[6,6],1.)
        self.assertEqual(flow[6,6],0)

    def test_outlet_and_no_wrap(self):
        z = np.repeat(np.arange(12,0,-1.)[:,None],12,axis=1)
        p = np.zeros_like(z)
        p[-1] = 5
        after,_,out = route(z,p,'south')
        self.assertGreater(out,0)
        self.assertEqual(after[0].sum(),0)
        self.assertAlmostEqual(after.mean()+out,p.mean())
        np.testing.assert_array_equal(route(z,p,'south',stage=2)[0],p)
        p[:]=1.
        closed = route(z,p)[0]
        self.assertGreater(closed[-1].mean(),closed[0].mean())
        self.assertAlmostEqual(closed.sum(),p.sum())

    def test_soil_change_and_terrain_edits(self):
        w = Catchment('flat',soil=1,n=20)
        w.step(80)
        total = w.storage()
        for tool in ('raise','lower','sand','clay'):
            w.paint(tool,[[0,0]],4,1)
            self.assertAlmostEqual(total,w.storage())
            self.assertEqual(w.z[-1,-1],0)
            self.assertEqual(w.soil[-1,-1],1)
        w.paint('water',[[0,0]],4,20)
        self.assertGreater(w.storage(),total)
        self.assertAlmostEqual(w.residual(),0)

    def test_season_and_replay(self):
        lab = HydroLab()
        lab.handle(dict(op='new',kind='valley',soil='mixed',seed=9))
        lab.handle(dict(op='settings',values={'weather':'intense'}))
        lab.handle(dict(op='branch'))
        lab.handle(dict(op='step',days=2,pulse=30))
        self.assertEqual(lab.world.ledger['rain'],50)
        self.assertEqual(lab.control.ledger['rain'],20)
        with tempfile.TemporaryDirectory() as temp,patch('lab.hydro.SAVES',Path(temp)):
            name = lab.save()
            restored = HydroLab()
            restored.load(name)
            with self.assertRaises(ValueError):
                restored.load('../invalid')
        for session in (lab,restored):
            session.handle(dict(op='step',days=4))
        for key in FIELDS:
            for tag in ('world','control'):
                np.testing.assert_array_equal(getattr(getattr(lab,tag),key),
                                              getattr(getattr(restored,tag),key))
        self.assertEqual(restored.world.history,lab.world.history)
        self.assertAlmostEqual(restored.world.residual(),0)
        for weather in ('frequent','intense'):
            w = Catchment(n=6)
            w.configure(dict(weather=weather))
            for _ in range(365):
                w.step()
            self.assertEqual(w.ledger['rain'],500)
            self.assertAlmostEqual(w.residual(),0)
