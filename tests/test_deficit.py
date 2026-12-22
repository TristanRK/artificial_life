import unittest
from landscape.deficit import run, WP
from landscape.field_weather import read
from landscape.plants import Rules


class DeficitTests(unittest.TestCase):
    def test_control_matches_validation(self):
        days,weeks,score = run('baseline')
        self.assertEqual((len(days),len(weeks)),(152,22))
        for r in read('validation_scores.csv'):
            if r['boundary']=='restricted':
                self.assertAlmostEqual(score[r['layer']+'_mae'],float(r['mae']))
        for d in days:
            self.assertAlmostEqual(d['total_mm']-d['available_mm'],800*WP)
            self.assertAlmostEqual(d['down']-d['up'],d['recharge'])
        for w in weeks:
            self.assertAlmostEqual(w['deep_change'],w['recharge']-w['deep_uptake']-w['drainage'])
        self.assertAlmostEqual(sum(w['deep_change'] for w in weeks),score['deep_change'])

    def test_no_roots(self):
        days,_,score = run('no_roots')
        self.assertEqual(score['deep_uptake']+score['shallow_uptake'],0)
        self.assertGreater(score['evaporation'],0)
        self.assertTrue(all(0<=d['available_mm'] for d in days))

    def test_invalid_fractions(self):
        for scales in ((-1,0),(1,1.1),(1,),(1,float('nan'))):
            with self.assertRaises(ValueError):
                Rules(uptake_scale=scales)
