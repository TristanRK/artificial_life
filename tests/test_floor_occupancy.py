from unittest import TestCase

from landscape.dry_season_budget import MEAL_KG
from landscape.floor_occupancy import run_founder


class FloorOccupancyTests(TestCase):
    def test_trapped_founder_leaves_the_cell_that_later_holds_a_meal(self):
        summary, days = run_founder((0, 0))
        self.assertEqual(summary['floor_day'], 370)
        self.assertEqual(summary['first_trapped_day'], 371)
        self.assertEqual(summary['occupied_cells_after_floor'], 1)
        self.assertFalse(summary['occupies_first_stopped_meal'])
        self.assertFalse(summary['occupies_first_grazed_meal'])
        self.assertEqual(summary['dawns_occupying_a_meal'], 0)
        self.assertGreater(summary['nearest_stopped_meal_m'], 64.)
        self.assertLess(summary['occupied_grazed_kg_last_alive'], MEAL_KG)
        trapped = [row for row in days if row['day'] >= 371 and row['herd'] == 1]
        self.assertTrue(trapped)
        self.assertTrue(all((row['row'], row['col']) == (13, 8) for row in trapped))
        self.assertTrue(all(row['occupied_grazed_kg'] < MEAL_KG for row in trapped))
