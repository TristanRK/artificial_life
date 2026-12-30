from unittest import TestCase

import numpy as np

from landscape.forage_access import (
    DEMAND_KG, MEAL_KG, allocate_local, allocate_two_stop, global_optimistic)
from landscape.grazing import Grazer, Physiology


TRAITS = Physiology(tissue_fraction=.1)


def adult(name, row, col, reserve=None):
    return Grazer(name, row, col, TRAITS.capacity_mj if reserve is None else reserve, TRAITS)


class ForageAccessTests(TestCase):
    def test_two_cell_meal(self):
        stock = np.zeros((12, 12))
        stock[5, 5] = MEAL_KG / 2
        stock[5, 6] = MEAL_KG / 2
        animals = [adult('0', 5, 5)]
        local, _ = allocate_local(stock, animals, MEAL_KG)
        two_stop, remaining = allocate_two_stop(stock, animals)
        self.assertAlmostEqual(local, MEAL_KG / 2)
        self.assertAlmostEqual(two_stop, MEAL_KG)
        self.assertAlmostEqual(float(remaining.sum()), 0.)

    def test_shared_cell_conflict(self):
        stock = np.zeros((12, 12))
        stock[4, 4] = MEAL_KG
        animals = [adult('0', 4, 4), adult('1', 4, 4)]
        local, remaining = allocate_local(stock, animals, MEAL_KG)
        two_stop, _ = allocate_two_stop(stock, animals)
        self.assertAlmostEqual(local, MEAL_KG)
        self.assertAlmostEqual(two_stop, MEAL_KG)
        self.assertAlmostEqual(float(remaining.sum()), 0.)
        self.assertLess(local, 2 * MEAL_KG)

    def test_empty_reserve(self):
        stock = np.zeros((12, 12))
        stock[2, 3] = MEAL_KG
        animals = [adult('0', 2, 2, reserve=0.)]
        animals[0] = Grazer('0', 2, 2, 0., TRAITS, tissue_loss_mj=TRAITS.tissue_capacity_mj)
        two_stop, remaining = allocate_two_stop(stock, animals)
        self.assertEqual(two_stop, 0.)
        self.assertAlmostEqual(float(remaining.sum()), MEAL_KG)

    def test_distant_rich_patch(self):
        stock = np.zeros((12, 12))
        stock[11, 11] = 4 * MEAL_KG
        animals = [adult('0', 0, 0)]
        local, _ = allocate_local(stock, animals, MEAL_KG)
        two_stop, remaining = allocate_two_stop(stock, animals)
        self.assertEqual(local, 0.)
        self.assertEqual(two_stop, 0.)
        self.assertAlmostEqual(global_optimistic(stock), DEMAND_KG)
        self.assertAlmostEqual(float(remaining.sum()), 4 * MEAL_KG)
