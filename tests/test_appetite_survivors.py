from unittest import TestCase

from landscape.appetite_survivors import replenished, run
from landscape.grazing import JUVENILE_APPETITE, Physiology


class AppetiteSurvivorTests(TestCase):
    def test_default_appetite_multiplier_remains_one_point_four(self):
        self.assertEqual(JUVENILE_APPETITE, 1.4)
        self.assertEqual(Physiology().juvenile_appetite, 1.4)

    def test_three_survivors_remain_unmatured_juveniles(self):
        rows = run()
        self.assertEqual(len(rows), 3)
        for row in rows:
            self.assertEqual(row['birth_day'], 120)
            self.assertEqual(row['alive_end'], 1)
            self.assertEqual(row['juvenile_end'], 1)
            self.assertLess(row['growth_kg'], 148.)
            self.assertLess(row['max_daily_growth_kg'], 0.5)
            self.assertGreater(row['matched_1_4_death_day'], 0)
            self.assertLess(row['matched_1_4_death_day'], 365)

    def test_replenished_appetite_one_cannot_mature_inside_the_two_year_window(self):
        slow = replenished(1.0, 1200)
        baseline = replenished(1.4, 500)
        self.assertEqual(baseline['days_to_mature'], 347)
        self.assertEqual(slow['days_to_mature'], 949)
        self.assertGreater(slow['birth_day'] + slow['days_to_mature'], 790)
        self.assertLess(slow['max_daily_growth_kg'], 0.5)
