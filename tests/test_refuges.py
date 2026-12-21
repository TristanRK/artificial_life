import unittest
import numpy as np
from landscape.refuges import neighbours, forcing, records, BRANCHES


class RefugeTests(unittest.TestCase):
    def test_boundaries(self):
        occupied = np.ones((3,3),bool)
        np.testing.assert_array_equal(neighbours(occupied),[[2,3,2],[3,4,3],[2,3,2]])
        occupied[:] = False
        occupied[0,0] = True
        np.testing.assert_array_equal(neighbours(occupied),[[0,1,0],[1,0,0],[0,0,0]])

    def test_branch_timing(self):
        for branch in BRANCHES:
            self.assertEqual(forcing(2,branch,20),dict(annual=500,climate_seed=2))
        for year in range(21,41):
            self.assertEqual(forcing(2,'drought',year),
                             dict(annual=250 if year<=22 else 500,climate_seed=2))
            self.assertEqual(forcing(2,'changed',year),dict(annual=500,climate_seed=12))
            self.assertEqual(forcing(2,'continued',year),dict(annual=500,climate_seed=2))

    def test_trace_keeps_empty_cells(self):
        mask = np.array([[False,True],[True,False]])
        values = dict(shallow=np.array([[1.,0.],[2.,4.]]))
        rows = list(records(dict(pattern=0,seed=2),23,'drought',values,mask))
        self.assertEqual([(r['row'],r['col'],r['shallow']) for r in rows],
                         [(1,2,0.),(2,1,2.)])
