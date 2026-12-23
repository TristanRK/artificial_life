from unittest import TestCase

from landscape.dry_season_budget import HERD_MEAL_KG, run


class DrySeasonBudgetTests(TestCase):
    def test_dry_season_shoots_fall_on_ungrazed_and_grazed_worlds(self):
        rows, days = run((24, 0))
        baseline = next(row for row in rows if row['range_m'] == 16. and row['seed'] == 0)
        self.assertEqual(baseline['survivors'], 0)
        self.assertLess(baseline['ungrazed_shoots_365'], baseline['ungrazed_shoots_180'])
        self.assertGreater(baseline['dry_intake_kg'], 0.)
        self.assertGreater(HERD_MEAL_KG, 17.)
        self.assertLess(baseline['ungrazed_edible_365'], baseline['ungrazed_edible_180'])
        opening = next(row for row in days if row['range_m'] == 16. and row['seed'] == 0 and row['day'] == 180)
        late = next(row for row in days if row['range_m'] == 16. and row['seed'] == 0 and row['day'] == 300)
        end = next(row for row in days if row['range_m'] == 16. and row['seed'] == 0 and row['day'] == 365)
        self.assertGreater(opening['ungrazed_meal_cells'], opening['grazed_meal_cells'])
        self.assertGreater(late['ungrazed_meal_cells'], late['grazed_meal_cells'])
        self.assertEqual(end['herd'], 0)
        self.assertGreater(end['ungrazed_meal_cells'], 0)
