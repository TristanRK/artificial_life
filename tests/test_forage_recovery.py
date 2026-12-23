from unittest import TestCase

from landscape.forage_recovery import MEAL_KG, run


class ForageRecoveryTests(TestCase):
    def test_longer_range_removes_maintenance_meals(self):
        floors, days = run((24, 0))
        collapsed = [row for row in floors if row['range_m'] == 64. and row['seed'] == 0]
        self.assertEqual(len(collapsed), 4)
        self.assertTrue(all(row['meal_cells'] == 0 for row in collapsed))
        self.assertTrue(all(row['max_cell_kg'] < MEAL_KG for row in collapsed))
        self.assertTrue(all(row['ungrazed_meal_cells'] > 0 for row in collapsed))
        day300 = next(row for row in days if row['range_m'] == 16. and row['seed'] == 0 and row['day'] == 300)
        self.assertGreater(day300['meal_cells'], 0)
