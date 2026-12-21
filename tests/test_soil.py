import unittest
import numpy as np

from landscape.hydrology import Catchment, PROFILES, Sheet
from landscape.soil import Columns, SoilPhysics, TEXTURES
from landscape.soil_fit import fit, empirical, TRAIN, rmse
from landscape.spatial_check import valley
from landscape.storm import Storm


class SoilTests(unittest.TestCase):
    def test_profile_units(self):
        wp, fc, sat, *_ = TEXTURES.T
        self.assertTrue(((wp<fc)&(fc<sat)&(sat<1)).all())
        np.testing.assert_allclose(PROFILES[:,:2], (fc-wp)[:,None]*[200,800])
        c = Columns(Catchment(n=3, soil=0), SoilPhysics())
        self.assertAlmostEqual(c.ks[0,0]/24, 43.832, delta=.01)

    def test_wetness_and_saturation(self):
        c = Columns(valley(12), SoilPhysics())
        dry = c.budget(1/1440)
        c.upper[:] = c.fc
        self.assertTrue((c.budget(1/1440)<dry).all())
        c.upper[:] = c.max_u
        c.lower[:] = c.max_v
        self.assertEqual(c.budget(1.).sum(), 0)
        c.redistribute(1/1440)
        self.assertTrue((c.recharge>0).all() and (c.drain>0).all())
        self.assertTrue((c.lower<=c.max_v).all())
        np.testing.assert_allclose(c.max_u+c.max_v, c.upper+c.lower+c.drain)

    def test_field_capacity_and_wilting(self):
        w = valley(12)
        c = Columns(w, SoilPhysics())
        c.redistribute(1.)
        self.assertEqual(c.drain.sum()+c.recharge.sum(), 0)
        w.upper.fill(0)
        w.lower.fill(0)
        w.ledger['initial'] = 0
        w.configure(dict(weather='manual'))
        w.step(storm=Storm(3600), sheet=Sheet(cell_m=8), physics=SoilPhysics())
        self.assertEqual(w.ledger['uptake']+w.ledger['evaporation'], 0)

    def test_multiple_days(self):
        w = valley(12)
        w.configure(dict(weather='manual'))
        for rain in (100,100,0,0):
            w.step(rain, storm=Storm(3600), sheet=Sheet(cell_m=8), physics=SoilPhysics())
            c = Columns(w, SoilPhysics())
            self.assertTrue((w.upper<=c.max_u+1e-9).all())
            self.assertTrue((w.lower<=c.max_v+1e-9).all())
            self.assertAlmostEqual(w.residual(), 0)
        self.assertGreater(w.ledger['drainage'], 0)

    def test_feedback_independent(self):
        w = valley(12)
        w.plants[3].fill(50)
        base = Columns(w, SoilPhysics())
        for config in (SoilPhysics(litter_gain=.5), SoilPhysics(canopy_gain=.5)):
            c = Columns(w, config)
            np.testing.assert_array_equal(c.ks, base.ks)
            self.assertTrue((c.budget(1/1440)>base.budget(1/1440)).all())
        with self.assertRaises(ValueError):
            w.step(storm=Storm(60, entry_scale=2), sheet=Sheet(), physics=SoilPhysics())

    def test_field_fit(self):
        rates, curves = fit()
        self.assertTrue((rates>0).all())
        self.assertTrue((np.diff(curves,axis=0)>=0).all())
        self.assertLess(rmse(empirical()[-1], ~TRAIN), 1.2)
