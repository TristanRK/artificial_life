from unittest import TestCase

from landscape.dry_season_budget import MEAL_KG
from landscape.partial_rain_intake import run_founder


class PartialRainIntakeTests(TestCase):
    def test_partial_rain_intake_stays_below_a_maintenance_meal(self):
        summary, days = run_founder((0, 0))
        self.assertEqual(summary['extinction_day'], 384)
        self.assertGreater(summary['condition_365'], 0.)
        self.assertEqual(summary['days_intake_below_meal'], summary['days_alive'])
        self.assertEqual(summary['days_richest_below_meal'], summary['days_alive'])
        self.assertLess(summary['max_intake_kg'], MEAL_KG)
        trapped = next(row for row in days if row['distance_m'] == 0)
        self.assertEqual(trapped['end_condition'], 0.)
        self.assertLess(trapped['intake_kg'], trapped['richest_in_range_kg'])
        self.assertGreater(trapped['unmet_mj'], 30.)
