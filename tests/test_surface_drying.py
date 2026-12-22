import unittest
from landscape.surface_drying import reduction, run, SAT, WP
from landscape.field_weather import read


class SurfaceTests(unittest.TestCase):
    def test_drying_curve(self):
        self.assertEqual(reduction(0,100),0)
        self.assertAlmostEqual(reduction(4,100),.5)
        self.assertAlmostEqual(reduction(8,100),1.)
        self.assertEqual(reduction(17,100),1.)

    def test_controls(self):
        for year,file in [(2020,'validation_scores.csv'),(2024,'short_scores.csv')]:
            days,score = run((year,'baseline'))
            for r in read(file):
                if r['boundary']=='restricted':
                    self.assertAlmostEqual(score[r['layer']],float(r['mae']))

    def test_split_and_demand(self):
        days,score = run((2020,'skin_stage'))
        self.assertTrue(any(0<d['factor']<1 for d in days))
        for d in days:
            for x in (d['surface_mm'],d['upper_mm']-d['surface_mm']):
                self.assertGreaterEqual(x,-1e-8)
                self.assertLessEqual(x,100*(SAT-WP)+1e-8)
            self.assertAlmostEqual(d['potential']+d['requested'],d['demand'])
            self.assertLessEqual(d['evaporation'],d['potential']*d['factor']+1e-8)
            self.assertAlmostEqual(d['up']+d['recharge'],d['down'])

    def test_upward_switch_and_partition(self):
        for r in read('drying_scores.csv'):
            if r['mode']=='no_up':
                self.assertEqual(float(r['up']),0)
            total = float(r['potential'])+float(r['requested'])
            if 'shade' in r['mode']:
                self.assertLess(total,float(r['demand']))
            else:
                self.assertAlmostEqual(total,float(r['demand']))
