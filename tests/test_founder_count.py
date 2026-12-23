from unittest import TestCase

from landscape.founder_count import run


class FounderCountTests(TestCase):
    def test_one_founder_eats_less_than_four_on_the_small_landscape(self):
        rows, days, floors = run((12, 0))
        lone = next(row for row in rows if row['count'] == 1 and row['seed'] == 0)
        herd = next(row for row in rows if row['count'] == 4 and row['seed'] == 0)
        self.assertEqual(lone['herd_180'], 1)
        self.assertEqual(lone['survivors_790'], 0)
        self.assertGreater(int(lone['extinction_day']), int(herd['extinction_day']))
        self.assertGreater(herd['wet_intake_kg'], lone['wet_intake_kg'])
        self.assertGreater(lone['ungrazed_meals_180'], lone['grazed_meals_180'])
        opening = next(row for row in days if row['count'] == 1 and row['seed'] == 0 and row['day'] == 180)
        self.assertGreater(opening['ungrazed_meal_cells'], opening['grazed_meal_cells'])
        last = next(row for row in floors if row['count'] == 1 and row['seed'] == 0)
        self.assertGreater(last['ungrazed_meal_cells'], 0)
        self.assertFalse(last['meal_within_16m'])
