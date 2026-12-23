from unittest import TestCase

from landscape.dry_season_budget import MEAL_KG
from landscape.shoot_spread import run_founder


class ShootSpreadTests(TestCase):
    def test_ungrazed_peaks_hold_meals_while_grazed_peaks_stay_below(self):
        summary, days = run_founder((0, 0))
        self.assertEqual(summary['grazed_meals_365'], 0)
        self.assertGreater(summary['ungrazed_meals_365'], 0)
        self.assertLess(summary['grazed_richest_365'], MEAL_KG)
        self.assertGreater(summary['ungrazed_richest_365'], MEAL_KG)
        self.assertLess(summary['grazed_richest_death'], MEAL_KG)
        self.assertGreater(int(summary['first_stopped_meal_day']), summary['extinction_day'])
        opening = days[0]
        self.assertGreater(opening['grazed_occupied_cells'], 100)
        self.assertLess(opening['grazed_richest_share'], 0.05)
