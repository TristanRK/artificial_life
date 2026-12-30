from csv import DictReader
from pathlib import Path
from unittest import TestCase

from landscape.density import TRAITS
from landscape.grazing import BREEDING_DAYS, Physiology
from landscape.harvest_recovery import DEFAULT_RESTART, FIELD_MEAN, run_lifecycle
from landscape.integrated import Integrated
from landscape.plants import DEFAULT


CSV = Path(__file__).resolve().parents[1] / 'docs/landscape/seasonal/multiyear_trials.csv'
GROWTH = Path(__file__).resolve().parents[1] / 'docs/landscape/seasonal/shoot_growth.csv'


class HarvestRecoveryTests(TestCase):
    def test_kept_defaults_remain_unchanged(self):
        self.assertEqual(TRAITS['fast'][3], 3.)
        self.assertEqual(TRAITS['saver'][3], 2.5)
        self.assertEqual(DEFAULT.efficiency, 2.5)
        self.assertEqual(DEFAULT_RESTART, .12)
        self.assertEqual(BREEDING_DAYS, 60)
        self.assertEqual(Physiology().body_kg, 185.)
        self.assertEqual(Physiology().max_fraction, .028)
        world = Integrated(n=12, strategies=('fast', 'saver'), movement='both')
        self.assertEqual(world.shoot_growth, 1.)

    def test_control_matches_multiyear_census(self):
        with CSV.open() as handle:
            published = {
                (int(row['n']), int(row['weather']), int(row['seed']), row['reproduction'] == 'True'): row
                for row in DictReader(handle)
            }
        rows, _ = run_lifecycle((12, 1, 1.))
        for row in rows:
            expected = published[row['n'], row['weather'], row['seed'], row['reproduction']]
            self.assertEqual(row['births'], int(expected['births']))
            self.assertEqual(row['deaths'], int(expected['deaths']))
            self.assertEqual(row['matured'], int(expected['matured']))
            self.assertEqual(row['survivors'], int(expected['survivors']))
            self.assertEqual(str(row['extinction_day']), expected['extinction_day'])

    def test_doubled_growth_matches_shoot_growth_census(self):
        with GROWTH.open() as handle:
            published = {
                (int(row['n']), int(row['weather']), int(row['seed']),
                 row['reproduction'] == 'True', float(row['shoot_growth'])): row
                for row in DictReader(handle)
            }
        rows, meals = run_lifecycle((12, 0, 2.))
        for row in rows:
            expected = published[row['n'], row['weather'], row['seed'],
                                 row['reproduction'], row['shoot_growth']]
            self.assertEqual(row['births'], int(expected['births']))
            self.assertEqual(row['survivors'], int(expected['survivors']))
            self.assertEqual(str(row['extinction_day']), expected['extinction_day'])
        self.assertTrue(meals)
        self.assertEqual(FIELD_MEAN, 94.83125)
