from unittest import TestCase

from landscape.lone_travel import run


class LoneTravelTests(TestCase):
    def test_one_founder_sixteen_metre_row_matches_the_founder_count_check(self):
        rows, days, floors = run((12, 0))
        baseline = next(row for row in rows if row['range_m'] == 16. and row['seed'] == 0)
        longer = next(row for row in rows if row['range_m'] == 64. and row['seed'] == 0)
        self.assertEqual(baseline['herd_180'], 1)
        self.assertEqual(baseline['extinction_day'], 302)
        self.assertEqual(baseline['survivors_790'], 0)
        self.assertGreater(longer['wet_intake_kg'], 0.)
        last = next(row for row in floors if row['range_m'] == 16. and row['seed'] == 0)
        self.assertGreater(last['ungrazed_meal_cells'], 0)
        opening = next(row for row in days if row['range_m'] == 16. and row['seed'] == 0 and row['day'] == 180)
        self.assertGreater(opening['ungrazed_meal_cells'], 0)
