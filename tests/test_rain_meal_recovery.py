from unittest import TestCase

from landscape.rain_meal_recovery import RAIN_END, RAIN_START, run


class RainMealRecoveryTests(TestCase):
    def test_second_year_rains_are_followed_on_the_late_founder_landscape(self):
        rows, days = run(0)
        late = next(row for row in rows if row['range_m'] == 64. and row['seed'] == 0)
        self.assertEqual(late['alive_365'], 1)
        self.assertEqual(late['grazed_meals_365'], 0)
        self.assertGreater(late['ungrazed_meals_365'], 0)
        self.assertEqual(late['extinction_day'], 384)
        window = [row for row in days if row['range_m'] == 64. and row['seed'] == 0]
        self.assertEqual(window[0]['day'], RAIN_START)
        self.assertEqual(window[-1]['day'], RAIN_END - 1)
        self.assertGreater(late['ungrazed_meals_425'], late['ungrazed_meals_365'])
