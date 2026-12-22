import unittest
import numpy as np
from landscape.stress_recovery import MODES, challenge, treatment
from landscape.drought_field import stillwater
from landscape.field_weather import read


class StressTests(unittest.TestCase):
    def test_no_drought(self):
        base,_ = challenge('baseline',0)
        for mode in MODES:
            days,_ = challenge(mode,0)
            np.testing.assert_allclose([r['shoot'] for r in days],[r['shoot'] for r in base])

    def test_memory_and_reset(self):
        days,_ = challenge('threshold',14)
        self.assertGreater(days[27]['memory'],days[14]['memory'])
        self.assertLess(days[-1]['memory'],.00001)
        self.assertEqual(treatment('threshold').drought.memory,0)
        with self.assertRaises(ValueError):
            treatment('closure').drought.regulate(np.ones(2),.5)

    def test_reserve_cost_and_water(self):
        days,score = challenge('buffer',56)
        self.assertGreater(score['spent'],0)
        for r in days:
            self.assertGreaterEqual(r['reserve'],0)
            self.assertLessEqual(r['uptake']+r['evap'],4+1e-9)
        self.assertAlmostEqual(score['spent'],sum(r['respiration']-.12 for r in days))

    def test_equal_duration(self):
        for mode in MODES:
            a,_ = challenge(mode,14)
            b,_ = challenge(mode,14,split=True)
            self.assertEqual(sum(r['dry'] for r in a[:35]),sum(r['dry'] for r in b[:35]))
            self.assertEqual(a[34]['day'],b[34]['day'])

    def test_control(self):
        result = stillwater((2020,'baseline'))
        old = next(r for r in read('turnover_scores.csv') if r['case']=='baseline' and r['year']=='2020')
        for k in ('peak','final'):
            self.assertAlmostEqual(result[k],float(old[k]))
