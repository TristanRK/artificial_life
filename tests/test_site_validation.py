import unittest
import numpy as np
from landscape.site_validation import compare, layers, read


class SiteValidationTests(unittest.TestCase):
    def test_missing_initial_profiles(self):
        for year in (2024,2025):
            with self.assertRaisesRegex(ValueError,'Missing initial'):
                compare(year,read(f'stillwater_{year}.csv'))

    def test_dates(self):
        with self.assertRaisesRegex(ValueError,'Incomplete dates'):
            compare(2020,read('stillwater_2020.csv')[1:])

    def test_holdout(self):
        data = read('stillwater_2020.csv')
        days,scores = compare(2020,data)
        self.assertEqual(len(days),152*4)
        for s,stored in zip(scores,read('validation_scores.csv')):
            i = int(s['layer']=='lower')
            self.assertEqual(s['n'],(148,151)[i])
            obs = np.array([layers(r)[i] for r in data])
            self.assertAlmostEqual(s['persistence'],100*np.nanmean(abs(obs[1:]-obs[0])))
            for key in ('mae','bias'):
                self.assertAlmostEqual(s[key],float(stored[key]))
