import unittest
from landscape.boundaries import Profile, Catchment, replay, read


class BoundaryTests(unittest.TestCase):
    def test_preseason(self):
        data = read('antecedent.csv')
        self.assertEqual(len(set(r['date'] for r in data)),120)
        self.assertEqual([r['date'] for r in data if int(r['interpolated'])],
                         ['2022-04-21','2023-03-04'])

    def test_matches_prior_silt(self):
        result = replay((2022,1,1,'free',False,300))
        prior = next(r for r in read('retention.csv') if r['mode']=='bidirectional'
                     and r['year']=='2022' and r['soil']=='1' and r['seconds']=='300')
        for layer in ('upper','lower'):
            self.assertAlmostEqual(result[layer+'_mae'],float(prior[layer+'_mae_pp']),places=6)

    def test_fixed_head_equilibrium(self):
        for count in (1,4):
            w = Catchment(n=1,kind='flat',soil=1)
            p = Profile(1,count,'table')
            curve = p.deep
            def store(z,dz):
                s = (1+((1200-z)/curve.scale)**curve.n)**(-curve.m)
                return dz*(curve.residual+s*(curve.sat-curve.residual)-curve.wp)
            w.upper.fill(store(100,200))
            dz = 800/count
            p.water = [store(200+(i+.5)*dz,dz) for i in range(count)]
            w.lower.fill(sum(p.water))
            before = p.water.copy()
            c = p.columns(w)
            c.redistribute(1.)
            self.assertAlmostEqual(p.inflow+p.outflow,0,places=7)
            for old,new in zip(before,p.water):
                self.assertAlmostEqual(old,new,places=7)

    def test_dry_column_boundary_supply(self):
        for boundary in ('table','restricted','free'):
            p = Profile(1,4,boundary)
            w = Catchment(n=1,kind='flat',soil=1)
            c = p.columns(w)
            c.redistribute(1/24)
            self.assertEqual(p.inflow>0,boundary=='table')
            self.assertAlmostEqual((c.upper+c.lower).item()+p.outflow-p.inflow,w.storage())

    def test_resolution_guard(self):
        with self.assertRaises(ValueError):
            Profile(1,4,'table',900)
