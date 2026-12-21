import unittest
import numpy as np
from landscape.soil import Columns, SoilMap, SoilPhysics
from landscape.variability import association, field_groups, make_map, valley, Sheet, Storm


class VariabilityTests(unittest.TestCase):
    def setUp(self):
        self.w = valley(12)
        self.stats = association(field_groups())

    def test_histogram_and_mean(self):
        soils = self.w.soil
        a,b = [make_map(soils,m,0,self.stats).conductivity_ratio for m in ('patch','shuffle')]
        self.assertFalse(np.array_equal(a,b))
        for i in range(3):
            self.assertAlmostEqual(a[soils==i].mean(),1)
            np.testing.assert_allclose(np.sort(a[soils==i]),np.sort(b[soils==i]))
            self.assertAlmostEqual(np.log10(a[soils==i]).std(),self.stats['observed_sd'])
        np.testing.assert_array_equal(a,make_map(soils,'patch',0,self.stats).conductivity_ratio)

    def test_control_matches(self):
        other = valley(12)
        grid = make_map(self.w.soil,'flat',-1,self.stats)
        for w, physics in [(self.w,SoilPhysics(grid=grid)),(other,SoilPhysics())]:
            w.step(30,sheet=Sheet(cell_m=8),storm=Storm(3600),physics=physics)
        for name in ('upper','lower','plants','surface'):
            np.testing.assert_array_equal(getattr(self.w,name),getattr(other,name))

    def test_compaction(self):
        base = Columns(self.w,SoilPhysics())
        physics = SoilPhysics(grid=make_map(self.w.soil,'compact',-1,self.stats))
        c = Columns(self.w,physics)
        np.testing.assert_allclose(base.max_u-c.max_u,10)
        np.testing.assert_allclose(base.max_v-c.max_v,40)
        np.testing.assert_allclose(c.ks,.5*base.ks)
        self.w.step(40,sheet=Sheet(cell_m=8),storm=Storm(3600),physics=physics)
        self.assertAlmostEqual(self.w.residual(),0)

    def test_map_validation(self):
        a = np.ones((12,12))
        grid = SoilMap(a,a*0)
        a.fill(0)
        self.assertEqual(grid.conductivity_ratio.min(),1)
        with self.assertRaises(ValueError):
            SoilMap(a,a)
        with self.assertRaises(ValueError):
            Columns(self.w, SoilPhysics(grid=SoilMap(a+1,a+.2)))
        with self.assertRaises(ValueError):
            Columns(self.w, SoilPhysics(grid=SoilMap(a[:3]+1,a[:3])))

    def test_within_group_offsets(self):
        groups = field_groups()
        shifted = {k:v+[0,0,i] for i,(k,v) in enumerate(groups.items())}
        for k,v in association(shifted).items():
            self.assertAlmostEqual(v,self.stats[k])
