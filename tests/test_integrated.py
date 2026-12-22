from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import numpy as np
from landscape import density, plants
from landscape.hydrology import Catchment
from landscape.integrated import FIELDS, Integrated
from landscape.spatial_representation import CFG, Continuous


class IntegratedTests(unittest.TestCase):
    def assert_same(self, a, b):
        for key in FIELDS:
            np.testing.assert_array_equal(getattr(a,key),getattr(b,key))
        self.assertEqual({k:v for k,v in vars(a).items() if k not in FIELDS},
                         {k:v for k,v in vars(b).items() if k not in FIELDS})

    def test_bare_equivalence(self):
        a,b = Catchment(n=6), Integrated(n=6,planted=False)
        for w in (a,b):
            w.configure(dict(weather='seasonal'))
            for _ in range(90):
                w.step()
        self.assert_same(a,b)

    def test_h04_remains_default(self):
        w = Catchment(n=5)
        w.plants = plants.establish(w.z.shape)
        expected,e,t,b,_ = plants.advance(w.plants,w.upper,w.lower,3.,plants.cover(w.plants))
        upper,lower = w.upper-e-t,w.lower-b
        w.step()
        np.testing.assert_array_equal(w.plants,expected)
        np.testing.assert_array_equal(w.upper,upper)
        np.testing.assert_array_equal(w.lower,lower)

    def test_daily_reference(self):
        state = density.establish((1,1))
        p = Continuous(1,0,CFG,area=1.,shoot=150.,reserve=50.,bud_mass=5.)
        for supply in [8.]*30+[0.]*180+[8.]*60:
            u = np.full((1,1),supply)
            canopy = plants.cover(state)
            request = 3.2*canopy
            e = np.minimum(u,4-request)
            t = np.minimum(u-e,.85*request)
            b = np.minimum(u,.15*request)
            wet = .85*(u-e-t)+.15*(u-b)>2
            p.advance(request.ravel(),(t+b).ravel(),wet.ravel(),p.shoot.copy())
            state,ev,top,bottom,_ = density.advance(state,u,u,4.,canopy)
            np.testing.assert_allclose([ev,top,bottom],[e,t,b],atol=1e-10)
            np.testing.assert_allclose(state.ravel(),[p.shoot[0],p.reserve[0],
                                       p.buds[0]*CFG.unit,p.litter[0]],atol=1e-9)

    def test_source_limits_and_empty_cell(self):
        w = Integrated(n=5)
        w.upper.fill(.2)
        w.lower.fill(.1)
        w.plants[:,:,0,0] = 0.
        w.ledger['initial'] = w.storage()
        w.step()
        self.assertEqual(w.upper.max(),0.)
        self.assertAlmostEqual(w.lower[0,0],.1)
        self.assertAlmostEqual(w.lower[1,1],0.)
        self.assertAlmostEqual(w.history[-1]['evaporation'],.2)
        self.assertAlmostEqual(w.history[-1]['uptake'],.1*24/25)
        self.assertEqual(w.plants[:,:,0,0].sum(),0.)
        self.assertAlmostEqual(w.residual(),0.)

    def test_dry_growth_and_mass(self):
        wet = Integrated(n=6)
        dry = wet.branch()
        dry.upper.fill(0.)
        dry.lower.fill(0.)
        dry.ledger['initial'] = dry.storage()
        for w in (wet,dry):
            before = w.plants.sum(axis=(0,1)).mean()
            w.step()
            d = w.history[-1]
            self.assertAlmostEqual(w.plants.sum(axis=(0,1)).mean()-before,
                                   d['growth']-d['respiration'])
            self.assertAlmostEqual(d['mortality'],d['litter'])
        self.assertEqual(dry.history[-1]['growth'],0.)
        self.assertGreater(wet.history[-1]['growth'],0.)

    def test_resume_and_branch(self):
        for planted in (True,False):
            w = Integrated(n=7,planted=planted)
            w.configure(dict(weather='seasonal',climate_seed=42))
            w.run(350)
            control = w.branch()
            w.dry_until = 420
            w.run(23)
            with TemporaryDirectory() as tmp:
                path = Path(tmp)/'state.npz'
                w.save(path)
                replay = Integrated.load(path)
            self.assert_same(w.run(100),replay.run(100))
            control.run(123)
            self.assertGreater(control.ledger['rain'],w.ledger['rain'])
            self.assertLess(abs(w.residual()),1e-7)

    def test_unsupported_overrides(self):
        w = Integrated(n=4)
        with self.assertRaises(ValueError):
            w.step(plant_steps=2)
        self.assertEqual(w.day,0)
