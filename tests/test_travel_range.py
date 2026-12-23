from csv import DictReader
from pathlib import Path
from unittest import TestCase

from landscape.travel_range_trials import run


CSV = Path(__file__).resolve().parents[1] / 'docs/landscape/seasonal/multiyear_trials.csv'


class TravelRangeTests(TestCase):
    def test_sixteen_metre_baseline_matches_multiyear_census(self):
        with CSV.open() as handle:
            published = {
                (int(row['n']), int(row['weather']), int(row['seed']), row['reproduction'] == 'True'): row
                for row in DictReader(handle)
            }
        for row in run((12, 1)):
            if row['range_m'] != 16.:
                continue
            expected = published[row['n'], row['weather'], row['seed'], row['reproduction']]
            self.assertEqual(row['births'], int(expected['births']))
            self.assertEqual(row['deaths'], int(expected['deaths']))
            self.assertEqual(row['matured'], int(expected['matured']))
            self.assertEqual(row['survivors'], int(expected['survivors']))
            self.assertEqual(str(row['extinction_day']), expected['extinction_day'])
