import unittest
import numpy as np
from landscape.hatfield import MONTHS, RAIN, rainfall, clip, simulate, Catchment, establish


class FieldChecks(unittest.TestCase):
    def test_totals_and_event_dates(self):
        for year,months in RAIN.items():
            for n in (3,6):
                rain = rainfall(year,1,n)
                chunks = np.split(rain,np.cumsum(MONTHS)[:-1])
                np.testing.assert_allclose([a.sum() for a in chunks],months)
                for chunk,total in zip(chunks,months):
                    self.assertEqual(np.count_nonzero(chunk),n if total else 0)
                np.testing.assert_array_equal(rain,rainfall(year,1,n))

    def test_cut_only_removes_shoots(self):
        w = Catchment(n=1,kind='flat')
        w.plants = establish((1,1))
        before = w.plants.copy()
        self.assertAlmostEqual(clip(w,.1),45)
        np.testing.assert_array_equal(w.plants[1:],before[1:])

    def test_treatment_pair(self):
        args = (2017,0,3,0,.3,'access',90)
        control, reduced = [simulate((*args,c)) for c in (0,60)]
        for a,b in zip(control,reduced):
            self.assertAlmostEqual(a['rain']*.4,b['rain'])
            self.assertGreaterEqual(b['harvest'],0)
