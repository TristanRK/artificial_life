from unittest import TestCase

from landscape.later_meal_range import run_founder


class LaterMealRangeTests(TestCase):
    def test_later_meals_enter_range_only_after_death(self):
        summary, days = run_founder((0, 0))
        self.assertEqual(summary['alive_stopped_meals'], 0)
        self.assertEqual(summary['alive_grazed_meals'], 0)
        self.assertEqual(summary['first_stopped_meal_day'], 391)
        self.assertGreater(summary['first_stopped_nearest_m'], 64.)
        self.assertEqual(summary['first_stopped_within_64'], 0)
        self.assertEqual(summary['first_grazed_meal_day'], 404)
        self.assertGreater(summary['first_grazed_nearest_m'], 64.)
        self.assertGreater(summary['first_grazed_within_64_day'], summary['extinction_day'])
        self.assertGreater(summary['first_grazed_within_16_day'], summary['first_grazed_within_64_day'])
        alive = [row for row in days if row['herd'] == 1]
        self.assertTrue(all(row['grazed_meal_cells'] == 0 and row['stopped_meal_cells'] == 0 for row in alive))
