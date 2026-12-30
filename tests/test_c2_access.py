from unittest import TestCase

import numpy as np

from landscape.c2_access import (
    arm_movement, corrected_c1_decision, debit_cell, pool_request, withdraw_richest)
from landscape.forage_access import MEAL_KG, edible_stock, withdraw_global
from landscape.foraging import Movement
from landscape.grazing import settle
from landscape.scenario import build, scenario


class C2AccessTests(TestCase):
    def test_app_movement_default_stays_local_and_costly(self):
        trial, _, _ = build(scenario())
        self.assertEqual(trial.bouts, 1)
        self.assertEqual(trial.movement.travel_m, 16.)
        self.assertEqual(trial.movement.vision_m, 16.)
        self.assertEqual(trial.movement.exploration, .1)
        self.assertGreater(trial.movement.cost_per_kg_m, 0.)
        self.assertEqual(arm_movement('baseline'), trial.movement)

    def test_richest_ties_are_deterministic_and_do_not_double_withdraw(self):
        _, world, _ = build(scenario(24, 0, 0, False, founders=1))
        world.plants[0] = 10.
        world.plants[0, :, 1, 2] = 40.
        world.plants[0, :, 3, 4] = 40.
        first = world.plants.copy()
        taken = withdraw_richest(world.plants, MEAL_KG)
        self.assertAlmostEqual(taken, MEAL_KG)
        stock = edible_stock(first)
        after = edible_stock(world.plants)
        self.assertAlmostEqual(float(stock[1, 2]), float(stock[3, 4]))
        self.assertLess(float(after[1, 2]), float(stock[1, 2]))
        self.assertAlmostEqual(float(after[3, 4]), float(stock[3, 4]))
        second = withdraw_richest(world.plants, MEAL_KG)
        self.assertLessEqual(second, MEAL_KG)
        self.assertGreaterEqual(float(edible_stock(world.plants).sum()), -1e-12)

    def test_pooled_partial_meal_closes_mass_and_energy(self):
        trial, _, _ = build(scenario(24, 0, 0, False, founders=1))
        animal = trial.animals[0]
        trial.world.plants[0] = 10.
        trial.world.plants[0, :, 0, 0] = 20.
        trial.world.plants[0, :, 0, 1] = 18.
        before = float(trial.world.plants[0].sum())
        request, intake, strategy, cells = pool_request(trial.world, animal)
        after = float(trial.world.plants[0].sum())
        self.assertGreater(len(cells), 1)
        self.assertLess(intake, request)
        self.assertAlmostEqual((before - after) * 64 / 1000, intake)
        self.assertAlmostEqual(float(strategy.sum()), intake)
        updated, record = settle(animal, intake, Movement('directed'), request_kg=request)
        error = (animal.reserve_mj + record['assimilated_mj'] - record['spent_mj'] - updated.reserve_mj
                 + animal.tissue_mj - updated.tissue_mj - record['heat_mj'])
        self.assertAlmostEqual(error, 0.)
        remaining = float(edible_stock(trial.world.plants).sum())
        _, leftover, _, _ = pool_request(trial.world, animal)
        self.assertGreaterEqual(leftover, 0.)
        self.assertAlmostEqual(
            remaining - float(edible_stock(trial.world.plants).sum()), leftover)

    def test_cell_debit_leaves_stubble(self):
        plants = np.zeros((4, 2, 2, 2))
        plants[0, :, 0, 0] = 30.
        taken, _ = debit_cell(plants, 0, 0, 100.)
        self.assertAlmostEqual(taken, (60. - 10.) * 64 / 1000)
        self.assertGreaterEqual(float(plants[0, :, 0, 0].sum()), 10. - 1e-9)

    def test_corrected_c1_decision_keeps_supply_unresolved(self):
        decision = corrected_c1_decision()
        self.assertEqual(decision['decision'], 'sustained_supply_unresolved')
        self.assertFalse(decision['mixed_survival'])
        self.assertEqual(decision['proportional_withdrawal_cover'], 0)
        self.assertEqual(decision['ungrazed_daily_stock_cover'], 12)
        with self.assertRaises(ValueError):
            scenario(weather_seed=6)

    def test_proportional_and_richest_withdrawals_differ_on_a_patchy_grid(self):
        _, world, _ = build(scenario(24, 0, 0, False, founders=1))
        proportional = world.plants.copy()
        richest = world.plants.copy()
        withdraw_global(proportional, MEAL_KG)
        withdraw_richest(richest, MEAL_KG)
        self.assertFalse(np.allclose(proportional, richest))
