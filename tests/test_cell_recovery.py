from unittest import TestCase

from landscape.cell_recovery import run_founder
from landscape.dry_season_budget import MEAL_KG


class CellRecoveryTests(TestCase):
    def test_richest_depleted_cell_crosses_a_meal_after_death(self):
        summary, days = run_founder((0, 0))
        self.assertLess(summary['opening_kg'], MEAL_KG)
        self.assertGreater(summary['gap_kg'], 2.)
        self.assertEqual(summary['first_stopped_meal_day'], 391)
        self.assertGreater(summary['first_stopped_meal_day'], summary['extinction_day'])
        self.assertGreater(summary['median_stopped_gain_kg'], 0.05)
        self.assertLess(summary['median_stopped_gain_kg'], 0.15)
        crossing = next(row for row in days if row['day'] == 391)
        self.assertGreaterEqual(crossing['stopped_kg'], MEAL_KG)
        self.assertLess(crossing['grazed_kg'], MEAL_KG)
