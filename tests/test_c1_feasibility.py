from unittest import TestCase

import numpy as np

from landscape.c1_feasibility import (
    CONFIRMATION_WEATHER, DISCOVERY_WEATHER, decide, demand_kg, first_true, longest_streak)
from landscape.forage_access import MEAL_KG, edible_stock, restore_shoots, withdraw_shoots
from landscape.grazing import GrazingTrial
from landscape.scenario import build, scenario


class C1FeasibilityTests(TestCase):
    def test_default_scenario_keeps_four_founders_and_one_bout(self):
        spec = scenario()
        trial, _, config = build(spec)
        self.assertEqual(spec.founders, 4)
        self.assertEqual(config['founders'], 4)
        self.assertAlmostEqual(config['demand_kg'], 4 * MEAL_KG)
        self.assertEqual(len(trial.animals), 4)
        self.assertEqual(trial.bouts, 1)
        self.assertEqual(trial.movement.travel_buffer_mj, 0.)
        self.assertFalse(trial.reproduction)
        self.assertEqual(trial.starvation_days, 14)
        self.assertIsInstance(trial, GrazingTrial)

    def test_founder_demand_and_paired_placement(self):
        one = scenario(24, 0, 0, False, founders=1)
        four = scenario(24, 0, 0, False, founders=4)
        sixteen = scenario(24, 0, 1, False, founders=16)
        trial_one, _, config_one = build(one)
        trial_four, _, config_four = build(four)
        trial_sixteen, _, config_sixteen = build(sixteen)
        self.assertEqual(len(trial_one.animals), 1)
        self.assertEqual(len(trial_sixteen.animals), 16)
        self.assertAlmostEqual(config_one['demand_kg'], MEAL_KG)
        self.assertAlmostEqual(config_four['demand_kg'], 4 * MEAL_KG)
        self.assertAlmostEqual(config_sixteen['demand_kg'], 16 * MEAL_KG)
        self.assertAlmostEqual(config_one['density_per_ha'], 1 / config_one['area_ha'])
        self.assertEqual(
            [(animal.row, animal.col) for animal in trial_one.animals],
            [(animal.row, animal.col) for animal in trial_four.animals[:1]])
        self.assertAlmostEqual(demand_kg(16), 16 * MEAL_KG)
        with self.assertRaises(ValueError):
            scenario(12, 0, 0, False, founders=16)

    def test_withdrawal_uses_treatment_demand_and_restore_returns_shoots(self):
        _, world, config = build(scenario(24, 0, 0, False, founders=1))
        before = world.plants.copy()
        edible_before = float(edible_stock(world.plants).sum())
        taken, debit = withdraw_shoots(world.plants, config['demand_kg'])
        self.assertAlmostEqual(taken, min(edible_before, MEAL_KG))
        self.assertLess(float(edible_stock(world.plants).sum()), edible_before)
        restored = restore_shoots(world.plants, debit)
        np.testing.assert_allclose(world.plants, before)
        self.assertAlmostEqual(restored, float(debit.sum() * 64 / 1000))

    def test_shortage_helpers_and_reserved_confirmation_seeds(self):
        self.assertEqual(longest_streak([False, True, True, False, True]), 2)
        self.assertEqual(first_true([60, 61, 62], [False, True, False]), 61)
        self.assertEqual(first_true([60, 61], [False, False]), '')
        self.assertEqual(DISCOVERY_WEATHER, tuple(range(6)))
        self.assertEqual(CONFIRMATION_WEATHER, (6, 7))
        self.assertTrue(set(DISCOVERY_WEATHER).isdisjoint(CONFIRMATION_WEATHER))
        with self.assertRaises(ValueError):
            scenario(weather_seed=6)

    def test_decision_does_not_treat_ungrazed_stock_as_sustained_supply(self):
        rows = [dict(n=24, founders=1, ungrazed_covers_fixed=True, replenished_covers_fixed=True,
                     withdrawal_covers_fixed=False, survivors_730=0, extinction_day=300)]
        decision = decide(rows)
        self.assertEqual(decision['decision'], 'sustained_supply_unresolved')
        self.assertFalse(decision['mixed_survival'])
        mixed = decide(rows + [dict(rows[0], survivors_730=1, extinction_day='')])
        self.assertTrue(mixed['mixed_survival'])
