from unittest import TestCase

from landscape.appetite_follow import run
from landscape.grazing import JUVENILE_APPETITE, Physiology


class AppetiteFollowTests(TestCase):
    def test_default_appetite_multiplier_remains_one_point_four(self):
        self.assertEqual(JUVENILE_APPETITE, 1.4)
        self.assertEqual(Physiology().juvenile_appetite, 1.4)

    def test_three_survivors_starve_without_maturing(self):
        rows = {(row['weather'], row['seed'], row['name']): row for row in run()}
        expected = {
            (0, 0, 'birth-2'): 1111,
            (1, 1, 'birth-1'): 1125,
            (2, 1, 'birth-2'): 800,
        }
        self.assertEqual(set(rows), set(expected))
        for key, death_day in expected.items():
            row = rows[key]
            self.assertEqual(row['day_790_juvenile'], 1)
            self.assertEqual(row['matured_day'], '')
            self.assertEqual(row['death_day'], death_day)
            self.assertEqual(row['death_cause'], 'starvation')
            self.assertEqual(row['alive_end'], 0)
            self.assertEqual(row['births_after_790'], 0)
            self.assertEqual(row['recovered_90'], 0)
            self.assertLess(row['peak_ref_kg'], 185.)
