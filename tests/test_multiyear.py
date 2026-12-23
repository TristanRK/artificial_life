from csv import DictReader
from pathlib import Path
from unittest import TestCase

from landscape.multiyear_trials import run


CSV = Path(__file__).resolve().parents[1] / 'docs/landscape/seasonal/maturation_trials.csv'


class MultiyearTests(TestCase):
    def test_first_year_matches_published_maturation_census(self):
        with CSV.open() as handle:
            published = {
                (int(row['n']), int(row['weather']), int(row['seed']), row['reproduction'] == 'True'): row
                for row in DictReader(handle)
            }
        for row in run((12, 1)):
            expected = published[row['n'], row['weather'], row['seed'], row['reproduction']]
            self.assertEqual(row['births_365'], int(expected['births']))
            self.assertEqual(row['deaths_365'], int(expected['deaths']))
            self.assertEqual(row['matured_365'], int(expected['matured']))
            self.assertEqual(row['survivors_365'], int(expected['survivors']))
