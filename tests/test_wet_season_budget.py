from unittest import TestCase

from landscape.annual_grazing import ENTRY_DAY
from landscape.wet_season_budget import DRY_START, plant_census, run


class WetSeasonBudgetTests(TestCase):
    def test_wet_season_intake_and_shoot_change_on_the_small_landscape(self):
        rows, days = run((12, 0))
        baseline = next(row for row in rows if row['range_m'] == 16. and row['seed'] == 0)
        self.assertEqual(baseline['herd_60'], 4)
        self.assertGreater(baseline['wet_intake_kg'], 0.)
        self.assertEqual(baseline['wet_days'], DRY_START - ENTRY_DAY)
        self.assertLess(baseline['grazed_edible_180'], baseline['ungrazed_edible_180'])
        self.assertLess(baseline['grazed_meal_cells_180'], baseline['ungrazed_meal_cells_180'])
        opening = next(row for row in days if row['range_m'] == 16. and row['seed'] == 0 and row['day'] == 60)
        late = next(row for row in days if row['range_m'] == 16. and row['seed'] == 0 and row['day'] == 180)
        self.assertEqual(opening['grazed_meal_cells'], opening['ungrazed_meal_cells'])
        self.assertGreater(late['ungrazed_meal_cells'], late['grazed_meal_cells'])
        plants = {row['day']: row for row in plant_census(12, 0)}
        self.assertEqual(set(plants), {0, 30, 60, 90, 120, 150, 180})
        self.assertGreater(plants[0]['shoots_kg'], plants[60]['shoots_kg'])
        self.assertLess(baseline['grazed_shoots_180'], baseline['grazed_shoots_60'])
