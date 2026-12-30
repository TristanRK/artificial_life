from unittest import TestCase

from landscape.c2_access import run_arm
from landscape.c3_feeding import (
    apply_path, choose_local_path, local_paths, path_length, pool_cap, run_case)
from landscape.forage_access import edible_stock
from landscape.foraging import Movement
from landscape.scenario import build, scenario


class C3FeedingTests(TestCase):
    def test_caps_share_richest_first_ties(self):
        trial, _, _ = build(scenario(24, 0, 0, False, founders=1))
        animal = trial.animals[0]
        one = trial.world.plants.copy()
        three = trial.world.plants.copy()
        trial.world.plants = one
        _, intake_one, _, cells_one = pool_cap(trial.world, animal, 1)
        trial.world.plants = three
        _, intake_three, _, cells_three = pool_cap(trial.world, animal, 3)
        self.assertEqual(len(cells_one), 1)
        self.assertGreaterEqual(intake_three, intake_one)
        self.assertEqual(cells_three[0][:2], cells_one[0][:2])

    def test_local_path_respects_distance_vision_and_unique_cells(self):
        paths = local_paths(5, 5, (24, 24))
        self.assertTrue(paths)
        for path in paths:
            self.assertEqual(len(path), len(set(path)))
            self.assertLessEqual(path_length(path), 16. + 1e-9)
            self.assertEqual(path[0], (5, 5))
            for row, col in path:
                self.assertLessEqual(((row - 5) ** 2 + (col - 5) ** 2) ** 0.5 * 8, 16. + 1e-9)
        self.assertFalse(any(path_length(path) > 16. + 1e-9 for path in paths))

    def test_local_route_debits_stubble_once_and_closes(self):
        trial, _, _ = build(scenario(24, 0, 0, False, founders=1))
        animal = trial.animals[0]
        movement = Movement('directed', vision_m=16., travel_m=16.)
        choice = choose_local_path(trial.world, animal, trial.residual, movement)
        before = float(trial.world.plants[0].sum())
        intake, strategy, cells = apply_path(
            trial.world, choice['path'], choice['request'], trial.residual)
        after = float(trial.world.plants[0].sum())
        self.assertAlmostEqual((before - after) * 64 / 1000, intake)
        self.assertAlmostEqual(float(strategy.sum()), intake)
        self.assertEqual(len(cells), len({(row, col) for row, col, _ in cells}))
        stock = edible_stock(trial.world.plants, trial.residual)
        for row, col, _ in cells:
            self.assertGreaterEqual(float(trial.world.plants[0, :, row, col].sum()), 10. - 1e-8)
            self.assertGreaterEqual(float(stock[row, col]), -1e-12)
        poor = choose_local_path(trial.world, animal, trial.residual, movement)
        self.assertGreaterEqual(poor['considered'], 1)

    def test_zero_energy_local_choice_stays_on_origin(self):
        trial, _, _ = build(scenario(24, 0, 0, False, founders=1))
        animal = trial.animals[0]
        animal = type(animal)(animal.name, animal.row, animal.col, 0., animal.traits,
                              tissue_loss_mj=animal.traits.tissue_capacity_mj)
        choice = choose_local_path(trial.world, animal, trial.residual)
        self.assertEqual(choice['path'], ((animal.row, animal.col),))
        self.assertEqual(choice['travel_mj'], 0.)

    def test_local_route_moves_off_a_depleted_origin(self):
        result = run_case((0, 0, 'local_route'))
        paths = {row['path'] for row in result['days'][:20]}
        self.assertGreater(len(paths), 1)
        self.assertGreater(result['summary']['live_dawns'], 100)

    def test_c2_maintenance_label_and_reserved_weather(self):
        result = run_arm((0, 0, 'pooled_request'))
        row = result['days'][0]
        self.assertAlmostEqual(
            row['required_maintenance_mj'],
            row['paid_maintenance_mj'] + row['unmet_mj'])
        self.assertIn('all_dawn_no_full_cell', result['summary'])
        with self.assertRaises(ValueError):
            scenario(weather_seed=6)
        trial, _, _ = build(scenario())
        self.assertEqual(trial.movement.travel_m, 16.)
        self.assertEqual(trial.bouts, 1)
