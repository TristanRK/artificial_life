import unittest
import numpy as np
from landscape.spatial_representation import Landscape, WIDTHS, MODES, field


class RepresentationTests(unittest.TestCase):
    def test_water_volume(self):
        for grid in WIDTHS:
            for side in WIDTHS:
                self.assertEqual(field(grid,side,True).sum()*side**2,4.)
                self.assertFalse(field(grid,side,False).any())

    def test_initial_mass(self):
        for mode in MODES:
            for grid in WIDTHS:
                w = Landscape(mode,grid,1)
                self.assertAlmostEqual(sum(p.mass().sum() for p in w.plants),820.)
                self.assertAlmostEqual(next(w.census('start'))['rare'],7.5)

    def test_matched_territory(self):
        reference = Landscape('cell',.5,2)
        reference.advance(15,field(.5,.5,True))
        for grid in (.125,.25,.5):
            w = Landscape('territory',grid,2)
            w.advance(15,field(grid,.5,True))
            for p,q in zip(w.plants,reference.plants):
                for key in ('shoot','buds','reserve','litter','developing'):
                    np.testing.assert_array_equal(getattr(p,key), getattr(q,key))

    def test_uniform_density_and_budgets(self):
        outputs = []
        for grid in WIDTHS:
            w = Landscape('continuous',grid)
            for supply in (8.,0.,8.):
                w.advance(40,supply)
            row = next(w.census('end'))
            outputs.append([row['rare'],row['total'],row['rare_ready']])
            self.assertLess(w.error,1e-8)
            self.assertLess(w.water_error,1e-10)
        np.testing.assert_allclose(outputs,np.tile(outputs[0],(len(WIDTHS),1)))

    def test_unit_threshold(self):
        for width in WIDTHS:
            w = Landscape('cell',width,1)
            self.assertEqual(w.plants[0].buds[0]>0, width>=.5)
